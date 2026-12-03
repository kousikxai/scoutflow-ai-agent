"""Deterministic safety gates for SCOUTFLOW AI.

Design rule: every gate FAILS CLOSED. Missing data means "blocked", never "allowed".
All functions are pure (no network, no file writes) so they can be unit-tested with mocks.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Iterable, Optional
from urllib.parse import urlparse

try:  # zoneinfo needs system tz data; fail closed if unavailable
    from zoneinfo import ZoneInfo
except Exception:  # pragma: no cover
    ZoneInfo = None  # type: ignore

# --------------------------------------------------------------------------- #
# Identifiers / de-duplication
# --------------------------------------------------------------------------- #

# Hosts that many unrelated businesses share. A match on these must NOT merge leads.
SHARED_HOSTS = {
    "facebook.com", "m.facebook.com", "instagram.com", "linktr.ee", "linkedin.com",
    "twitter.com", "x.com", "youtube.com", "wa.me", "wixsite.com", "business.site",
    "sites.google.com", "google.com", "maps.google.com", "justdial.com", "yelp.com",
    "tripadvisor.com", "yellowpages.com", "wordpress.com", "blogspot.com",
}

FREE_MAIL_DOMAINS = {
    "gmail.com", "googlemail.com", "yahoo.com", "outlook.com", "hotmail.com",
    "live.com", "icloud.com", "proton.me", "protonmail.com", "aol.com", "rediffmail.com",
}


def normalize_domain(url_or_domain: Optional[str]) -> Optional[str]:
    if not url_or_domain:
        return None
    s = url_or_domain.strip().lower()
    if "@" in s and "://" not in s:  # an email address
        s = s.split("@", 1)[1]
    if "://" not in s:
        s = "http://" + s
    host = urlparse(s).hostname or ""
    if host.startswith("www."):
        host = host[4:]
    return host or None


def normalize_phone(phone: Optional[str]) -> Optional[str]:
    if not phone:
        return None
    digits = re.sub(r"\D", "", phone)
    if len(digits) < 7:
        return None
    return "+" + digits if phone.strip().startswith("+") else digits


def _slug(s: Optional[str]) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


def candidate_keys(
    place_id: Optional[str] = None,
    website: Optional[str] = None,
    phone: Optional[str] = None,
    name: Optional[str] = None,
    city: Optional[str] = None,
    country: Optional[str] = None,
) -> list[str]:
    """Return every identifier we can derive for a business.

    A lead is a duplicate if ANY key matches an existing lead's keys. Strongest first.
    """
    keys: list[str] = []
    if place_id:
        keys.append(f"place:{place_id.strip()}")
    dom = normalize_domain(website)
    if dom and dom not in SHARED_HOSTS:
        keys.append(f"domain:{dom}")
    ph = normalize_phone(phone)
    if ph:
        keys.append(f"phone:{ph}")
    if name and city:
        keys.append(f"name:{_slug(name)}|{_slug(city)}|{_slug(country)}")
    return keys


def find_duplicate(candidate: Iterable[str], existing_leads: Iterable[dict]) -> Optional[dict]:
    cand = set(candidate)
    if not cand:
        return None
    for lead in existing_leads:
        if cand & set(lead.get("keys", [])):
            return lead
    return None


def idempotency_key(lead_key: str, kind: str, sequence: int) -> str:
    """Stable key stored in Notion BEFORE sending so a retry can never double-send."""
    raw = f"{lead_key}|{kind}|{sequence}".encode()
    return hashlib.sha256(raw).hexdigest()[:32]


# --------------------------------------------------------------------------- #
# Suppression
# --------------------------------------------------------------------------- #

def is_suppressed(email: Optional[str], entries: Iterable[dict]) -> bool:
    """entries: [{'email': 'a@b.com'} | {'domain': 'b.com'}]. Fails closed on bad input."""
    if not email or "@" not in email:
        return True
    email = email.strip().lower()
    domain = email.split("@", 1)[1]
    for e in entries:
        if e.get("email") and e["email"].strip().lower() == email:
            return True
        d = (e.get("domain") or "").strip().lower()
        if d and d == domain and d not in FREE_MAIL_DOMAINS:
            return True
    return False


# --------------------------------------------------------------------------- #
# Send / follow-up gates
# --------------------------------------------------------------------------- #

@dataclass
class GateResult:
    allowed: bool
    reasons: list[str] = field(default_factory=list)

    def __bool__(self) -> bool:
        return self.allowed


TERMINAL_STATUSES = {
    "not_interested", "unsubscribed", "do_not_contact", "wrong_contact", "bounced",
    "won", "lost", "needs_review", "closed",
}
_DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
MAX_SEND_RETRIES = 3


def _in_window(config: dict, now: datetime) -> bool:
    sched = config.get("schedule") or {}
    tz = sched.get("timezone")
    if not tz or ZoneInfo is None:
        return False
    try:
        local = now.astimezone(ZoneInfo(tz))
    except Exception:
        return False
    days = [d.lower()[:3] for d in sched.get("send_days", [])]
    if _DAYS[local.weekday()] not in days:
        return False
    win = sched.get("send_window") or {}
    try:
        sh, sm = map(int, win["start"].split(":"))
        eh, em = map(int, win["end"].split(":"))
    except Exception:
        return False
    minutes = local.hour * 60 + local.minute
    return sh * 60 + sm <= minutes < eh * 60 + em


def send_gate(
    config: dict,
    lead: dict,
    state: dict,
    now: datetime,
    suppression: Iterable[dict],
    kind: str = "initial",
) -> GateResult:
    """Decide whether ONE email may be sent right now. Collects every failing reason.

    state: {'integrations_ok': bool, 'email_send_verified': bool,
            'sent_today': int}
    lead:  {'email','country','category','status','initial_sent_at','send_failures',
            'keys': [...]}
    """
    why: list[str] = []
    auto = config.get("automation") or {}
    comp = config.get("compliance") or {}
    tgt = config.get("targeting") or {}
    limits = config.get("limits") or {}

    # --- global controls ---
    if auto.get("paused", True):
        why.append("automation_paused")
    if auto.get("mode") != "auto_send":
        why.append("mode_not_auto_send")
    if not comp.get("legal_acknowledged", False):
        why.append("legal_not_acknowledged")
    if not (comp.get("sender_postal_address") or "").strip():
        why.append("missing_sender_postal_address")
    if not (config.get("agency") or {}).get("name"):
        why.append("missing_agency_identity")

    # --- integrations ---
    if not state.get("integrations_ok", False):
        why.append("required_integration_unavailable")
    if not state.get("email_send_verified", False):
        why.append("email_send_capability_unverified")

    # --- targeting ---
    regions = {r.strip().lower() for r in tgt.get("regions", [])}
    if not regions:
        why.append("no_allowed_regions_configured")
    elif (lead.get("country") or "").strip().lower() not in regions:
        why.append("region_not_allowed")
    cat = (lead.get("category") or "").strip().lower()
    if cat in {c.strip().lower() for c in tgt.get("excluded_categories", [])}:
        why.append("category_excluded")
    allowed_cats = {c.strip().lower() for c in tgt.get("categories", [])}
    if allowed_cats and cat not in allowed_cats:
        why.append("category_not_targeted")

    # --- recipient state ---
    if is_suppressed(lead.get("email"), suppression):
        why.append("suppressed_or_invalid_email")
    if lead.get("status") in TERMINAL_STATUSES:
        why.append("lead_in_terminal_status")
    if kind == "initial" and lead.get("initial_sent_at"):
        why.append("duplicate_initial_outreach")
    if lead.get("send_failures", 0) >= MAX_SEND_RETRIES:
        why.append("retry_limit_reached")

    # --- volume + schedule ---
    limit = limits.get("daily_email_send")
    if not isinstance(limit, int) or limit <= 0:
        why.append("daily_limit_not_configured")
    elif state.get("sent_today", 0) >= limit:
        why.append("daily_limit_reached")
    if not _in_window(config, now):
        why.append("outside_send_window")

    return GateResult(not why, why)


def followup_gate(
    config: dict,
    lead: dict,
    state: dict,
    now: datetime,
    suppression: Iterable[dict],
) -> GateResult:
    """Everything send_gate checks, plus follow-up specific rules.

    lead adds: 'replied': bool, 'followups_sent': int, 'last_sent_at': datetime
    """
    base = send_gate(config, lead, state, now, suppression, kind="followup")
    why = list(base.reasons)
    fu = config.get("followups") or {}
    max_fu = fu.get("max_followups")
    intervals = fu.get("intervals_days") or []
    sent = lead.get("followups_sent", 0)

    if lead.get("replied"):
        why.append("prospect_replied")
    if not lead.get("initial_sent_at"):
        why.append("no_initial_email_sent")
    if not isinstance(max_fu, int) or max_fu <= 0:
        why.append("followups_not_configured")
    elif sent >= max_fu:
        why.append("followup_limit_reached")
    if sent >= len(intervals):
        if "followup_limit_reached" not in why:
            why.append("no_interval_configured_for_this_followup")
    else:
        last = lead.get("last_sent_at")
        if not last:
            why.append("missing_last_sent_at")
        elif now < last + timedelta(days=intervals[sent]):
            why.append("interval_not_elapsed")
    return GateResult(not why, why)


# --------------------------------------------------------------------------- #
# Message + demo validation
# --------------------------------------------------------------------------- #

def validate_message(subject: str, body: str, config: dict, demo_url: Optional[str] = None) -> GateResult:
    why: list[str] = []
    comp = config.get("compliance") or {}
    agency = config.get("agency") or {}
    text = f"{subject}\n{body}".lower()

    if not subject.strip():
        why.append("empty_subject")
    addr = (comp.get("sender_postal_address") or "").strip().lower()
    if not addr or addr not in text:
        why.append("missing_postal_address_in_message")
    opt = (comp.get("opt_out_line") or "").strip().lower()
    if not opt or opt not in text:
        why.append("missing_opt_out_line")
    name = (agency.get("name") or "").strip().lower()
    if not name or name not in text:
        why.append("missing_sender_identity")
    if re.match(r"^\s*(re|fwd?):", subject.strip(), re.I):
        why.append("deceptive_reply_or_forward_prefix")
    if demo_url:
        if demo_url not in body:
            why.append("demo_link_missing")
        if not re.search(r"not (your|the) official website|concept demo|demo (only|concept)", text):
            why.append("demo_not_labelled_as_demo")
    for banned in comp.get("banned_phrases", []):
        if banned.lower() in text:
            why.append(f"banned_phrase:{banned}")
    if re.search(r"\b(guarantee[sd]?|#1 ranking|double your (sales|revenue))\b", text):
        why.append("unsupported_claim")
    return GateResult(not why, why)


_SECRET_PATTERNS = [
    r"AKIA[0-9A-Z]{16}", r"ghp_[A-Za-z0-9]{30,}", r"github_pat_[A-Za-z0-9_]{30,}",
    r"sk-[A-Za-z0-9]{20,}", r"xox[baprs]-[A-Za-z0-9-]{10,}", r"secret_[A-Za-z0-9]{30,}",
    r"ntn_[A-Za-z0-9]{30,}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    r"(?i)(api[_-]?key|token|password|secret)\s*[:=]\s*['\"][A-Za-z0-9_\-/+=]{16,}['\"]",
]


def validate_demo(html: str, business_name: str) -> GateResult:
    why: list[str] = []
    low = html.lower()
    if "<title>" not in low:
        why.append("missing_title")
    if 'name="viewport"' not in low and "name='viewport'" not in low:
        why.append("missing_viewport_meta")
    if business_name.strip().lower() not in low:
        why.append("business_name_missing")
    if not re.search(r"not (the |its )?official website|concept demo", low):
        why.append("missing_demo_disclaimer")
    if "lorem ipsum" in low:
        why.append("lorem_ipsum_present")
    for pat in _SECRET_PATTERNS:
        if re.search(pat, html):
            why.append("secret_like_string_in_demo")
            break
    return GateResult(not why, why)


def _tokens(html: str) -> set[str]:
    colors = set(re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", html))
    text = re.sub(r"<style.*?</style>|<script.*?</script>|<[^>]+>", " ", html, flags=re.S | re.I)
    words = set(re.findall(r"[a-zA-Z]{4,}", text.lower()))
    return colors | words


def similarity(html_a: str, html_b: str) -> float:
    """Jaccard similarity of words+colours. >=0.80 means 'not unique enough'."""
    a, b = _tokens(html_a), _tokens(html_b)
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


# --------------------------------------------------------------------------- #
# Reply classification (deterministic pre-filter; the agent refines nuance)
# --------------------------------------------------------------------------- #

@dataclass
class ReplyResult:
    category: str
    auto_reply_allowed: bool
    review_required: bool
    suppress: bool
    reason: str = ""


_AUTORESPONDER = re.compile(
    r"out of (the )?office|automatic reply|auto-?reply|auto-?response|on vacation|mailer-daemon|delivery status notification",
    re.I)
_UNSUB = re.compile(
    r"\bunsubscribe\b|remove me|stop (emailing|sending|contacting|messaging)|do not (contact|email)|"
    r"don'?t (contact|email) me|take me off|opt[- ]?out|never (contact|email) me", re.I)
_LEGAL = re.compile(
    r"\b(lawyer|attorney|legal action|lawsuit|sue|gdpr|ccpa|casl|can-spam|spam|report you|harass\w*|"
    r"data protection|regulator|police)\b", re.I)
_WRONG = re.compile(
    r"wrong (person|contact|email|address)|not the right person|no longer (work|with)|left the company|"
    r"doesn'?t work here", re.I)
_NOT_INT = re.compile(
    r"not interested|no,? thanks?|no thank you|not for us|we'?re (all )?(good|set)|don'?t need|"
    r"already have a (website|developer|agency)", re.I)
_NOT_NOW = re.compile(
    r"not now|maybe later|next (quarter|year|month)|busy right now|reach out (again )?later|"
    r"in a few months|not at this time|not a good time", re.I)
_PRICING = re.compile(r"\b(price|pricing|prices|cost|costs|how much|quote|budget|rates?|fees?)\b", re.I)
_PORTFOLIO = re.compile(r"portfolio|previous work|past (work|projects)|examples? of|case stud(y|ies)|your work", re.I)
_MEETING = re.compile(
    r"\b(call|meeting|zoom|meet|schedule|calendar|book a (time|slot)|available (on|at|tomorrow|this))\b", re.I)
_INTERESTED = re.compile(
    r"\binterested\b|sounds good|love it|like the (demo|design)|let'?s (talk|chat|connect)|tell me more|"
    r"looks great|go ahead", re.I)


def classify_reply(text: str) -> ReplyResult:
    t = (text or "").strip()
    if not t:
        return ReplyResult("Other", False, True, False, "empty_reply")
    # first 1500 chars only: ignore quoted history further down
    t = t[:1500]
    if _AUTORESPONDER.search(t):
        return ReplyResult("Other", False, False, False, "auto_responder")
    unsub = bool(_UNSUB.search(t))
    legal = bool(_LEGAL.search(t))
    if unsub:
        return ReplyResult("Unsubscribe / Do not contact", False, legal, True, "opt_out_phrase")
    if legal:
        return ReplyResult("Other", False, True, True, "legal_or_complaint_language")
    if _WRONG.search(t):
        return ReplyResult("Wrong contact", False, False, False, "wrong_contact")
    if _NOT_INT.search(t):
        return ReplyResult("Not interested", False, False, True, "negative_response")
    if _NOT_NOW.search(t):
        return ReplyResult("Not now", False, False, False, "defer")
    hits = []
    if _PRICING.search(t):
        hits.append("Wants pricing")
    if _PORTFOLIO.search(t):
        hits.append("Wants portfolio")
    if _MEETING.search(t):
        hits.append("Wants a meeting")
    if hits:
        # Several asks at once is fine for factual answers, but a meeting ask mixed with
        # others still gets handled; ambiguity beyond 2 intents goes to a human.
        if len(hits) > 2:
            return ReplyResult("Other", False, True, False, "too_many_intents")
        return ReplyResult(hits[0], True, False, False, "+".join(hits))
    if _INTERESTED.search(t):
        return ReplyResult("Interested", True, False, False, "interest_phrase")
    if "?" in t:
        return ReplyResult("Asking questions", True, False, False, "question_mark")
    return ReplyResult("Other", False, True, False, "unclassified")
