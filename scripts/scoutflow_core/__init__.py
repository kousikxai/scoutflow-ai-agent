"""SCOUTFLOW AI core safety gates (stdlib only).

These functions are the deterministic reference implementation of the rules in
SKILL.md. The agent calls them (or re-implements them faithfully) before every
send, follow-up, reply and demo deploy. They never perform network I/O.
"""
from .gates import (  # noqa: F401
    GateResult,
    ReplyResult,
    candidate_keys,
    classify_reply,
    find_duplicate,
    followup_gate,
    idempotency_key,
    is_suppressed,
    normalize_domain,
    normalize_phone,
    send_gate,
    similarity,
    validate_demo,
    validate_message,
)
