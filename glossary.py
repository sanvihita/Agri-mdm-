"""Glossary: spoken/regional crop names -> canonical English crop id.
Extend per language/dialect; protects crop and scheme names from mistranslation."""
CROPS = {
    "cotton": ["cotton", "कपास", "कापूस", "कापस"],
    "wheat": ["wheat", "गेहूं", "गेहू", "गहू", "गव्हा"],
    "onion": ["onion", "प्याज", "कांदा", "कांद्या"],
    "tomato": ["tomato", "टमाटर", "टोमॅटो", "टोमाटो"],
    "rice": ["rice", "paddy", "धान", "चावल", "भात"],
    "soybean": ["soybean", "सोयाबीन"],
}

def find_crop(text: str):
    t = text.lower()
    for crop, names in CROPS.items():
        if any(n in t for n in names):
            return crop
    return None
