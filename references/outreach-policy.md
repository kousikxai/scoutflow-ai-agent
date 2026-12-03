# Reference: Outreach Policy

## Who may be contacted
Relevant **businesses** in allowed regions and categories, via a publicly listed business address, with no suppression entry and no terminal status.

## Email content rules
1. Honest sender identity: agency name and the real sender.
2. Sender postal address included.
3. Clear opt-out line (from config) in every email.
4. Truthful, non-deceptive subject. No fake `Re:`/`Fwd:`, no pretending a prior relationship or meeting.
5. Explain the value plainly: what was observed about their web presence, and what the concept demo shows.
6. Include the prospect's demo link and state it is a concept demo, not their official site.
7. Price only from configured packages, and only if first-contact pricing is allowed.
8. No guarantees, rankings promises, fabricated testimonials, urgency tricks or banned phrases.
9. Short: aim for under 150 words. One call to action.
10. Match the agency's tone.

## Limits
Daily cap, send window and days, regions, category exclusions: all from config, all enforced by `send_gate`. One initial email per lead, ever. Follow-ups only per `followup_gate`.

## Opt-out handling
Any request to stop, unsubscribe, or not be contacted, in any wording or language you can recognize, takes effect immediately: suppression entry, cancel follow-ups, status update, no further sales messages. Domain-level suppression is applied when the request clearly comes from the organization (not for free-mail domains).

## Complaints and legal language
Stop, suppress, flag `needs_review`, do not argue.

## Bounces
Hard bounce → suppress the address, status `bounced`. Do not retry.

## Required checks before send (in order)
`validate_message` → `send_gate` → write `sending` row → send → record result.

## Compliance
The agency is responsible for compliance with the laws that apply to it and its recipients (for example CAN-SPAM, CASL, GDPR/PECR). If the region requires prior consent for B2B email, do not target it. The Skill cannot decide this for the agency. If unsure, block that region.
