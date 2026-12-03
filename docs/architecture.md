# Architecture

SCOUTFLOW AI is a **Skill-first** system: the product is the instructions in [`SKILL.md`](../SKILL.md) executed by a tool-using AI agent, with Notion as the only datastore and a small deterministic Python library for safety gates. There is no dashboard and no custom backend.

## Components

| Layer | Component | Responsibility |
|---|---|---|
| Instructions | `SKILL.md`, `references/` | Operating procedure, rules, policies |
| Agent runtime | Claude, Codex, Cursor, Gemini or similar | Executes the procedure, calls tools |
| Persistence | Notion (10 databases) | Config, leads, research, demos, emails, follow-ups, logs, suppression |
| Research | TinyFish (+ permitted APIs such as Google Places) | Browser-based business research |
| Demo hosting | Vercel | Deploys one unique demo per lead |
| Email | Gmail or another authorized provider | Send and read mail |
| Scheduling | Platform scheduled tasks or external orchestrator | Starts a daily agent session |
| Safety library | `scripts/scoutflow_core/gates.py` | Deterministic, testable gates |

## Data flow

```mermaid
flowchart LR
    CFG[(System Settings<br/>Agency Profiles)] --> RUN[Daily run]
    RUN --> DISC[Discover] --> LEADS[(Leads)]
    DISC --> RES[(Lead Research)]
    LEADS --> DEMO[Build demo] --> DEMOS[(Website Demos)]
    DEMOS --> SEND[Send gate + send] --> CAMP[(Email Campaigns)]
    CAMP --> CONV[(Email Conversations)]
    CONV --> CLS[Classify reply]
    CLS --> SUP[(Suppression List)]
    CLS --> FU[(Follow-ups)]
    RUN --> LOG[(Workflow Activity Logs)]
```

## Key design decisions

1. **Fail closed.** Every gate returns a list of reasons; any reason blocks the action. Missing data blocks.
2. **Replies before sends.** Each run processes inbound replies and opt-outs first so overnight opt-outs are honoured.
3. **Write-ahead send log.** A `sending` row with a deterministic `Message Key` is written before the email is sent. A crashed or retried run finds it and does not double-send.
4. **Query-before-create.** Notion has no unique constraints, so every create is preceded by a query on a key.
5. **Single runner per agency.** Notion offers no transactions, so concurrent runs can race. Schedule one run at a time per agency.
6. **State in Notion, not in the model.** The agent is stateless between sessions; everything it needs is re-loaded from Notion at the start of a run.
7. **Portable core.** The Skill names capabilities (read Notion, send email, deploy) rather than platform-specific tools, and the preflight verifies each before use.

## Operating modes

| Mode | Behaviour |
|---|---|
| `paused` | Default after onboarding. Read-only work and reporting only. |
| `review_first` | Everything is prepared; the agency approves each message before it goes out. |
| `auto_send` | Messages are sent automatically when every gate passes. Requires legal acknowledgement and verified send capability. |

## What a Skill cannot do
A Skill is text. It does not keep running by itself. See [scheduling.md](scheduling.md).
