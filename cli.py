"""Try it in the terminal:  python cli.py   (optionally: state=Maharashtra to set location)"""
from agri.pipeline import Assistant
from agri.models import Session
a, s = Assistant(), Session()
print("Ask in English/Hindi/Marathi. 'state=Maharashtra' sets location. Ctrl-C to quit.")
while True:
    t = input("\n> ").strip()
    if t.startswith("state="): s.state = t[6:]; print("ok"); continue
    r = a.handle_text(t, s); print(f"[{r.decision}/{r.reason} conf={r.confidence:.2f}] {r.text}")
