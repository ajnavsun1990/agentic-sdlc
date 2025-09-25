"""
Module: app.core.utils

Purpose
  Common helpers for PII redaction, JSON validation/repair, and
  placeholder delta application.

Exposed API
  - redact_pii(text: str) -> str
  - validate_or_repair(raw: str, model) -> dict
  - apply_deltas(doc: dict, deltas: list[str]) -> dict
"""
import re
import json
from typing import List, Dict, Any


PII_PATTERNS = [
    r"\b[0-9]{13,16}\b",
    r"\b[0-9]{3}-[0-9]{2}-[0-9]{4}\b",
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
]


def redact_pii(text: str) -> str:
    """Mask common PII patterns in a string.

    Args:
        text: Input text possibly containing PII.

    Returns:
        The text with matches replaced by [REDACTED].
    """
    red = text
    for pat in PII_PATTERNS:
        red = re.sub(pat, "[REDACTED]", red)
    return red


def attempt_repair(raw: str) -> str:
    """Naively attempt to fix unbounded or imbalanced JSON payloads.

    Heuristics:
      - Ensure a leading '{'
      - Ensure braces are balanced by appending a trailing '}' when
        there are more opening than closing braces
    """
    s = raw.strip()
    # ensure JSON object boundaries
    added_leading = False
    if not s.startswith("{"):
        s = "{" + s
        added_leading = True
    # balance braces if needed
    if s.count("{") > s.count("}"):
        s = s + "}"
    elif not s.endswith("}") and added_leading:
        # if we added a leading brace and last char isn't '}', close it
        s = s + "}"
    return s


def validate_or_repair(raw: str, model) -> Dict[str, Any]:
    """Validate JSON string against a Pydantic model; attempt repair on fail.

    Args:
        raw: JSON text as returned by an agent/LLM.
        model: Pydantic BaseModel class used for validation.

    Returns:
        Parsed dictionary conforming to the model shape, after optional repair.
    """
    try:
        return model.model_validate_json(raw).model_dump()
    except Exception:
        repaired = attempt_repair(raw)
        return model.model_validate_json(repaired).model_dump()


def apply_deltas(doc: Dict[str, Any], deltas: List[str]) -> Dict[str, Any]:
    """Apply requested deltas to a document (placeholder implementation).

    For MVP this is a no-op; orchestration re-prompts the drafter with
    delta context. Future versions may implement structured patching.
    """
    return doc


