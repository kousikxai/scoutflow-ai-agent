# Notion Database Schema

Notion is the only datastore. Create ten databases under one parent page shared with the integration. Every database has an **Agency ID** (text) so several agencies can share a workspace, and every row has Notion's built-in Created time / Last edited time.

> **Limits to design around.** Notion has no unique constraints and no transactions. Use deterministic key properties and **query before create**. Rate limit is about 3 requests/second on average; back off on HTTP 429. Rich-text properties have a size cap, so long bodies go in page content blocks. Relations and rollups work through the API. Never store secrets.

## 1. Agency Profiles
| Property | Type | Notes |
|---|---|---|
| Name | Title | Agency name |
| Agency ID | Text | Slug, unique by convention |
| Website | URL | |
| Description | Text | |
| Services | Multi-select | |
| Tone of Voice | Text | |
| Reply-to Email | Email | |
| Phone | Phone | |
| Meeting Link | URL | |
| Sender Postal Address | Text | Required for sending |
| Portfolio | Text/blocks | Items approved for outreach |
| Packages | Text/blocks | Names, from-prices, inclusions |
| Currency | Select | |
| Min / Max Price | Number | |
| Onboarding Status | Select | `incomplete`, `complete` |

## 2. Leads
| Property | Type | Notes |
|---|---|---|
| Business Name | Title | |
| Lead Key | Text | **Primary dedupe key**: `place:<id>` else `domain:<host>` else `phone:<digits>` else `name:<slug>\|<city>\|<country>` |
| All Keys | Text | Every derived key, newline-separated, for matching |
| Agency | Relation → Agency Profiles | |
| Category | Select | |
| Country / City | Text | |
| Website | URL | Official site if any |
| Website Status | Select | `none`, `broken`, `outdated`, `not_mobile_friendly`, `ok`, `unknown` |
| Contact Email | Email | Publicly listed business address |
| Contact Source URL | URL | Where it was found |
| Phone | Phone | |
| Score | Number | 0-100 |
| Status | Select | `discovered`, `researched`, `qualified`, `rejected`, `demo_ready`, `contacted`, `replied`, `interested`, `meeting`, `won`, `lost`, `not_interested`, `unsubscribed`, `wrong_contact`, `bounced`, `needs_review` |
| Rejection Reason | Text | |
| Initial Sent At | Date | |
| Follow-ups Sent | Number | |
| Send Failures | Number | |
| Replied | Checkbox | |
| Discovered At | Date | |

## 3. Lead Research
Lead (relation) · Summary · Services Observed · Website Findings (evidence) · Opportunity Reason · Source URLs · Researched At (date) · Contact Verification (`listed`, `verified`, `unverified`) · Tool Used.

## 4. Website Demos
| Property | Type | Notes |
|---|---|---|
| Title | Title | `<Business> demo v1` |
| Lead | Relation | |
| Brief | Text/blocks | |
| Design Notes | Text | Palette, layout, style chosen |
| Vercel URL | URL | |
| Deployment ID | Text | |
| Status | Select | `built`, `validated`, `deployed`, `deploy_failed`, `retired` |
| Similarity Max | Number | Highest similarity to a recent demo |
| Deployed At | Date | |
| Error | Text | |

## 5. Email Campaigns
Name · Agency · Start date · Status (`active`, `paused`, `completed`) · Daily limit snapshot · Sent / Failed / Replied counts (rollups).

## 6. Email Conversations
| Property | Type | Notes |
|---|---|---|
| Subject | Title | |
| **Message Key** | Text | `sha256(lead_key\|kind\|sequence)[:32]`, the idempotency key |
| Lead | Relation | |
| Campaign | Relation | |
| Direction | Select | `outbound`, `inbound` |
| Kind | Select | `initial`, `followup`, `auto_reply`, `manual` |
| Sequence | Number | 0 for initial |
| Status | Select | `sending`, `sent`, `failed`, `bounced`, `received` |
| Provider Message/Thread ID | Text | Returned by the provider |
| Sent/Received At | Date | |
| Reply Category | Select | The ten categories |
| Needs Review | Checkbox | |
| Body | Page content | |
| Error | Text | |

## 7. Follow-ups
Lead · Sequence · Due At · Status (`scheduled`, `sent`, `skipped`, `cancelled`) · Skip Reason · Message (relation).

## 8. Workflow Activity Logs
Run ID · Step · Level (`info`, `warn`, `error`) · Message · Lead (relation, optional) · Timestamp. Log pause/resume, authorization changes and every blocked send with its reasons.

## 9. Suppression List
| Property | Type | Notes |
|---|---|---|
| Suppression Key | Title | `email:<addr>` or `domain:<host>` |
| Agency | Relation | |
| Reason | Select | `unsubscribe`, `not_interested`, `complaint`, `bounce`, `manual` |
| Source Message | Relation | |
| Added At | Date | |

Entries are never deleted automatically. Free-mail domains (gmail.com etc.) are never suppressed at domain level.

## 10. System Settings
One row per agency: Agency ID · Config (JSON in page content, no secrets) · Mode · **Paused** (checkbox) · Legal Acknowledged (checkbox + date) · Daily limits · Schedule · Integration Status snapshot (names and last-verified times only) · Today's counters (date, discovered, sent).

## Relations
Agency Profiles 1—n Leads · Leads 1—n Lead Research · Leads 1—n Website Demos · Leads 1—n Email Conversations · Campaigns 1—n Conversations · Leads 1—n Follow-ups · Conversations → Suppression List.

## Duplicate prevention procedure
1. Compute all candidate keys. 2. Query Leads where `All Keys` contains any key. 3. If found, skip and log. 4. Else create. Two simultaneous runs can still race, so run one instance per agency.
