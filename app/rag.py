"""استرجاع بسيط من قاعدة المعرفة (RAG) باستخدام TF-IDF.

كل ملف .md أو .txt داخل مجلد data يُقسّم إلى مقاطع حسب العناوين/الفقرات.
TF-IDF على مستوى الأحرف (char n-grams) يعمل جيداً مع العربية دون الحاجة لمحلل صرفي.
"""
import glob
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from . import config


def _load_chunks() -> list[dict]:
    chunks = []
    paths = glob.glob(os.path.join(config.DATA_DIR, "*.md")) + \
            glob.glob(os.path.join(config.DATA_DIR, "*.txt"))
    for path in sorted(paths):
        with open(path, encoding="utf-8") as f:
            text = f.read()
        # قسّم عند العناوين أو الأسطر الفارغة المزدوجة
        parts = re.split(r"\n(?=#{1,3} )|\n\s*\n", text)
        for p in parts:
            p = p.strip()
            if len(p) > 30:
                chunks.append({"source": os.path.basename(path), "text": p})
    return chunks


class KnowledgeBase:
    def __init__(self):
        self.chunks = _load_chunks()
        self.vectorizer = None
        self.matrix = None
        if self.chunks:
            self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))
            self.matrix = self.vectorizer.fit_transform([c["text"] for c in self.chunks])

    def search(self, query: str, k: int = 3, min_score: float = 0.08) -> list[dict]:
        if not self.chunks:
            return []
        q = self.vectorizer.transform([query])
        scores = cosine_similarity(q, self.matrix).ravel()
        top = scores.argsort()[::-1][:k]
        return [
            {**self.chunks[i], "score": float(scores[i])}
            for i in top if scores[i] >= min_score
        ]
