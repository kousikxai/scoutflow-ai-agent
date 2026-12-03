# Reference: Workflow Rules

## Run order
1. Load config and counters from Notion (stop if unavailable).
2. Preflight integrations.
3. **Process inbound replies and opt-outs.**
4. Discover, research, dedupe, score.
5. Build and deploy demos.
6. Send initial emails (gate-checked each).
7. Process follow-ups (gate-checked each).
8. Write all state to Notion.
9. Daily report.

Steps 4-7 are skipped or limited when paused or when prerequisites fail. Steps 3, 8, 9 always run when Notion and email read access work.

## Lead status machine
```
discovered → researched → qualified → demo_ready → contacted → replied → interested → meeting → won/lost
                      ↘ rejected
contacted/replied → not_interested | unsubscribed | wrong_contact | bounced | needs_review
```
Terminal for outreach: `not_interested`, `unsubscribed`, `do_not_contact`, `wrong_contact`, `bounced`, `needs_review`, `won`, `lost`, `closed`.

## Follow-up rules
Before every follow-up (`followup_gate`): no reply; not suppressed; status not terminal; not paused; below max; interval elapsed since the last send; inside window; below daily limit. Content adds a new angle and is shorter than the first email.

## Concurrency
One run per agency at a time. At start, write a `run_started` log row; if another run started within the last 2 hours without a `run_finished`, stop and report.

## Idempotency
Message Key row with status `sending` before every send. Existing `sending`/`sent` row → do not send.

## Counters
Daily counts (discovered, sent) are stored in System Settings with a date; reset when the agency-local date changes. Recount from Email Conversations if in doubt and use the higher number.

## Errors
Notion write fails → stop sending. Provider error → retry ≤ 3 with backoff then `failed`. Deploy error → ≤ 2 retries then `deploy_failed`. Source blocks → skip. Unknown → `needs_review`.

## Pause semantics
`pause` takes effect before the next message. `resume` requires: legal acknowledged, send verified, integrations ok, postal address and opt-out line set. Log both.

## Reporting
Built from Notion only. List blockers and `needs_review` items first.
