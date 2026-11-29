"""Grounded answer generation (Module 9).
Default is EXTRACTIVE: it only repeats sentences from the approved passage, so it cannot hallucinate.
To use an LLM, implement LLMGenerator.generate() with a prompt that says: answer only from EVIDENCE,
short spoken sentences, name the source, say what is missing instead of guessing; then run a
grounding check (e.g. NLI / claim-support) before sending."""
import re
from .messages import msg

def _sentences(t): return [s.strip() for s in re.split(r"(?<=[.।])\s+", t) if s.strip()]

class ExtractiveGenerator:
    def generate(self, passage, lang, add_safety=False, max_chars=420):
        out, n = [], 0
        for s in _sentences(passage.text):
            if n + len(s) > max_chars and out:
                break
            out.append(s); n += len(s)
        text = " ".join(out)
        if add_safety:
            text += " " + msg("safety", passage.lang)
        return f"{text} ({msg('source', passage.lang)}: {passage.source})"
