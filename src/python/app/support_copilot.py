from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.domain import Citation
from app.governance import redact_pii
from app.llm import LLM
from app.retrieval import Retriever
from app.settings import settings
from app.support_policy import SupportPolicyResult, evaluate_support_policy


@dataclass(frozen=True)
class SupportCopilotAnswer:
    reply: str
    next_best_actions: list[dict[str, str]]
    escalate: bool
    escalation_reason: Optional[str]
    citations: list[Citation]
    redactions_applied: int


def _compose_support_prompt(
    *, user_query: str, citations: list[Citation], disclaimer: Optional[str]
) -> str:
    sources = "\n".join([f"- {c.title} ({c.doc_id})" for c in citations]) if citations else "- (none)"
    footer = f"\n\nSources consulted:\n{sources}"
    if disclaimer:
        footer = f"\n\n{disclaimer}" + footer
    return f"{user_query}{footer}"


class SupportCopilotService:
    def __init__(self, *, retriever: Retriever, llm: LLM) -> None:
        self._retriever = retriever
        self._llm = llm

    async def reply(self, *, conversation: list[dict[str, str]]) -> SupportCopilotAnswer:
        last_user = next((m["content"] for m in reversed(conversation) if m["role"] == "user"), "")
        redactions_applied = 0

        user_text = last_user
        if settings.pii_redaction_enabled:
            rr = redact_pii(user_text)
            user_text = rr.text
            redactions_applied += rr.redactions_applied

        policy: SupportPolicyResult = evaluate_support_policy(user_text)

        retrieved = self._retriever.retrieve(user_text, top_k=settings.rag_top_k)
        citations = [Citation(doc_id=r.doc_id, title=r.title, score=r.score) for r in retrieved]

        # Generate response using LLM interface.
        prompt = _compose_support_prompt(user_query=user_text, citations=citations, disclaimer=policy.disclaimer)
        llm_resp = await self._llm.generate(query=prompt, context=retrieved)

        # Next-best-actions (simple baseline; production should be model/tool-driven).
        nbas: list[dict[str, str]] = []
        if policy.escalate:
            nbas.append(
                {
                    "action": "Escalate to assisted support",
                    "rationale": policy.reason or "Requires additional verification/handling.",
                }
            )
        else:
            nbas.append({"action": "Ask one clarifying question", "rationale": "Improve resolution accuracy."})
            nbas.append({"action": "Provide steps and confirm outcome", "rationale": "Ensure issue is resolved."})

        return SupportCopilotAnswer(
            reply=llm_resp.answer,
            next_best_actions=nbas,
            escalate=policy.escalate,
            escalation_reason=policy.reason,
            citations=citations,
            redactions_applied=redactions_applied,
        )
