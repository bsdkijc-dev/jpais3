"""JPAIS 3.0 — Zero-Dependency BM25 Keyword Retrieval Prototype (Milestone 8).

Runs purely with Python standard library on the synthetic S0 corpus so retrieval
and evaluation are reproducible even without external vector/LLM services.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Iterable


_TOKEN_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


@dataclass(frozen=True)
class RetrievalHit:
    document_id: str
    score: float
    classification: str
    title: str


class BM25Index:
    """Minimal Okapi BM25 index (k1=1.5, b=0.75) with classification filtering."""

    def __init__(self, documents: Iterable[dict], *, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.docs = list(documents)
        self.doc_tokens: list[list[str]] = [tokenize(f"{d.get('title', '')} {d.get('text', '')}") for d in self.docs]
        self.doc_freqs: Counter[str] = Counter()
        self.term_freqs: list[Counter[str]] = []
        self.doc_lens: list[int] = []

        for toks in self.doc_tokens:
            tf = Counter(toks)
            self.term_freqs.append(tf)
            self.doc_lens.append(len(toks))
            for term in tf:
                self.doc_freqs[term] += 1

        self.avgdl = (sum(self.doc_lens) / len(self.doc_lens)) if self.doc_lens else 0.0
        self.n_docs = len(self.docs)

    def _idf(self, term: str) -> float:
        df = self.doc_freqs.get(term, 0)
        return math.log(1.0 + (self.n_docs - df + 0.5) / (df + 0.5))

    def search(
        self,
        query: str,
        *,
        top_k: int = 3,
        allowed_classifications: set[str] | None = None,
    ) -> list[RetrievalHit]:
        q_tokens = tokenize(query)
        hits: list[RetrievalHit] = []
        for idx, doc in enumerate(self.docs):
            cls = doc.get("classification", "public")
            if allowed_classifications is not None and cls not in allowed_classifications:
                continue
            tf = self.term_freqs[idx]
            dl = self.doc_lens[idx]
            score = 0.0
            for term in q_tokens:
                freq = tf.get(term, 0)
                if freq == 0:
                    continue
                idf = self._idf(term)
                denom = freq + self.k1 * (1.0 - self.b + self.b * (dl / max(self.avgdl, 1e-9)))
                score += idf * (freq * (self.k1 + 1.0)) / denom
            if score > 0.0:
                hits.append(
                    RetrievalHit(
                        document_id=doc["document_id"],
                        score=round(score, 6),
                        classification=cls,
                        title=doc.get("title", ""),
                    )
                )
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:top_k]
