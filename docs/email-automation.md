# Email Automation

SCOUTFLOW AI is designed for **automatic sending** under agency-defined rules, not draft-only operation. Automatic sending only happens when every gate passes.

## Send capability {#send-capability}
Email integrations differ. Before sending the Skill verifies **send** capability separately from read/search/draft. If it cannot send it says so and does not send. It never reports drafts as sent. See [integrations.md](integrations.md#email).

## Prerequisites for any send
All of the following must be true (enforced by `send_gate`):

- `automation.mode = auto_send` and `paused = false`
- Legal acknowledgement recorded
- Sender postal address and agency identity configured
- Integrations verified, email **send** capability verified
- Lead in an allowed region and category, not excluded
- Recipient not suppressed; valid address
- Lead not in a terminal status (unsubscribed, not interested, bounced, needs review, etc.)
- No prior initial email (duplicate outreach blocked)
- Fewer than 3 prior send failures
- Under the daily send limit
- Inside the agency's send days and window in its timezone

Any failure blocks the send and is logged with its reasons.

## Message requirements (`validate_message`)
- Real sender identity (agency name) and postal address
- Opt-out line from config
- Non-deceptive subject (no fake `Re:`/`Fwd:`)
- Demo link present and **labelled as a concept demo**
- No banned phrases; no guarantees or unsupported claims
- Pricing only from configured packages, and only if allowed in first contact

## Sending procedure
1. Compute `Message Key`.
2. Query Email Conversations for that key. If a row exists in `sending` or `sent`, stop.
3. Create the row with status `sending`.
4. Send through the connected provider.
5. Success: store provider IDs and timestamp, status `sent`, update lead (`contacted`, `Initial Sent At`).
6. Failure: status `failed`, increment `Send Failures`, retry with backoff up to 3 total attempts.
7. Hard bounce or delivery failure reported by the provider: status `bounced`, suppress the address.

If Notion cannot be written (step 3), do **not** send.

## Delivery tracking
Only what the provider exposes: send result, bounce notifications arriving in the inbox. The Skill does not claim open or click tracking and does not add tracking pixels.

## Follow-ups
See [reply-management.md](reply-management.md) and `followup_gate`.

## Pause and stop
`pause` sets the flag immediately; a run in progress checks the flag before each message. Suppression additions take effect on the next gate check.

## Compliance
Cold-email law varies (for example CAN-SPAM in the US, CASL in Canada, GDPR/PECR in the UK and EU, and local laws elsewhere). The agency is responsible for lawful use, including consent rules where required. This project is not legal advice.
