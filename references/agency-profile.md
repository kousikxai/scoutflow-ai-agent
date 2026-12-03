# Reference: Agency Profile & Onboarding

Load this during `setup` and whenever a profile field is missing.

## Interview style
Ask 3-5 related questions at a time, confirm, **save to Notion after each block**, then continue. Offer a conservative default for every operational field but let the agency decide. If the agency is unsure, record "unset" and block the dependent feature rather than guess.

## Blocks and required fields
1. **Identity**: name, website, description, tone of voice.
2. **Offer**: services, packages (name, from-price, inclusions), min/max price, currency.
3. **Proof**: portfolio items with title, URL, one-line summary, and `approved_for_outreach`. Only approved items may be shared automatically.
4. **Contact**: reply-to email, phone, meeting link (optional), sender postal address (**required to send**).
5. **Targeting**: regions, categories, excluded categories, ideal client profile, min lead score.
6. **Volume and schedule**: daily discovery limit, daily send limit, send days, send window, IANA timezone.
7. **Follow-ups**: intervals (days) and max count.
8. **Demo**: preferred style, deploy target, whether to email without a demo when deployment fails.
9. **Policy**: banned phrases, opt-out wording, auto-reply categories, always-review topics, whether to confirm unsubscribes.
10. **Authorization**: compliance acknowledgement and mode.

## Suggested defaults (explain they are suggestions)
Discovery 25/day · sending 20/day · weekdays · 10:00-16:00 agency local time · 2 follow-ups at 3 and 7 days · min score 60 · demo `noindex`.

## Validation
Positive integer limits; min ≤ max price; valid IANA timezone; start < end; regions non-empty; postal address and opt-out line non-empty.

## Compliance acknowledgement text (present verbatim, record reply and timestamp)
"Cold email and outreach are regulated differently in each country. You, the agency, are responsible for making sure your targeting, messages and sending practices comply with the laws that apply to you and your recipients. SCOUTFLOW AI includes safeguards but cannot guarantee legal compliance and does not provide legal advice. Reply 'I acknowledge' to continue."

## Never
Store secrets, hard-code any agency's identity, or reuse another agency's data. Always filter by Agency ID.
