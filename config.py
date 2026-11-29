"""Central thresholds. Tune after the first benchmark runs (see eval/run_eval.py)."""
import os

MIN_ASR_CONF = float(os.getenv("MIN_ASR_CONF", 0.55))        # below -> ask to repeat
MIN_ANSWER_CONF = float(os.getenv("MIN_ANSWER_CONF", 0.40))  # below -> refuse
TOP_K = 5
KB_PATH = os.getenv("KB_PATH", "data/kb.json")
LOG_PATH = os.getenv("LOG_PATH", "logs/interactions.jsonl")
