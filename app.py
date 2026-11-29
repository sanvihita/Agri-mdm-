"""FastAPI service: WhatsApp Cloud API webhook + /ask test endpoint.
NOTE: written to the public WhatsApp Cloud API docs but NOT tested against a live account.
Env: WA_VERIFY_TOKEN, WA_ACCESS_TOKEN, WA_PHONE_NUMBER_ID, ASR=whisper|stub"""
import os, json, urllib.request, tempfile
from fastapi import FastAPI, Request, Response, BackgroundTasks
from agri.pipeline import Assistant
from agri.models import Session
from agri.asr import StubASR, WhisperASR, to_wav16k

app = FastAPI(title="Voice-First Agri Assistant")
bot = Assistant(asr=WhisperASR() if os.getenv("ASR") == "whisper" else StubASR())
sessions: dict[str, Session] = {}      # use Redis/Postgres in production
seen: set[str] = set()                 # duplicate-webhook guard; use Redis with TTL in production
G = "https://graph.facebook.com/v20.0"
H = lambda: {"Authorization": f"Bearer {os.environ['WA_ACCESS_TOKEN']}"}

def _get(url, binary=False):
    d = urllib.request.urlopen(urllib.request.Request(url, headers=H()), timeout=20).read()
    return d if binary else json.loads(d)

def _send_text(to, text):
    body = json.dumps({"messaging_product": "whatsapp", "to": to, "type": "text", "text": {"body": text}}).encode()
    req = urllib.request.Request(f"{G}/{os.environ['WA_PHONE_NUMBER_ID']}/messages", body,
                                 {**H(), "Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=20)

def process(msg):
    uid = msg["from"]; s = sessions.setdefault(uid, Session(user_id=uid))
    if msg["type"] == "audio":
        meta = _get(f"{G}/{msg['audio']['id']}")
        raw = _get(meta["url"], binary=True)
        with tempfile.TemporaryDirectory() as d:
            ogg, wav = f"{d}/in.ogg", f"{d}/in.wav"
            open(ogg, "wb").write(raw); to_wav16k(ogg, wav)
            r = bot.handle_audio(wav, s)
    elif msg["type"] == "text":
        r = bot.handle_text(msg["text"]["body"], s)
    else:
        return
    # TODO: upload r.audio_path as a WhatsApp voice note once a real TTS model is plugged in.
    _send_text(uid, r.text)

@app.get("/webhook")
def verify(request: Request):
    q = request.query_params
    if q.get("hub.verify_token") == os.getenv("WA_VERIFY_TOKEN"):
        return Response(q.get("hub.challenge"))
    return Response(status_code=403)

@app.post("/webhook")
async def hook(request: Request, bg: BackgroundTasks):
    data = await request.json()
    for e in data.get("entry", []):
        for c in e.get("changes", []):
            for m in c.get("value", {}).get("messages", []):
                if m["id"] in seen: continue
                seen.add(m["id"]); bg.add_task(process, m)   # ack fast, process async
    return {"ok": True}

@app.post("/ask")
async def ask(payload: dict):
    s = sessions.setdefault(payload.get("user", "demo"), Session(user_id=payload.get("user", "demo"), state=payload.get("state")))
    r = bot.handle_text(payload["text"], s, asr_conf=payload.get("asr_conf", 1.0))
    return r.__dict__
