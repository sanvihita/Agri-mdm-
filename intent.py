"""Language ID, intent classification, entity extraction (rule-based baseline).
Replace with a trained multilingual-encoder classifier once labelled data exists."""
import re
from .glossary import find_crop
from .models import Understanding

MR_MARKERS = ["आहे", "काय", "माझ्या", "माझी", "माझा", "कसे", "पडत", "करावे", "पिवळी", "पाने", "कापसाची"]
HI_MARKERS = ["है", "क्या", "मेरी", "मेरे", "मेरा", "कैसे", "क्यों", "करें", "पीली", "पत्तियां", "पत्तियाँ"]

def detect_lang(t: str) -> str:
    if not re.search(r"[\u0900-\u097F]", t):
        return "en"
    mr = sum(m in t for m in MR_MARKERS)
    hi = sum(m in t for m in HI_MARKERS)
    return "mr" if mr > hi else "hi"

KW = {
    "price":   ["भाव", "मंडी", "दाम", "किंमत", "बाजार", "price", "rate", "mandi"],
    "weather": ["मौसम", "बारिश", "हवामान", "पाऊस", "weather", "rain", "forecast"],
    "scheme":  ["योजना", "सब्सिडी", "अनुदान", "किसान सम्मान", "scheme", "subsidy", "pm-kisan", "pm kisan", "yojana"],
    "pest":    ["कीट", "कीड", "रोग", "फवारणी", "छिड़काव", "पीला", "पीली", "पिवळ", "pest", "disease",
                "yellow", "spray", "insect", "aphid", "wilt"],
}
DOSAGE = ["dose", "dosage", "ml per", "grams per", "मात्रा", "प्रमाण", "कितना", "किती", "mg", "how much"]
CHEMICALS = ["pesticide", "insecticide", "imidacloprid", "दवा", "औषध", "कीटनाशक", "कीटकनाशक", "spray", "फवारणी", "छिड़काव"]
MARKETS = {"pune": "Pune", "पुणे": "Pune", "nagpur": "Nagpur", "नागपुर": "Nagpur", "नागपूर": "Nagpur",
           "lasalgaon": "Lasalgaon", "लासलगाव": "Lasalgaon", "लासलगांव": "Lasalgaon"}

def understand(text: str, lang_hint=None) -> Understanding:
    t = text.lower()
    lang = detect_lang(text)
    crop = find_crop(t)
    market = next((v for k, v in MARKETS.items() if k in t), None)
    intent = "other"
    for name in ["price", "weather", "scheme", "pest"]:
        if any(k in t for k in KW[name]):
            intent = name
            break
    if intent == "other" and crop:
        intent = "crop_advice"
    dosage = any(k in t for k in DOSAGE) and any(k in t for k in CHEMICALS)
    return Understanding(text=text, lang=lang, intent=intent, crop=crop, market=market, dosage_query=dosage)
