"""End-to-end orchestration (system overview steps 3-11)."""
import json, os, time, uuid
from . import config
from .asr import StubASR
from .tts import StubTTS
from .intent import understand
from .retrieval import KnowledgeBase
from .tools import MockMandiTool, MockWeatherTool
from .generate import ExtractiveGenerator
from .gate import decide
from .messages import msg
from .models import Reply, Session

class Assistant:
    def __init__(self, kb=None, asr=None, tts=None, mandi=None, weather=None, generator=None):
        self.kb = kb or KnowledgeBase(config.KB_PATH)
        self.asr = asr or StubASR()
        self.tts = tts or StubTTS()
        self.mandi = mandi or MockMandiTool()
        self.weather = weather or MockWeatherTool()
        self.gen = generator or ExtractiveGenerator()

    # ---- entry points ----
    def handle_audio(self, wav_path, session: Session) -> Reply:
        text, lang, conf = self.asr.transcribe(wav_path, session.lang)
        return self.handle_text(text, session, asr_conf=conf, with_audio=True)

    def handle_text(self, text, session: Session, asr_conf=1.0, with_audio=False) -> Reply:
        t0 = time.time()
        u = understand(text, session.lang)
        session.lang = u.lang
        r = self._route(u, session, asr_conf)
        r.intent, r.lang = u.intent, u.lang
        if with_audio:
            r.audio_path = self.tts.synthesize(r.text, u.lang, uuid.uuid4().hex[:8])
        self._log(text, u, r, time.time() - t0, session)
        return r

    # ---- routing ----
    def _route(self, u, s, asr_conf) -> Reply:
        L = u.lang
        if asr_conf < config.MIN_ASR_CONF:
            return Reply(msg("ask_repeat", L), "ask_repeat", "LOW_ASR_CONF", confidence=asr_conf)
        if u.intent == "other":
            return Reply(msg("refuse", L), "refuse", "OUT_OF_SCOPE")
        if u.dosage_query:   # strict chemical/dosage handling: never answer from the model
            return Reply(msg("dosage", L), "refuse", "DOSAGE_REFERRAL")
        if u.intent == "price":
            d = self.mandi.get(u.crop, u.market) if u.crop else None
            if not d:
                return Reply(msg("refuse", L), "refuse", "NO_LIVE_DATA")
            t = msg("price", L, crop=u.crop.title(), market=d["market"], price=d["modal_price"], date=d["as_of"])
            return Reply(f"{t} ({msg('source', L)}: {d['source']})", "answer", "OK", [d["source"]], 1.0)
        if u.intent == "weather":
            if not s.state:
                return Reply(msg("need_state", L), "ask_repeat", "NEED_LOCATION")
            d = self.weather.get(s.state)
            if not d:
                return Reply(msg("refuse", L), "refuse", "NO_LIVE_DATA")
            t = msg("weather", L, state=d["state"], summary=d["summary"], date=d["as_of"])
            return Reply(f"{t} ({msg('source', L)}: {d['source']})", "answer", "OK", [d["source"]], 1.0)
        # retrieval path: advice / pest / scheme
        crop = None if u.intent == "scheme" else u.crop
        ps = self.kb.search(u.text, crop=crop, lang=L, k=config.TOP_K)
        top = ps[0] if ps else None
        decision, reason, conf = decide(asr_conf, top, crop)
        if decision != "answer":
            return Reply(msg("refuse", L), decision, reason, confidence=conf)
        text = self.gen.generate(top, L, add_safety=(u.intent == "pest"))
        return Reply(text, "answer", "OK" if top.lang == L else "OK_LANG_FALLBACK", [top.source], conf)

    def _log(self, text, u, r, secs, s):
        os.makedirs(os.path.dirname(config.LOG_PATH) or ".", exist_ok=True)
        rec = {"ts": time.time(), "user": s.user_id, "q": text, "intent": u.intent, "crop": u.crop,
               "lang": u.lang, "decision": r.decision, "reason": r.reason, "conf": round(r.confidence, 3),
               "sources": r.sources, "latency_s": round(secs, 3)}
        with open(config.LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
