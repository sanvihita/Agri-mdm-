"""ASR adapters. Benchmark candidates on your own field audio (Module 2)."""
from typing import Protocol, Tuple

class ASR(Protocol):
    def transcribe(self, wav_path: str, lang_hint=None) -> Tuple[str, str, float]:
        """returns (transcript, language, confidence 0-1)"""

class StubASR:
    """Reads a sidecar .txt next to the audio file. For tests/demo without models."""
    def transcribe(self, wav_path, lang_hint=None):
        with open(wav_path.rsplit(".", 1)[0] + ".txt", encoding="utf-8") as f:
            return f.read().strip(), lang_hint or "hi", 0.9

class WhisperASR:
    """pip install faster-whisper. Swap in AI4Bharat/Bhashini by implementing the same method."""
    def __init__(self, size="small"):
        from faster_whisper import WhisperModel
        self.m = WhisperModel(size, compute_type="int8")
    def transcribe(self, wav_path, lang_hint=None):
        import math
        segs, info = self.m.transcribe(wav_path, language=lang_hint, vad_filter=True)
        segs = list(segs)
        text = " ".join(s.text.strip() for s in segs)
        conf = sum(math.exp(s.avg_logprob) for s in segs) / len(segs) if segs else 0.0
        return text, info.language, conf

def to_wav16k(src: str, dst: str):
    """OGG/Opus voice note -> 16 kHz mono WAV (requires ffmpeg)."""
    import subprocess
    subprocess.run(["ffmpeg", "-y", "-i", src, "-ar", "16000", "-ac", "1", dst],
                   check=True, capture_output=True)
