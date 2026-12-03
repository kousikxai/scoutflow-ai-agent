# Scheduling

**A Skill does not run in the background by itself.** It runs only while an agent session is active. Daily automation therefore needs something external that starts a session on a schedule.

## Supported approaches

| Approach | How | What must stay connected |
|---|---|---|
| Platform scheduled tasks | Create a scheduled task in your agent platform that runs [../templates/scheduler-prompt.md](../templates/scheduler-prompt.md) daily | Platform account active (some plans do not include scheduled tasks); Notion, Vercel, TinyFish and email connectors authorized |
| External orchestrator (cron, GitHub Actions, n8n, Make, etc.) | Trigger an agent API/session with the same prompt | Orchestrator running; agent API credentials in its secret store; connectors reachable by that agent |
| Manual | Say `run daily` each day | You |

Availability depends on your platform and plan. Check its current documentation; do not assume.

## Recommended cadence
- One run per day per agency, early in the agency's morning (replies and report first).
- An optional second run inside the send window for follow-ups.
- Never two concurrent runs for the same agency (Notion has no transactions).

## Unattended behaviour
- No questions are asked. Decisions come from configuration.
- Anything uncertain becomes `needs_review`, never a guess.
- If preflight fails the run still processes replies and writes a report, and sends nothing.
- The run ends by writing the daily report and a log entry.

## Time handling
The send window and days use the agency timezone (IANA name). The scheduler may fire in any timezone; the gate converts.

## Failure visibility
If a scheduled run does not happen (expired authorization, disabled scheduler), nothing is sent and nothing alerts you unless the platform notifies you. Check the Workflow Activity Logs for the last run time. `status` shows it.

## Stopping
Set `automation.paused` (command `pause`) or disable the schedule.
