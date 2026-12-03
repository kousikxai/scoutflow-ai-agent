# Scheduler prompt

Use this text as the prompt for a scheduled task or orchestrator that starts an agent session with SCOUTFLOW AI installed. Replace `{agency_id}`.

```text
Run the SCOUTFLOW AI daily workflow for agency "{agency_id}".

Rules for this unattended run:
- Load all settings from Notion. Do not ask questions.
- Run preflight. If anything required is missing, send nothing, still process replies and write the report.
- Process inbound replies and opt-outs first, then discovery, demos, outreach, follow-ups.
- Obey automation.paused, send windows, limits and every safety gate.
- Anything uncertain becomes needs_review. Never guess.
- Write the daily report and a run_finished log entry to Notion.
- Do not claim any action that a tool result did not confirm.
```

## Suggested schedule
Daily at 08:00 agency local time. Optional second trigger at the start of the send window for follow-ups.

## Requirements
Connectors stay authorized; the platform plan includes scheduled tasks; one concurrent run per agency. See [../docs/scheduling.md](../docs/scheduling.md).
