from __future__ import annotations

from dataclasses import dataclass

from app.domain import Citation, Document
from app.governance import redact_pii
from app.llm import LLM, LLMResponse
from app.retrieval import Retriever
from app.settings import settings


@dataclass(frozen=True)
class RAGAnswer:
    answer: str
    citations: list[Citation]
    redactions_applied: int


class RAGService:
    def __init__(self, *, retriever: Retriever, llm: LLM) -> None:
        self._retriever = retriever
        self._llm = llm

    def ingest(self, documents: list[Document]) -> None:
        self._retriever.ingest(documents)

    async def query(self, query: str) -> RAGAnswer:
        redactions_applied = 0
        q = query
        if settings.pii_redaction_enabled:
            rr = redact_pii(q)
            q = rr.text
            redactions_applied += rr.redactions_applied

        retrieved = self._retriever.retrieve(q, top_k=settings.rag_top_k)

        # Optional: redact retrieved context before sending to an external provider.
        # For the default local LLM, this still keeps the pattern consistent.
        if settings.pii_redaction_enabled and retrieved:
            redacted = []
            for r in retrieved:
                rr = redact_pii(r.text)
                redactions_applied += rr.redactions_applied
                redacted.append(type(r)(doc_id=r.doc_id, title=r.title, text=rr.text, score=r.score))
            retrieved = redacted

        llm_resp: LLMResponse = await self._llm.generate(query=q, context=retrieved)

        citations = [Citation(doc_id=r.doc_id, title=r.title, score=r.score) for r in retrieved]
        return RAGAnswer(
            answer=llm_resp.answer, citations=citations, redactions_applied=redactions_applied
        )
