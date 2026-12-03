# SCOUTFLOW AI

**Autonomous Client Acquisition System for website development agencies**

*Research. Personalize. Launch. Convert.*

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

SCOUTFLOW AI is a reusable, installable **AI Skill** that helps a website development agency find businesses that need a website, research them, build a personalized website demo for each one, send compliant outreach, handle replies, and run follow-ups. All agency settings and all operational state live in **Notion**.

> **Scope:** website development agencies only. It is deliberately not a generic marketing, SEO, design or multi-agency sales tool.

---

## Table of contents
1. [The problem](#the-problem)
2. [Features](#features)
3. [How it works](#how-it-works)
4. [Architecture](#architecture)
5. [Supported environments](#supported-ai-agent-environments)
6. [Installation](#installation)
7. [Integration setup](#integration-setup)
8. [Agency onboarding example](#agency-onboarding-example)
9. [Sample workflow](#sample-daily-workflow)
10. [Configuration](#configuration-example)
11. [Security and privacy](#security-and-privacy)
12. [Safety limitations](#safety-limitations)
13. [Testing status](#testing-status)
14. [Troubleshooting](#troubleshooting)
15. [Roadmap](#roadmap) · [Contributing](#contributing) · [License](#license)

## The problem
Small web agencies spend hours finding prospects, checking their sites, writing one-off pitches and chasing replies. The most persuasive pitch, a working demo of the prospect's *own* new website, is also the most expensive to produce by hand. SCOUTFLOW AI automates that loop while keeping the agency in control of limits, wording, regions and pause/stop.

## Features
- **First-run onboarding** that captures the agency's identity, services, portfolio, pricing, regions, limits, schedule and legal acknowledgement, saved once in Notion. Nothing is hard-coded; each agency has its own configuration.
- **Notion-only persistence** (ten databases) with keys, relations, statuses and an activity log. No other database.
- **Integration preflight** that verifies Notion, TinyFish, Vercel and email (read *and* send) before any automation, and never pretends an integration is connected.
- **Lead discovery** using permitted sources: businesses with no website, a broken, outdated or non-mobile site, with source and date recorded, lead scoring and duplicate prevention.
- **Personalized demo generation**: a unique, responsive, clearly labelled demo per prospect, deployed through Vercel, URL stored in Notion.
- **Automatic outreach** (not draft-only) once the agency has authorized it, gated by schedule, timezone, daily limit, region and category rules, suppression list, opt-out line and postal address.
- **Reply management**: classification into ten categories, factual auto-replies from configured data only, human review for sensitive or ambiguous threads.
- **Follow-ups** with configurable intervals and maximum count, re-checked against replies, opt-outs and pause state before each send.
- **Daily workflow and report** built from Notion data.
- **Kill switch**: one `pause` command (and `automation.paused` flag) stops all sending.
- **Reference safety gates** in Python (`scripts/scoutflow_core`) with unit tests.

## How it works
1. **Install** the Skill in a supported agent platform and connect integrations.
2. **Onboard**: the Skill interviews the agency and creates the Notion workspace. Automation starts **paused**.
3. **Authorize**: the agency reviews the dry run, acknowledges its legal responsibilities, and switches to `auto_send` (or `review_first`).
4. **Run daily** through a scheduler: discover → research → score → demo → deploy → send → read replies → respond → follow up → report.

## Architecture

```mermaid
flowchart TD
    S[Scheduler / manual trigger] --> A[Agent running SKILL.md]
    A --> P{Preflight:<br/>integrations + config + not paused}
    P -- fail --> R[Report blocker, send nothing]
    P -- ok --> N[(Notion<br/>10 databases)]
    A <--> N
    A --> D[Discovery<br/>TinyFish + permitted sources]
    D --> L[Research, dedupe, score]
    L --> G[Demo generator]
    G --> V[Vercel deploy + verify]
    V --> M[Compose email]
    M --> X{Safety gates:<br/>suppression, limits,<br/>window, region, opt-out}
    X -- pass --> E[Email provider: send]
    X -- block --> N
    E --> N
    E --> IN[Inbound replies]
    IN --> C[Classify]
    C -->|safe| AR[Auto-reply from config]
    C -->|sensitive/unclear| H[needs_review]
    C -->|opt-out/negative| SU[Suppress + stop follow-ups]
    AR --> N
    SU --> N
    H --> N
```

More detail: [docs/architecture.md](docs/architecture.md).

## Supported AI agent environments

SCOUTFLOW AI is a **portable core Skill** (`SKILL.md` plus references) with platform-specific notes. It needs an agent that can: read/write Notion, browse or fetch the web, deploy to Vercel, read **and send** email, and run on a schedule. Capability varies by platform, so no universal compatibility is claimed.

| Environment | How to use | Status |
|---|---|---|
| Claude (Skills-capable surfaces) | Install `SKILL.md` as a Skill; connect Notion/Vercel/email connectors | Target platform; **not yet validated end to end** |
| ChatGPT / Codex | Use `SKILL.md` as project/agent instructions; connect equivalent tools | Needs adaptation; **untested** |
| Cursor | Use as a rules/instructions file with MCP servers for Notion/Vercel | Needs adaptation; **untested** |
| Gemini | Use as system/context instructions with equivalent tools | Needs adaptation; **untested** |
| Other | Any agent with the capabilities above | Untested |

See [docs/installation.md](docs/installation.md) for per-platform steps and the capability checklist.

## Installation

```bash
git clone https://github.com/kousikxai/scoutflow-ai-agent.git
cd scoutflow-ai-agent
python3 -m unittest discover -s tests -v     # optional: run the gate tests
python3 scripts/check_repo.py .              # optional: validate the repo
```

Then load `SKILL.md` (with the `references/`, `templates/` and `scripts/` folders alongside it) into your agent platform per [docs/installation.md](docs/installation.md), and start a chat with: `setup`.

## Integration setup

| Integration | Purpose | Connect with | Guide |
|---|---|---|---|
| **Notion** | Config and all data | Official Notion connector/integration (OAuth or internal integration), then share the target page with it | [docs/integrations.md](docs/integrations.md#notion) |
| **TinyFish** | Browser-based business research | TinyFish connector/API access configured in your platform's secret store | [docs/integrations.md](docs/integrations.md#tinyfish) |
| **Vercel** | Demo deployment | Vercel connector/OAuth | [docs/integrations.md](docs/integrations.md#vercel) |
| **Email** | Send and read replies | Gmail (OAuth) or another provider, **send capability verified** | [docs/integrations.md](docs/integrations.md#email) |
| **Scheduler** | Unattended daily runs | Platform scheduled tasks or an external orchestrator | [docs/scheduling.md](docs/scheduling.md) |

Never paste passwords, OTPs, API keys or tokens into chat. The Skill will not ask for them.

> **Important:** some email connectors only search/draft. If yours cannot send, SCOUTFLOW AI will say so and will not send. See [docs/email-automation.md](docs/email-automation.md#send-capability).

### Notion setup
The Skill creates the databases for you under a page you share with it. Schema: [docs/notion-database-schema.md](docs/notion-database-schema.md).

### Scheduling setup
A Skill cannot run itself in the background. Use a platform scheduler or an external orchestrator that starts an agent session with the prompt in [templates/scheduler-prompt.md](templates/scheduler-prompt.md). What must stay connected: [docs/scheduling.md](docs/scheduling.md).

## Agency onboarding example
A condensed example (full version in [examples/onboarding-example.md](examples/onboarding-example.md)):

```text
You:      setup
SCOUTFLOW: Preflight: Notion ✅  TinyFish ❌  Vercel ❌  Email (read ✅, send ❌)
           Missing: TinyFish, Vercel, email sending. I'll explain how to connect each. Meanwhile, tell me about your agency:
           What is your agency name and website?
You:      Example Web Studio, example.com
...
SCOUTFLOW: Saved. Automation is PAUSED. Review the dry run, then reply "I acknowledge" to
           the compliance notice and say "enable auto_send" when you're ready.
```

## Sample daily workflow

```text
06:00  Load settings from Notion; preflight; process overnight replies and opt-outs first
06:05  Discover up to the daily lead limit; dedupe; research; score
06:30  Build + deploy demos for qualified leads; verify URLs
10:00  Inside the send window: send within the daily limit, gate-checked per message
10:30  Process eligible follow-ups
17:00  Write the daily report to Notion
```
Example record shapes: [examples/lead-record-example.md](examples/lead-record-example.md), [examples/workflow-example.md](examples/workflow-example.md).

## Configuration example
```json
{
  "limits":   { "daily_lead_discovery": 25, "daily_email_send": 20 },
  "schedule": { "timezone": "America/New_York", "send_days": ["mon","tue","wed","thu","fri"],
                "send_window": { "start": "10:00", "end": "16:00" } },
  "followups": { "max_followups": 2, "intervals_days": [3, 7] },
  "automation": { "mode": "paused", "paused": true }
}
```
Full example: [templates/agency-config.example.json](templates/agency-config.example.json). The example ships **paused** with legal acknowledgement set to `false`.

## Security and privacy
- No secrets in Notion, the repo, generated demos or chat. Authorization via OAuth/connectors or platform secret stores.
- Only publicly listed **business** contact details are collected; email addresses are never guessed or generated.
- Demos are labelled as concept demos, `noindex`, and never impersonate the prospect.
- A suppression list is checked before every send; a global pause stops everything.

Details: [docs/security-and-safety.md](docs/security-and-safety.md), [SECURITY.md](SECURITY.md).

## Safety limitations
- Cold email is regulated (for example CAN-SPAM, CASL, GDPR/PECR and local laws). **The agency is solely responsible for compliance.** This project is not legal advice and cannot guarantee compliance in any jurisdiction.
- Automated classification can be wrong; ambiguous threads are routed to humans, but errors are possible.
- Lead data and website assessments come from public sources and can be out of date or wrong.
- Providers enforce their own sending limits and may suspend accounts for spam-like behaviour. Start with low volumes.
- Notion has no unique constraints or transactions; duplicate prevention is query-before-create and can race if two runs execute simultaneously. Run one instance per agency.

## Testing status
Be explicit about what has and has not been verified:

| Area | Status |
|---|---|
| Gate logic (dedupe, suppression, send/follow-up gates, message/demo validation, reply classification) | ✅ Unit-tested with mocks (`tests/test_gates.py`) |
| Repo structure, metadata, config example, links, secret scan | ✅ `scripts/check_repo.py` |
| Live Notion workspace creation | ⚠️ Not yet tested live |
| Live TinyFish research / lead discovery | ⚠️ Not yet tested live |
| Real Vercel deployment | ⚠️ Not yet tested live |
| Live email sending / reply reading | ⚠️ Not yet tested live |
| Scheduled unattended runs | ⚠️ Not yet tested live |

Test plans: [tests/skill-validation.md](tests/skill-validation.md), [tests/workflow-test-cases.md](tests/workflow-test-cases.md), [tests/safety-test-cases.md](tests/safety-test-cases.md).

## Troubleshooting
Common issues (Notion not shared with the integration, email cannot send, Vercel deploy fails, nothing sends): [docs/troubleshooting.md](docs/troubleshooting.md).

## Roadmap
- Live end-to-end validation on at least one agent platform, with recorded results
- Reference scheduler/orchestrator runner
- Notion template duplicate for one-click workspace setup
- Optional reply-style learning from approved agency replies
- Calendar integration for meeting booking
- Multi-language outreach with per-region legal notes

Items are intentions, not commitments.

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Keep the scope narrow, keep the gates fail-closed, add tests.

## License
MIT. See [LICENSE](LICENSE).
