"""Hybrid retrieval: BM25 + dense (hashed char n-gram stand-in) fused with RRF, metadata filter,
approval filter, lightweight lexical reranker.
Production: swap `_vec` for BGE-M3 / multilingual-e5 + Qdrant, and the rerank for a cross-encoder."""
import json, math, re, zlib
from collections import Counter
from .models import Passage

TOK = re.compile(r"[^\s.,;:!?()\[\]\"'।‘’“”]+")
STOP = set("""the a an is are of to in for and or my me i what why how do does can on at it this that with
है हैं का की के को में से पर और क्या क्यों कैसे मेरी मेरे मेरा कितना कितनी रही रहे हो
आहे आहेत काय का कसे माझ्या माझी माझा ला ची चा चे मध्ये आणि किती पडत करावे""".split())

def tokens(t): return TOK.findall(t.lower())
def content_tokens(t): return [w for w in tokens(t) if w not in STOP and len(w) > 1]

def _vec(text, dim=1024):
    v = Counter()
    for w in content_tokens(text):
        w = f"^{w}$"
        for i in range(len(w) - 2):
            v[zlib.crc32(w[i:i + 3].encode()) % dim] += 1
    n = math.sqrt(sum(x * x for x in v.values())) or 1.0
    return {k: x / n for k, x in v.items()}

def _cos(a, b): return sum(x * b.get(k, 0.0) for k, x in a.items())

class KnowledgeBase:
    def __init__(self, path):
        docs = json.load(open(path, encoding="utf-8"))
        self.docs = [d for d in docs if d.get("approved")]   # only verified content is retrievable
        self.toks = [content_tokens(d["text"]) for d in self.docs]
        self.vecs = [_vec(d["text"]) for d in self.docs]
        self.avgdl = sum(map(len, self.toks)) / max(len(self.toks), 1)
        df = Counter(w for t in self.toks for w in set(t))
        N = len(self.docs)
        self.idf = {w: math.log(1 + (N - n + .5) / (n + .5)) for w, n in df.items()}

    def _bm25(self, q, i, k1=1.5, b=.75):
        tf = Counter(self.toks[i]); dl = len(self.toks[i]); s = 0.0
        for w in set(q):
            if w in tf:
                s += self.idf[w] * tf[w] * (k1 + 1) / (tf[w] + k1 * (1 - b + b * dl / self.avgdl))
        return s

    def search(self, query, crop=None, lang=None, k=5):
        q = content_tokens(query); qv = _vec(query)
        cand = [i for i, d in enumerate(self.docs) if not crop or d.get("crop") in (crop, None, "")]
        sparse = sorted(cand, key=lambda i: -self._bm25(q, i))
        dense = sorted(cand, key=lambda i: -_cos(qv, self.vecs[i]))
        rrf = Counter()
        for ranking in (sparse, dense):
            for r, i in enumerate(ranking):
                rrf[i] += 1 / (60 + r + 1)
        out = []
        for i, _ in rrf.most_common(k * 2):
            d = self.docs[i]; dt = set(self.toks[i]); qs = set(q)
            hit = sum(1 for w in qs if w in dt or any(len(w) > 4 and w[:4] == x[:4] for x in dt))
            cov = hit / max(len(qs), 1)
            score = cov + (0.15 if lang and d["lang"] == lang else 0) + 0.1 * _cos(qv, self.vecs[i])
            out.append(Passage(d["id"], d["text"], d["source"], d.get("crop"), d["lang"], score))
        return sorted(out, key=lambda p: -p.score)[:k]
