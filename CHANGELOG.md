# Changelog

All notable changes to this project are documented here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versioning: [SemVer](https://semver.org/).

## [0.1.0] - 2026-12-02

### Added
- `SKILL.md`: portable core Skill (onboarding, preflight, Notion workspace, lead discovery, demo generation, outreach, reply handling, follow-ups, daily workflow, reporting).
- Notion-only data architecture: ten databases with keys, statuses and relations (`docs/notion-database-schema.md`).
- Deterministic safety-gate reference implementation (`scripts/scoutflow_core/gates.py`): de-duplication keys, suppression, send gate, follow-up gate, message and demo validation, reply classification.
- Repository validator (`scripts/check_repo.py`) and mock-based unit tests (`tests/test_gates.py`).
- Documentation, policy references, templates, examples and test plans.

### Known limitations
- No live end-to-end run against real Notion, TinyFish, Vercel or an email provider has been performed. See README "Testing status".
- No bundled scheduler runner; scheduling relies on the agent platform or an external orchestrator (`docs/scheduling.md`).
- Many email connectors cannot send mail; automatic sending requires a verified send-capable integration.
