# Daily workflow example (fictional, illustrative log)

> This is an illustration of the expected behaviour, **not** output from a live run.

```text
08:00  run_started  agency=example-web-studio  run=2026-12-03-a
08:00  load config ✅ mode=auto_send paused=false limits: discover 25, send 20
08:01  preflight Notion ✅ TinyFish ✅ Vercel ✅ Email read ✅ send ✅
08:02  replies: 3 new
         #1 "Please stop emailing me"            → Unsubscribe / DNC → suppressed, follow-ups cancelled, no reply
         #2 "How much for a 5 page site?"        → Wants pricing → auto-reply from packages
         #3 "Our lawyer will contact you"        → Other (legal) → suppressed, needs_review, no reply
08:10  discovery: 25 candidates, 6 duplicates skipped, 19 researched
08:35  scoring: 7 qualified (≥60), 12 rejected (reasons stored)
08:40  demos: 7 built, 7 validated, similarity max 0.47, 6 deployed, 1 deploy_failed (held)
10:00  send window opens (America/New_York)
10:00  sends: 6 attempted; gates passed 6; sent 6; failed 0   (daily total 6/20)
10:30  follow-ups: 9 due; blocked 4 (2 replied, 1 suppressed, 1 interval not elapsed); sent 5
17:00  report written to Notion; needs_review: 1
17:00  run_finished
```

## Blocked-send log line example
```text
BLOCKED lead=Sample Corner Café reasons=[outside_send_window, daily_limit_reached]
```
