"""Local Verified RAG (Retrieval-Augmented Generation) engine.

Chunks verified service records, computes TF-IDF cosine similarity across
English, Tamil, and Hindi tokens (plus Tanglish aliases), and returns grounded
passages with source citations. Zero fabricated external sources.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

from app.schemas import SourceCitation

_TOKEN_RE = re.compile(r"[\w\u0B80-\u0BFF\u0900-\u097F]+", re.UNICODE)

# Lightweight bilingual / Tanglish alias map so Tamil/Tanglish queries retrieve verified English chunks too
ALIAS_EXPANSIONS: dict[str, list[str]] = {
    "வருமான": ["income", "certificate", "esevai"],
    "வருமானம்": ["income", "certificate", "esevai"],
    "varumana": ["income", "certificate"],
    "சான்றிதழ்": ["certificate"],
    "சாதி": ["community", "certificate"],
    "ஜாதி": ["community", "certificate"],
    "ஆதார்": ["aadhaar", "address", "update", "uidai"],
    "முகவரி": ["address", "aadhaar", "update"],
    "உதவித்தொகை": ["scholarship", "nsp", "education", "student"],
    "கல்வி": ["education", "scholarship"],
    "ஓய்வூதியம்": ["pension", "senior", "old", "age"],
    "முதியோர்": ["senior", "old", "age", "pension"],
    "மருத்துவ": ["health", "insurance", "cmchis"],
    "காப்பீடு": ["insurance", "cmchis", "health"],
    "விவசாய": ["farmer", "agriculture", "kisan", "pm"],
    "விவசாயி": ["farmer", "agriculture", "kisan"],
    "வேலை": ["employment", "exchange", "job"],
    "வங்கி": ["bank", "banking", "bsbda", "dbt", "savings"],
    "आय": ["income", "certificate"],
    "आधार": ["aadhaar", "address", "update"],
    "छात्रवृत्ति": ["scholarship", "nsp", "education"],
    "पेंशन": ["pension", "senior", "old", "age"],
    "किसान": ["kisan", "farmer", "agriculture"],
    "बैंक": ["bank", "banking", "savings", "dbt"],
    "स्वास्थ्य": ["health", "insurance", "cmchis"],
    "रोजगार": ["employment", "exchange"],
    "certificate": ["certificate", "income", "community"],
    "scholar": ["scholarship", "nsp", "education"],
}

STOPWORDS = {
    "the", "is", "are", "for", "and", "to", "of", "in", "on", "a", "an", "my",
    "me", "how", "what", "can", "i", "want", "need", "apply", "please", "with",
    "this", "that", "about", "tell", "give", "panna", "pannanum", "venum",
    "enakku", "enaku", "epdi", "eppadi", "la", "le", "or", "be",
}


def tokenize(text: str) -> list[str]:
    raw_tokens = [t.lower() for t in _TOKEN_RE.findall(text or "")]
    expanded: list[str] = []
    for tok in raw_tokens:
        if tok in STOPWORDS or len(tok) <= 1:
            continue
        expanded.append(tok)
        if tok in ALIAS_EXPANSIONS:
            expanded.extend(ALIAS_EXPANSIONS[tok])
    return expanded


def chunk_text(text: str, chunk_size: int = 420, overlap: int = 60) -> list[str]:
    cleaned = " ".join((text or "").split())
    if len(cleaned) <= chunk_size:
        return [cleaned] if cleaned else []
    chunks = []
    start = 0
    while start < len(cleaned):
        end = start + chunk_size
        chunks.append(cleaned[start:end])
        if end >= len(cleaned):
            break
        start = max(0, end - overlap)
    return chunks


class VerifiedRAGEngine:
    """In-memory TF-IDF retriever backed by persisted `knowledge_documents`."""

    def __init__(self) -> None:
        self._docs: list[dict[str, Any]] = []
        self._doc_tfs: list[Counter[str]] = []
        self._idf: dict[str, float] = {}

    async def rebuild_from_repo(self, repo: Any) -> int:
        docs = await repo.find_many("knowledge_documents", {"deleted_at": None}, limit=1000)
        self.index_documents(docs)
        return len(docs)

    def index_documents(self, docs: list[dict[str, Any]]) -> None:
        self._docs = docs
        self._doc_tfs = []
        df: Counter[str] = Counter()
        for doc in docs:
            combined = f"{doc.get('title', '')} {doc.get('service_slug', '')} {doc.get('category', '')} {doc.get('content', '')}"
            tf = Counter(tokenize(combined))
            self._doc_tfs.append(tf)
            for term in tf:
                df[term] += 1
        n = max(1, len(docs))
        self._idf = {term: math.log((n + 1) / (count + 1)) + 1.0 for term, count in df.items()}

    def retrieve(self, query: str, top_k: int = 3, min_score: float = 0.08) -> list[tuple[dict[str, Any], float]]:
        q_tokens = tokenize(query)
        if not q_tokens or not self._docs:
            return []
        q_tf = Counter(q_tokens)
        q_vec = {t: c * self._idf.get(t, 1.0) for t, c in q_tf.items()}
        q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0

        scored: list[tuple[dict[str, Any], float]] = []
        for doc, d_tf in zip(self._docs, self._doc_tfs):
            dot = 0.0
            d_norm_sq = 0.0
            for t, c in d_tf.items():
                w = c * self._idf.get(t, 1.0)
                d_norm_sq += w * w
                if t in q_vec:
                    dot += w * q_vec[t]
            d_norm = math.sqrt(d_norm_sq) or 1.0
            sim = dot / (q_norm * d_norm)
            if sim >= min_score:
                scored.append((doc, round(sim, 4)))

        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k]

    def to_citations(self, hits: list[tuple[dict[str, Any], float]]) -> list[SourceCitation]:
        citations: list[SourceCitation] = []
        for doc, _score in hits:
            content = str(doc.get("content", ""))
            citations.append(
                SourceCitation(
                    title=str(doc.get("title", "Verified Service Record")),
                    url=doc.get("url"),
                    last_verified_date=doc.get("last_verified_date"),
                    verification_status=str(doc.get("verification_status", "sample_demo")),
                    excerpt=content[:240] + ("…" if len(content) > 240 else ""),
                )
            )
        return citations


rag_engine = VerifiedRAGEngine()
