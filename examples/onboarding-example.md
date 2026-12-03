# Onboarding example (fictional agency)

> Fictional. "Example Web Studio" does not exist. Preflight results are illustrative, not from a live run.

**You:** setup

**SCOUTFLOW AI:** Running preflight.
- Notion: connected ✅
- TinyFish: not connected ❌, needed for research. Connect it through your platform's connector settings; no passwords or tokens in chat.
- Vercel: connected ✅
- Email: read ✅, **send ❌**. Your connector can read mail and create drafts but cannot send. Automatic sending needs a send-capable integration; until then I will not send anything.
- Scheduler: not detected. I can run manually; see docs/scheduling.md for daily automation.

You can continue onboarding now. I'll resume integration steps once TinyFish and email sending are connected. First: what is your agency name and website?

**You:** Example Web Studio, https://example.com

**SCOUTFLOW AI:** Saved. In two sentences, what do you do, and which services do you offer?

**You:** We build fast, mobile-friendly sites for local businesses. Business sites, redesigns, landing pages.

**SCOUTFLOW AI:** Saved. Packages and pricing? Give a name, a from-price and what's included for each, plus your overall min and max project price and currency.

**You:** Starter $500 up to 3 pages. Business $1500 up to 8 pages with SEO basics. Range $500-$5000 USD.

*(…portfolio, contact and postal address, regions, categories, exclusions, limits, schedule, follow-ups, demo style, tone, banned phrases…)*

**SCOUTFLOW AI:** Suggested defaults for your answers: 20 emails/day, weekdays 10:00-16:00 America/New_York, 2 follow-ups at 3 and 7 days. Keep or change?

**You:** Keep.

**SCOUTFLOW AI:** Notion workspace created (10 databases). Automation is **paused**. Here is a dry run: 5 leads researched, 1 demo built (not sent), 1 email rendered. Nothing was sent.

Compliance notice: "Cold email and outreach are regulated differently in each country. You are responsible for…". Reply "I acknowledge" to continue.

**You:** I acknowledge

**SCOUTFLOW AI:** Recorded with timestamp. Remaining blockers before automatic sending: (1) email send capability not verified, (2) TinyFish not connected. Say `enable auto_send` once those are resolved, or `review_first` to approve messages yourself.
