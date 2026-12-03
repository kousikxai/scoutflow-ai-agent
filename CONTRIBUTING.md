# Contributing to SCOUTFLOW AI

Thanks for helping. SCOUTFLOW AI is intentionally narrow: **client acquisition for website development agencies**. Proposals that widen scope (generic marketing, SEO tools, multi-industry sales) will be declined.

## Ground rules
- Notion is the only datastore. Do not add Supabase or another database.
- Safety gates fail closed. A change that makes sending easier must come with tests proving the gates still block.
- No secrets, real prospect data, or real personal email addresses in commits. Use `example.com` and fictional names.
- Do not claim a capability or platform as supported unless you tested it; update the README testing table with evidence.

## Workflow
1. Fork and branch (`feat/...`, `fix/...`, `docs/...`).
2. Make changes. If you touch behaviour, update `SKILL.md`, the relevant `docs/` and `references/` file, and add tests.
3. Run:
   ```bash
   python3 -m unittest discover -s tests -v
   python3 scripts/check_repo.py .
   ```
4. Open a pull request describing what changed, why, and what you tested (live vs mocked).

## Commit style
Conventional-style messages are welcome (`feat:`, `fix:`, `docs:`, `test:`).

## Reporting security issues
Do not open a public issue. See [SECURITY.md](SECURITY.md).
