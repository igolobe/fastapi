from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Protocol

from app.domain import Document, RetrievedChunk

try:
    from rank_bm25 import BM25Okapi
except ModuleNotFoundError:  # pragma: no cover
    BM25Okapi = None  # type: ignore[assignment]


class Retriever(Protocol):
    def ingest(self, documents: list[Document]) -> None: ...

    def retrieve(self, query: str, *, top_k: int) -> list[RetrievedChunk]: ...


@dataclass
class _IndexedDoc:
    doc: Document
    tokens: list[str]


def _tokenize(text: str) -> list[str]:
    return [
        t for t in "".join(ch.lower() if ch.isalnum() else " " for ch in text).split() if t
    ]


def _fallback_score(query_tokens: list[str], doc_tokens: list[str]) -> float:
    if not query_tokens or not doc_tokens:
        return 0.0
    s = set(doc_tokens)
    return float(sum(1 for t in query_tokens if t in s))


class BM25InMemoryRetriever:
    def __init__(self) -> None:
        self._docs: list[_IndexedDoc] = []
        self._bm25: Optional[object] = None

    def ingest(self, documents: list[Document]) -> None:
        for d in documents:
            self._docs.append(_IndexedDoc(doc=d, tokens=_tokenize(f"{d.title}\n{d.text}")))

        if BM25Okapi is None:
            self._bm25 = None
            return

        corpus = [x.tokens for x in self._docs]
        self._bm25 = BM25Okapi(corpus) if corpus else None

    def retrieve(self, query: str, *, top_k: int) -> list[RetrievedChunk]:
        if not self._docs:
            return []

        q = _tokenize(query)

        if self._bm25 is None:
            scored = [(i, _fallback_score(q, d.tokens)) for i, d in enumerate(self._docs)]
        else:
            scores = self._bm25.get_scores(q)  # type: ignore[union-attr]
            scored = list(enumerate(scores))

        ranked = sorted(scored, key=lambda x: x[1], reverse=True)[:top_k]
        out: list[RetrievedChunk] = []
        for idx, score in ranked:
            d = self._docs[idx].doc
            out.append(RetrievedChunk(doc_id=d.doc_id, title=d.title, text=d.text, score=float(score)))
        return out
