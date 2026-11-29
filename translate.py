"""Translation adapter (Module 4). Prototype avoids translation by keeping the KB multilingual
(direct multilingual retrieval). To add translate-then-retrieve, implement IndicTrans2/NLLB here
and protect glossary terms with placeholders before translating."""
class NoopTranslator:
    def translate(self, text: str, src: str, tgt: str) -> str:
        return text
