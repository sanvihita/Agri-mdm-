# Voice-First Multilingual Agricultural Assistant (prototype)

Implements the blueprint's pipeline end to end with **pluggable adapters**. The core runs with the
Python standard library only, so you can test logic before adding heavy models.

## Run
    python cli.py                       # chat in terminal (en / hi / mr)
    python eval/run_eval.py             # Recall@5 + safe-refusal accuracy
    python -m unittest discover -s tests
    pip install -r requirements.txt && uvicorn app:app --port 8000   # API + WhatsApp webhook

## Flow (maps to the blueprint)
voice note -> ffmpeg -> **ASR** (asr.py) -> **language/intent/entities** (intent.py, glossary.py)
-> **tool** (tools.py: mandi, weather) or **hybrid retrieval** (retrieval.py: BM25 + dense + RRF + rerank, approved docs only)
-> **confidence gate** (gate.py) -> **grounded answer + source** (generate.py) -> **TTS** (tts.py) -> reply. All turns logged to logs/interactions.jsonl.

## What is real vs placeholder (be honest in your report)
| Module | Status |
|---|---|
| Pipeline, gate, refusal, dosage referral, approval filter, logging, eval, tests | Working, tested |
| Retrieval | Working BM25 + hashed n-gram "dense" stand-in. **Swap in BGE-M3 + Qdrant + cross-encoder reranker** |
| Intent / language ID | Rule-based baseline. Replace with a trained classifier |
| ASR | StubASR (reads .txt) and WhisperASR (needs `faster-whisper`, untested here). Benchmark vs AI4Bharat/Bhashini |
| TTS | Stub writes text. **Plug in Indic TTS / Bhashini** |
| Translation | No-op; KB is multilingual instead (direct retrieval) |
| Generation | Extractive (cannot hallucinate). LLM generator + grounding check is the next step |
| Mandi / weather | **Mock data.** Implement Agmarknet (data.gov.in) and IMD/weather API |
| WhatsApp (app.py) | Written from public docs, **not tested on a live account** |
| Admin console, dashboard, privacy/consent flow, Docker CI | Not built |

## Important
- `data/kb.json` is a **tiny demo corpus I wrote, not verified agronomy**. Replace with real ICAR/university/KVK/scheme documents
  (set `approved: true` only after expert review) and verify licences.
- All localized strings (messages.py, Hindi/Marathi docs) need native-speaker review before any pilot.
- Never ship chemical dosage answers without approved sources and expert review; the prototype refuses them by design.
- Thresholds in config.py are placeholders; tune on real field audio and your own question set.

## Next steps (blueprint phases)
1. Ingest 50-100 real documents (PyMuPDF/Docling), build glossary, collect consented field audio.
2. Benchmark ASR (WER per language/noise) and embeddings; decide translate-then-retrieve vs direct.
3. Live Agmarknet/weather tools; LLM generator + faithfulness check; admin review UI.
