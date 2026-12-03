# Website Demo Generation

The demo is the most important feature: a concept website for the prospect's actual business.

## Steps
1. **Brief** from [../templates/demo-brief.md](../templates/demo-brief.md): business, audience, services, tone, goals, verified facts, placeholders.
2. **Design direction** chosen for this business type and the agency's demo style: palette, typography, layout, section order, imagery style. Record it in the Website Demos row.
3. **Build** a self-contained responsive static site. Mobile-first, semantic HTML, accessible contrast, no external trackers.
4. **Label**: visible banner and footer, "Concept demo prepared by {agency}. Not {business}'s official website."
5. **Validate** with `validate_demo()`: title, viewport meta, business name, disclaimer, no lorem ipsum, no secret-like strings.
6. **Uniqueness**: compare to the agency's recent demos with `similarity()`; redesign if ≥ 0.80.
7. **Responsive check** at roughly 375px and 1280px widths when a browser is available. Say so if it was not possible.
8. **Deploy** to Vercel with `noindex`; verify HTTP 200.
9. **Save** URL, deployment ID, brief, design notes, status, timestamps in Notion.

## Content rules
- Use verified facts. Mark anything unverified as placeholder (for example "[Your opening hours]" or sample copy clearly written as sample).
- Do not invent testimonials, awards, prices, staff names, addresses or phone numbers.
- Do not copy logos, photos or text from the prospect's current site beyond what is needed to represent the business fairly; use neutral imagery and placeholders.
- No forms that collect data. Contact elements are inert or link to the prospect's own public contact details.
- No API keys, tokens or analytics IDs.

## Failure handling
| Failure | Action |
|---|---|
| Validation fails | Fix and re-validate; max 3 attempts, then `needs_review` |
| Too similar to prior demo | Change direction and rebuild |
| Deploy error | Retry up to 2 times with backoff; then `deploy_failed`, log error |
| URL does not return 200 | Treat as failed deploy |
| Vercel not connected | Build only; no email may include a demo link; give connection instructions |

When a demo is not deployed, the lead is **held** by default. It receives a no-demo email only if `demo.send_email_without_demo_if_deploy_fails` is true.

## Retirement
Demos can be retired (project removed) after the sequence ends, to avoid orphaned public pages.
