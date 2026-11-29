from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Session:
    user_id: str = "anon"
    lang: Optional[str] = None
    state: Optional[str] = None     # e.g. "Maharashtra"
    consent: bool = True

@dataclass
class Understanding:
    text: str
    lang: str
    intent: str                     # crop_advice|pest|scheme|price|weather|other
    crop: Optional[str] = None
    market: Optional[str] = None
    dosage_query: bool = False

@dataclass
class Passage:
    doc_id: str
    text: str
    source: str
    crop: Optional[str]
    lang: str
    score: float = 0.0

@dataclass
class Reply:
    text: str
    decision: str                   # answer | ask_repeat | refuse
    reason: str
    sources: list = field(default_factory=list)
    confidence: float = 0.0
    audio_path: Optional[str] = None
    intent: str = ""
    lang: str = "en"
