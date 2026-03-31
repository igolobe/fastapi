from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class RedactionResult:
    text: str
    redactions_applied: int


_EMAIL = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b")
_PAN = re.compile(r"\b(?:\d[ -]*?){13,19}\b")  # rough payment card pattern
_SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def redact_pii(text: str) -> RedactionResult:
    redactions = 0

    def _sub(pattern: re.Pattern[str], repl: str, s: str) -> str:
        nonlocal redactions
        new_s, n = pattern.subn(repl, s)
        redactions += n
        return new_s

    out = text
    out = _sub(_EMAIL, "[REDACTED_EMAIL]", out)
    out = _sub(_SSN, "[REDACTED_SSN]", out)
    out = _sub(_PAN, "[REDACTED_PAN]", out)
    return RedactionResult(text=out, redactions_applied=redactions)
