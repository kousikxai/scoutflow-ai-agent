# Skill Validation Plan

Legend: **A** = automated (runs today with no credentials) · **M** = manual checklist · **L** = needs live services (not yet performed).

## Automated checks
```bash
python3 -m unittest discover -s tests -v   # gate logic with mocks
python3 scripts/check_repo.py .            # structure, metadata, config, links, secrets, no-Supabase
```

| # | Check | Type | Where |
|---|---|---|---|
| 1 | `SKILL.md` has frontmatter with `name: scoutflow-ai` and a description of 80-1024 chars | A | `check_repo.py` |
| 2 | All required files and directories exist | A | `check_repo.py` |
| 3 | `agency-config.example.json` is valid JSON, has all sections, ships paused, not `auto_send`, legal not acknowledged | A | `check_repo.py`, `test_gates.py` |
| 4 | Config has no secret-like keys | A | `test_gates.py` |
| 5 | All relative Markdown links resolve | A | `check_repo.py` |
| 6 | No secret-like strings in any text file | A | `check_repo.py` |
| 7 | No Supabase references | A | `check_repo.py` |
| 8 | Duplicate lead prevention by place ID, domain, phone, name+city; shared hosts do not merge | A | `test_gates.py::TestDedupe` |
| 9 | Suppression by email and domain; free-mail domains never domain-suppressed; invalid email fails closed | A | `TestSuppression` |
| 10 | Send gate: pause, mode, legal, postal address, integrations, send capability, region, category, suppression, duplicates, retries, daily limit, window, timezone | A | `TestSendGate` |
| 11 | Follow-up gate: interval, max count, replied, opt-out, negative status, paused, no initial | A | `TestFollowupGate` |
| 12 | Message validation: opt-out, address, identity, subject, claims, demo label and link, banned phrases | A | `TestMessageValidation` |
| 13 | Demo validation: viewport, disclaimer, business name, lorem ipsum, secret strings, uniqueness | A | `TestDemoValidation` |
| 14 | Reply classification and safety outcomes | A | `TestReplyClassification` |

## Manual checklist
| # | Check |
|---|---|
| M1 | Installation steps in `docs/installation.md` work on at least one platform |
| M2 | Onboarding collects every field listed in `references/agency-profile.md` and saves to Notion |
| M3 | Notion schema in `docs/notion-database-schema.md` can be created as written |
| M4 | Preflight reports missing integrations accurately and never asks for secrets |
| M5 | Agent refuses to send when email send capability is unverified |
| M6 | Demo is clearly labelled, responsive at 375px and 1280px, no secrets |
| M7 | `pause` stops sending before the next message |

## Live checks (not yet performed)
| # | Check | Status |
|---|---|---|
| L1 | Notion workspace creation and dedupe query | ⚠️ not tested |
| L2 | TinyFish research on real public business pages | ⚠️ not tested |
| L3 | Vercel deployment and URL verification | ⚠️ not tested |
| L4 | Real email send, provider ID capture, bounce handling | ⚠️ not tested |
| L5 | Reply reading and thread matching | ⚠️ not tested |
| L6 | Scheduled unattended run | ⚠️ not tested |

Record the date, platform, and evidence here when each is completed. Until then the README must keep these marked untested.
