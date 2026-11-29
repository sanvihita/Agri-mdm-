import os, sys, unittest, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["LOG_PATH"] = os.path.join(tempfile.gettempdir(), "agri_test.jsonl")
from agri.pipeline import Assistant
from agri.models import Session
from agri.intent import detect_lang

class T(unittest.TestCase):
    def setUp(self): self.a = Assistant()
    def test_lang(self):
        self.assertEqual(detect_lang("माझ्या कापसाची पाने पिवळी का पडत आहेत"), "mr")
        self.assertEqual(detect_lang("मेरी कपास की पत्तियां पीली क्यों हैं"), "hi")
        self.assertEqual(detect_lang("cotton leaves yellow"), "en")
    def test_marathi_answer_cites_source_and_safety(self):
        r = self.a.handle_text("माझ्या कापसाची पाने पिवळी का पडत आहेत", Session())
        self.assertEqual(r.decision, "answer"); self.assertIn("स्रोत", r.text); self.assertIn("सावधानता", r.text)
        self.assertEqual(r.lang, "mr")
    def test_price_has_date(self):
        r = self.a.handle_text("कपास का भाव नागपुर मंडी में क्या है", Session())
        self.assertEqual(r.decision, "answer"); self.assertIn("Agmarknet", r.text)
    def test_weather_asks_location_then_answers(self):
        self.assertEqual(self.a.handle_text("आज मौसम कैसा रहेगा", Session()).reason, "NEED_LOCATION")
        r = self.a.handle_text("आज मौसम कैसा रहेगा", Session(state="Maharashtra"))
        self.assertEqual(r.decision, "answer")
    def test_low_asr_conf_asks_repeat(self):
        self.assertEqual(self.a.handle_text("cotton leaves yellow", Session(), asr_conf=0.2).decision, "ask_repeat")
    def test_dosage_refused(self):
        self.assertEqual(self.a.handle_text("imidacloprid dosage for cotton spray", Session()).reason, "DOSAGE_REFERRAL")
    def test_unapproved_never_retrieved(self):
        ids = [p.doc_id for p in self.a.kb.search("wheat fertilizer secret triple urea", crop="wheat")]
        self.assertNotIn("wheat-unapproved", ids)
    def test_audio_path(self):
        d = tempfile.mkdtemp(); p = os.path.join(d, "v.wav"); open(p, "wb").write(b"")
        open(os.path.join(d, "v.txt"), "w", encoding="utf-8").write("Why are my cotton leaves turning yellow?")
        r = self.a.handle_audio(p, Session()); self.assertTrue(r.audio_path)
if __name__ == "__main__": unittest.main()
