from __future__ import annotations

from fastapi import FastAPI

from app.api_models import (
    CitationOut,
    IngestRequest,
    IngestResponse,
    NextBestAction,
    QueryRequest,
    QueryResponse,
    SupportCopilotRequest,
    SupportCopilotResponse,
)
from app.domain import Document
from app.llm import SafeSynthesisLLM
from app.logging import audit_event, configure_logging, get_logger
from app.middleware import CorrelationIdMiddleware, get_correlation_id
from app.rag import RAGService
from app.retrieval import BM25InMemoryRetriever
from app.settings import settings
from app.support_copilot import SupportCopilotService

configure_logging()
logger = get_logger(__name__, correlation_id_getter=get_correlation_id)

app = FastAPI(title=settings.service_name)
app.add_middleware(CorrelationIdMiddleware)

_retriever = BM25InMemoryRetriever()
_llm = SafeSynthesisLLM()

_rag = RAGService(retriever=_retriever, llm=_llm)
_support = SupportCopilotService(retriever=_retriever, llm=_llm)


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/rag/ingest", response_model=IngestResponse)
async def ingest(req: IngestRequest) -> IngestResponse:
    docs = [Document(doc_id=d.doc_id, title=d.title, text=d.text) for d in req.documents]
    _rag.ingest(docs)

    audit_event(
        logger,
        "rag.ingest",
        {"doc_count": len(docs)},
    )
    return IngestResponse(ingested=len(docs))


@app.post("/v1/rag/query", response_model=QueryResponse)
async def query(req: QueryRequest) -> QueryResponse:
    ans = await _rag.query(req.query)

    audit_event(
        logger,
        "rag.query",
        {
            "query_len": len(req.query),
            "citations": [c.doc_id for c in ans.citations],
            "redactions_applied": ans.redactions_applied,
        },
    )

    return QueryResponse(
        answer=ans.answer,
        citations=[CitationOut(doc_id=c.doc_id, title=c.title, score=c.score) for c in ans.citations],
        redactions_applied=ans.redactions_applied,
    )


@app.post("/v1/support/reply", response_model=SupportCopilotResponse)
async def support_reply(req: SupportCopilotRequest) -> SupportCopilotResponse:
    conversation = [m.model_dump() for m in req.conversation]
    ans = await _support.reply(conversation=conversation)

    audit_event(
        logger,
        "support.reply",
        {
            "message_count": len(conversation),
            "escalate": ans.escalate,
            "citations": [c.doc_id for c in ans.citations],
            "redactions_applied": ans.redactions_applied,
        },
    )

    return SupportCopilotResponse(
        reply=ans.reply,
        next_best_actions=[NextBestAction(**a) for a in ans.next_best_actions],
        escalate=ans.escalate,
        escalation_reason=ans.escalation_reason,
        citations=[CitationOut(doc_id=c.doc_id, title=c.title, score=c.score) for c in ans.citations],
        redactions_applied=ans.redactions_applied,
    )
