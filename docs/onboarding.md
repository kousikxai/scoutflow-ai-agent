# Onboarding

Onboarding runs once per agency, at first start. Answers are written to Notion (Agency Profiles + System Settings) so nobody repeats it. Re-running only asks about missing or changed fields.

## Sequence
1. **Preflight**: probe Notion, TinyFish, Vercel, email (read and send), scheduler. Report real results.
2. **Connect missing integrations** (OAuth/connector only). Never share passwords, OTPs or tokens in chat. Resume afterwards.
3. **Interview** (a few questions at a time, saved after each block).
4. **Create the Notion workspace** ([notion-database-schema.md](notion-database-schema.md)).
5. **Dry run**: discover and research a handful of leads, build one demo, render one email. **Nothing is sent.**
6. **Authorize**: the agency reviews, acknowledges its compliance responsibilities, then chooses `review_first` or `auto_send`.

## Fields collected

| Block | Fields |
|---|---|
| Identity | Agency name, website, description, tone of voice |
| Offer | Services, packages, min/max price, currency |
| Proof | Portfolio items (title, URL, summary, approved for outreach) |
| Contact | Reply-to email, phone, meeting link, **sender postal address** |
| Targeting | Countries/regions, business categories, excluded categories, ideal client profile, minimum lead score |
| Volume | Daily lead discovery limit, daily email limit |
| Schedule | Timezone (IANA), send days, send window |
| Follow-ups | Intervals, maximum count |
| Demo | Preferred style, deploy target |
| Policy | Banned phrases, auto-reply categories, always-review topics, opt-out wording |
| Authorization | Legal acknowledgement, automation mode |

## Validation rules
- Limits are positive integers; min price ≤ max price; timezone is valid IANA; window start < end.
- At least one region is required before any sending is possible.
- Postal address and opt-out line are required before any sending is possible.
- Defaults are suggestions; the agency decides.

## Safety defaults
After onboarding: `automation.paused = true`, `legal_acknowledged = false`. Switching to live sending needs an explicit statement from the agency, recorded with a timestamp in the Activity Log.

Worked example: [../examples/onboarding-example.md](../examples/onboarding-example.md).
