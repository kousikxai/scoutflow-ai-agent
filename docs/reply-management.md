# Reply Management

## Monitoring
Each run reads new inbound mail on threads the Skill started, **before** any outbound sending. Where the provider supports it, match by thread ID; otherwise by sender address plus subject.

## Categories
Interested · Wants pricing · Wants portfolio · Wants a meeting · Asking questions · Not interested · Not now · Wrong contact · Unsubscribe / Do not contact · Other.

`classify_reply()` is a deterministic first pass with a fixed priority order; the agent refines with judgement but may not loosen a safety outcome.

| Priority | Condition | Outcome |
|---|---|---|
| 1 | Auto-responder / out of office | Log; no reply; no status change |
| 2 | Opt-out wording | Suppress; cancel follow-ups; status `unsubscribed`; no sales reply |
| 3 | Legal/complaint wording | Suppress; `needs_review`; no auto-reply |
| 4 | Wrong contact | Status `wrong_contact`; no auto-reply; do not email that address again |
| 5 | Not interested | Suppress; status `not_interested`; no reply |
| 6 | Not now | Pause follow-ups for the lead; schedule only if the agency allows |
| 7 | Pricing / portfolio / meeting | Auto-reply from config when allowed |
| 8 | Interested / question | Auto-reply from config when allowed |
| 9 | Anything else | `needs_review` |

## Auto-reply rules
- Answer only from configured facts: packages and prices, approved portfolio items, the lead's demo URL, the meeting link.
- If any needed fact is missing, do not improvise. Mark `needs_review`.
- Never invent pricing, projects, guarantees, deadlines or capabilities.
- Match the agency's tone and boundaries.
- Keep replies short, include the sender identity and the opt-out line.

## Meetings
If a calendar integration is connected, propose or book slots; otherwise share the meeting link. Never claim a booking that a tool did not confirm.

## Human review triggers
Legal threats, privacy/data requests (GDPR/CCPA), contract or refund questions, guarantees, angry or abusive tone, requests outside the agency's services, high-value deals, or anything ambiguous. The thread's automation pauses and the item appears in the daily report.

## Follow-up conditions
Before every follow-up the gate checks: no reply, not suppressed, status not terminal or negative, campaign not paused, below the maximum count, interval elapsed, inside the send window, below the daily limit. A reply of any kind stops the automatic sequence; the agency or the reply handler takes over.

## Storage
Every inbound and outbound message is stored in Email Conversations with category, timestamps and review flag; the bodies live in page content.
