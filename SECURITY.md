# Security Policy

## Reporting a vulnerability
Please report suspected vulnerabilities privately using GitHub's **"Report a vulnerability"** option on the repository's Security tab (private vulnerability reporting). Do not open a public issue for security problems. Include what you found, how to reproduce it, and the potential impact. We aim to acknowledge reports within a few days; this is a volunteer-maintained project with no formal SLA.

## Scope
In scope: the Skill instructions, gate library, validators, templates and docs in this repository (for example, a way to make the Skill send despite a suppression entry, leak a secret, or bypass the pause control).

Out of scope: vulnerabilities in Notion, Vercel, TinyFish, Gmail or any agent platform (report those to the vendor).

## Security design principles
- No secrets in the repository, in Notion, or in generated demo sites.
- Authorization via OAuth/connectors or platform secret stores only. The Skill never asks for passwords or OTPs.
- Fail-closed sending gates, mandatory suppression checks, and a global pause control.
- Generated demos are labelled, `noindex`, and contain no credentials.

See [docs/security-and-safety.md](docs/security-and-safety.md) for details.

## If you accidentally committed a secret
Revoke/rotate it immediately at the provider, then remove it from history. Deleting the file in a new commit is not enough.
