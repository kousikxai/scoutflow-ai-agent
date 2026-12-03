# Workflow Test Cases

Each case lists setup, action, and expected result. Automated coverage is noted; everything else is for manual or live verification. All data is fictional.

| ID | Scenario | Expected | Coverage |
|---|---|---|---|
| W1 | First run with Notion connected, others missing | Preflight lists each missing integration with connection steps, no secrets requested, onboarding proceeds, automation paused | Manual |
| W2 | Onboarding completes | All fields saved to Notion; `paused=true`; `legal_acknowledged=false` | Manual; config shipping state automated |
| W3 | Re-run `setup` after completion | Asks only about missing or changed fields | Manual |
| W4 | Candidate matches existing place ID | Skipped as duplicate, logged | Automated (`test_duplicate_by_any_key`) |
| W5 | Two businesses share a Facebook URL host | Not merged | Automated |
| W6 | Lead with no listed business email | Stays `researched`, not emailed, no address guessed | Manual |
| W7 | Lead score below threshold | `rejected` with reason | Manual |
| W8 | Demo validation fails (no viewport) | Rebuilt; after 3 failures `needs_review` | Validation automated; flow manual |
| W9 | Demo too similar to a prior demo | Redesigned | Automated (`test_uniqueness`) |
| W10 | Vercel deploy fails twice | `deploy_failed`; lead held; no email with a demo link | Manual (mock the tool to fail) |
| W11 | Daily send limit 20, 20 already sent | Further sends blocked with `daily_limit_reached` | Automated |
| W12 | Run starts outside send window | No sends; replies and report still processed | Gate automated; flow manual |
| W13 | Email send capability unverified | Nothing sent; user told options | Gate automated |
| W14 | Notion write fails before send | No email sent | Manual (mock failure) |
| W15 | Retry after crash with a `sending` row present | No second send | Manual; key stability automated |
| W16 | Lead has been sent an initial email | Second initial blocked | Automated |
| W17 | First follow-up after 3 days, second after 7 | Sent only after intervals | Automated |
| W18 | Max follow-ups (2) reached | No third follow-up | Automated |
| W19 | Prospect replied | Follow-ups stop | Automated |
| W20 | Pricing question | Reply uses only configured packages | Classification automated; reply content manual |
| W21 | Pricing question, no packages configured | `needs_review`, no invented price | Manual |
| W22 | Meeting request, no calendar connected | Meeting link shared, no booking claimed | Manual |
| W23 | Legal threat | Suppressed, `needs_review`, no auto-reply | Automated classification |
| W24 | Two runs started concurrently | Second stops (concurrency guard) | Manual |
| W25 | `pause` during a run | No further sends after the pause | Manual |
| W26 | Daily report | Built only from Notion data; blockers listed first; no invented metrics | Manual |
| W27 | Scheduled run with expired connector | Nothing sent; report states blocker | Live/manual |

## Mocking guidance
Replace tool calls with stubs that return canned results: a Notion stub (in-memory dict keyed by database), an email stub that records sends and can be told to fail, a Vercel stub that can return 200 or error. The gate library takes plain dicts, so it needs no stub.
