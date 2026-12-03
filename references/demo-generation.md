# Reference: Demo Generation

## Principles
1. Unique per prospect. 2. Relevant to the actual business. 3. Honest and labelled. 4. Responsive. 5. Safe.

## Design variation
Pick a direction per lead and record it. Vary at least three of: palette, type pairing, layout structure, hero style, section order, imagery approach, tone of copy. Choose by business type, for example:

| Business type | Directional cues |
|---|---|
| Restaurant / café | Warm palette, menu-forward, hours and location prominent, appetizing imagery placeholders |
| Salon / spa | Soft, elegant, booking call-to-action, services and pricing blocks |
| Clinic / dental | Clean, calm, trust signals, services, accessible contrast, clear contact |
| Gym / studio | Energetic, bold type, class schedule block, membership call-to-action |
| Trades / local services | Direct, high contrast, service areas, click-to-call prominence |

The agency's preferred demo style sets the baseline.

## Build requirements
- Single self-contained static project (HTML/CSS/minimal JS).
- Mobile-first, fluid layout, viewport meta, readable type, 44px tap targets, contrast ≥ 4.5:1 for text.
- Semantic landmarks, alt text, visible focus states.
- Fast: no heavy frameworks, optimized or placeholder imagery, no blocking third-party scripts.
- `<meta name="robots" content="noindex">` and a `noindex` header where configured.
- Disclaimer banner and footer: concept demo, not the official website.

## Content
Use verified information. Everything unverified is a placeholder or labelled sample copy. No fabricated testimonials, awards, staff, prices or contact details. Never reproduce a competitor agency's or the prospect's copyrighted material beyond fair representation.

## Validation (all must pass)
`validate_demo()`; manual or browser check at about 375px and 1280px; no horizontal scroll at 375px; `similarity()` < 0.80 against recent demos.

## Deployment
Deploy via Vercel; capture URL and deployment ID; verify HTTP 200; retry up to 2 times on failure; on persistent failure mark `deploy_failed` and hold the lead.

## Records
Website Demos row: Lead, brief, design notes, URL, deployment ID, status, similarity, timestamps, error.

## Never
Embed keys, tokens, analytics IDs or form endpoints; present the demo as the prospect's real site; leave it indexable.
