"""TTS adapters. Replace StubTTS with an Indic TTS model or Bhashini TTS."""
import os

class StubTTS:
    """Writes the text where audio would go, so the pipeline is testable."""
    def __init__(self, out_dir="logs/tts"):
        self.out_dir = out_dir
        os.makedirs(out_dir, exist_ok=True)
    def synthesize(self, text: str, lang: str, name: str) -> str:
        p = os.path.join(self.out_dir, f"{name}.{lang}.txt")
        open(p, "w", encoding="utf-8").write(text)
        return p
