"""Confidence gate (Module 10): ASR confidence x evidence score, plus crop-consistency check."""
from .config import MIN_ASR_CONF, MIN_ANSWER_CONF

def decide(asr_conf, top_passage, crop):
    """returns (decision, reason, confidence)"""
    if asr_conf < MIN_ASR_CONF:
        return "ask_repeat", "LOW_ASR_CONF", asr_conf
    if top_passage is None:
        return "refuse", "NO_EVIDENCE", 0.0
    if crop and top_passage.crop not in (None, "", crop):
        return "refuse", "CROP_MISMATCH", 0.0
    conf = min(top_passage.score, 1.0) * asr_conf
    if conf < MIN_ANSWER_CONF:
        return "refuse", "LOW_EVIDENCE_SCORE", conf
    return "answer", "OK", conf
