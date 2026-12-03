# Lead Discovery

Goal: find businesses in the agency's target regions and categories that plausibly need a website, with evidence.

## Qualifying signals
| Signal | How it is observed |
|---|---|
| No official website | Business listing has no website; web search finds only social/directory pages |
| Broken or unusable site | Request fails, certificate error, parked domain, blank page |
| Outdated design | Observed: non-responsive layout, obsolete tech, stale copyright, unreadable typography |
| Weak mobile experience | Rendered at phone width: horizontal scroll, tiny text, no viewport meta |
| Weak conversion path | No visible contact method, hours, services or call to action |

Only record a defect you actually observed. Store what was seen, the URL and the date.

## Sources
Use sources whose terms allow the use: the Google Places API (with the agency's own key held in a secret store), permitted directories and APIs, the business's own public pages, and general web search.
Do **not**: bulk-scrape Google Maps, bypass CAPTCHA, logins, paywalls or rate limits, ignore robots/terms, or collect personal data. If a source blocks access, skip it.

## Procedure
1. Load targeting and the daily discovery limit.
2. Gather candidates up to the limit.
3. Compute candidate keys and drop duplicates (`candidate_keys`, `find_duplicate`).
4. Research each business (TinyFish/browsing): services, location, hours, reviews summary, current web presence.
5. Find a publicly listed **business** contact. Record source URL and date. Never guess or construct addresses.
6. Score, explain, save to Leads + Lead Research.

## Scoring (0-100)
| Factor | Points |
|---|---|
| No site, or site unusable | up to 35 |
| Observed outdated/non-mobile issues | up to 20 |
| Fit with ICP (category, size, region) | up to 20 |
| Listed business contact found with source | up to 15 |
| Signs of an active business (recent reviews, hours) | up to 10 |

Qualify at or above `min_lead_score` (default 60). Rejected leads keep a reason so they are not re-researched.

## Contact verification
Levels: `listed` (found on the business's public page), `verified` (extra corroboration, such as the same address on two independent sources), `unverified`. Only `listed` or better may be emailed. Never send a verification probe email to a prospect.

## Region and category filters
Leads outside allowed regions or in excluded categories are rejected at discovery, not just at send time.
