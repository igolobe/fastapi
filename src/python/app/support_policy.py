from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class SupportPolicyResult:
    allowed: bool
    escalate: bool
    reason: Optional[str]
    disclaimer: Optional[str]


_DEFAULT_DISCLAIMER = (
    "I can share general information and help troubleshoot. "
    "For account-specific changes or sensitive verification, I’ll guide you to a secure channel."
)


def evaluate_support_policy(user_text: str) -> SupportPolicyResult:
    """
    Baseline enterprise policy hooks (extend in real deployments):
    - Escalate for security/compromise scenarios.
    - Avoid regulated advice (investments/credit decisions) in automated replies.
    """
    text = user_text.lower()

    security_triggers = [
        "account hacked",
        "unauthorized",
        "stolen phone",
        "phishing",
        "identity theft",
        "card stolen",
        "fraud transaction",
    ]
    if any(t in text for t in security_triggers):
        return SupportPolicyResult(
            allowed=True,
            escalate=True,
            reason="Potential security/fraud scenario requires assisted handling.",
            disclaimer=_DEFAULT_DISCLAIMER,
        )

    regulated_advice = ["should i invest", "which stock", "guaranteed return", "approve my loan"]
    if any(t in text for t in regulated_advice):
        return SupportPolicyResult(
            allowed=True,
            escalate=True,
            reason="Potential regulated advice request; route to an approved workflow.",
            disclaimer=_DEFAULT_DISCLAIMER,
        )

    return SupportPolicyResult(allowed=True, escalate=False, reason=None, disclaimer=_DEFAULT_DISCLAIMER)
