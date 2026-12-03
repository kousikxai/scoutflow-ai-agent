# Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Nothing is sent | Automation paused, legal not acknowledged, outside send window, or daily limit reached | Run `status`; the blocked-send reasons are in the Activity Log |
| "email_send_capability_unverified" | Connected email integration can read/draft but not send | Connect a send-capable integration or use `review_first` |
| Notion errors "object not found" | Parent page not shared with the integration | Share the page with the integration and retry |
| Notion 429 errors | Rate limit | The Skill backs off; reduce batch size or retry later |
| Duplicate leads appear | Two runs executed concurrently | Run one instance per agency; merge duplicates manually; check `All Keys` |
| Demo not emailed | Deploy failed and `send_email_without_demo_if_deploy_fails` is false | Fix Vercel connection; retry deploy |
| Vercel deploy fails | Not connected, project limit, invalid build | Re-authorize; check project quota; validate the demo locally |
| Discovery finds nothing | Regions/categories too narrow, sources blocked, TinyFish missing | Widen targeting, check preflight |
| Leads rejected for no contact | No publicly listed business email | Expected; the Skill does not guess addresses |
| Scheduled run did not happen | Scheduler disabled, plan does not include it, authorization expired | See [scheduling.md](scheduling.md); run manually |
| Replies not classified | Mailbox read access missing or thread matching failed | Verify read capability; check provider thread IDs |
| Replies sent wrong info | Missing config (pricing, portfolio) | Complete the agency profile; the Skill should have escalated, so file an issue |
| Tests fail | Python < 3.9 or missing tz data | Use Python 3.9+; install `tzdata` if timezones fail |

## Running the checks
```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_repo.py .
```

## Getting help
Open an issue with: platform, which integrations are connected, the relevant Activity Log lines (with personal data removed). Never paste secrets.
