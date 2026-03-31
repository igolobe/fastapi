from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class IngestDocument(BaseModel):
    doc_id: str = Field(min_length=1, max_length=256)
    title: str = Field(min_length=1, max_length=512)
    text: str = Field(min_length=1, max_length=200_000)


class IngestRequest(BaseModel):
    documents: list[IngestDocument] = Field(min_length=1, max_length=500)


class IngestResponse(BaseModel):
    ingested: int


class QueryRequest(BaseModel):
    query: str = Field(min_length=1, max_length=10_000)


class CitationOut(BaseModel):
    doc_id: str
    title: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    citations: list[CitationOut]
    redactions_applied: int


class ChatMessage(BaseModel):
    role: str = Field(description="One of: system|user|assistant", pattern="^(system|user|assistant)$")
    content: str = Field(min_length=1, max_length=20_000)


class SupportCopilotRequest(BaseModel):
    conversation: list[ChatMessage] = Field(
        min_length=1,
        max_length=50,
        description="Conversation history; last user message is treated as the current query.",
    )
    customer_tier: Optional[str] = Field(
        default=None,
        description="Optional segmentation for tone/priority, e.g. 'retail', 'wealth', 'sme'.",
        max_length=64,
    )
    locale: Optional[str] = Field(default="en-US", max_length=16)


class NextBestAction(BaseModel):
    action: str = Field(min_length=1, max_length=256)
    rationale: str = Field(min_length=1, max_length=512)


class SupportCopilotResponse(BaseModel):
    reply: str
    next_best_actions: list[NextBestAction]
    escalate: bool
    escalation_reason: Optional[str] = None
    citations: list[CitationOut]
    redactions_applied: int
