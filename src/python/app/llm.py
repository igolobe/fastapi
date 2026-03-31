from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from app.domain import RetrievedChunk


@dataclass(frozen=True)
class LLMResponse:
    answer: str


class LLM(Protocol):
    async def generate(self, *, query: str, context: list[RetrievedChunk]) -> LLMResponse: ...


class SafeSynthesisLLM:
    """
    Default local implementation intended for enterprise scaffolding.

    - Does not call external providers.
    - Produces a grounded synthesis using retrieved context only.
    """

    async def generate(self, *, query: str, context: list[RetrievedChunk]) -> LLMResponse:
        if not context:
            return LLMResponse(
                answer=(
                    "I don’t have enough indexed information to answer that. "
                    "Please ingest relevant documents or refine the query."
                )
            )

        bullets = []
        for c in context[:5]:
            snippet = c.text.strip().replace("\n", " ")
            snippet = snippet[:240] + ("…" if len(snippet) > 240 else "")
            bullets.append(f"- {c.title}: {snippet}")

        answer = (
            f"Query: {query}\n\n"
            "Grounded summary (from retrieved sources):\n"
            + "\n".join(bullets)
        )
        return LLMResponse(answer=answer)
