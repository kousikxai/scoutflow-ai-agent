# Integrations

The Skill verifies every integration with a real call before use and never assumes. It never asks for passwords or OTPs and never stores credentials in Notion or the repo.

## Notion
**Used for:** all configuration and data.
**Connect:** use your platform's Notion connector (OAuth), or create an internal integration at notion.so/profile/integrations, store its token in the platform's secret store (not in chat, Notion or the repo), and **share the target parent page with the integration**.
**Probe:** read the System Settings database or search the workspace.
**Limits:** roughly 3 requests/second on average; page size limits for text properties; no unique constraints or transactions (see [notion-database-schema.md](notion-database-schema.md)).
**If missing:** stop; nothing can be stored or sent.

## TinyFish
**Used for:** browser-based business research and permitted web automation.
**Connect:** enable TinyFish through your platform's connector or configure API access via its secret store, following TinyFish's current documentation.
**Probe:** a trivial permitted fetch.
**If missing:** discovery falls back to web search/fetch if available; otherwise discovery stops. Never bypass CAPTCHA, logins or rate limits.

## Vercel
**Used for:** deploying one demo per lead.
**Connect:** Vercel connector (OAuth) or a scoped Vercel token held in the platform secret store.
**Probe:** list teams/projects.
**If missing:** demos are generated but not deployed, and no email may reference a demo link.
**Security:** deploy with `noindex`; never put credentials in demo source.

## Email (Gmail or another provider) {#email}
**Used for:** sending outreach and reading replies.
**Connect:** OAuth through the platform connector.
**Probe read and send separately.** Many connectors (including some Gmail connectors) support search and drafts but **not sending**. A draft is not a send.
**If sending is unavailable:** the Skill reports it, sets `email_send_verified = false`, and does not send. Options: connect a send-capable integration, use an approved transactional email service wired through your platform's secret store, or switch to `review_first`.
**Provider limits:** Gmail and Google Workspace enforce daily sending limits and spam policies. Start low (for example 20/day) and warm up gradually.

## Scheduler
See [scheduling.md](scheduling.md).

## GitHub
Optional. Not needed at runtime. Used to host this source repository.

## Missing-integration message format
The Skill states: which integration, why it is needed, how to connect it via OAuth/connector, and that onboarding resumes after connection.
