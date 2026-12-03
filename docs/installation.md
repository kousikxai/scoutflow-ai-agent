# Installation

## Requirements
An AI agent environment that can, at minimum:

| Capability | Needed for | Required? |
|---|---|---|
| Read/write Notion | Config and all data | Yes |
| Browse/fetch web pages (TinyFish or equivalent) | Research | Yes for discovery |
| Deploy to Vercel | Demos | Yes for demos |
| Read **and send** email | Outreach, replies | Yes for auto-send |
| Run Python 3.9+ (optional) | Call the gate library | Recommended |
| Scheduled runs | Unattended daily operation | Needed for automation |

If a capability is missing the Skill degrades safely (see `SKILL.md` §2) and tells you what to connect. No platform is claimed to be fully validated yet; see the README testing table.

## Get the files
```bash
git clone https://github.com/kousikxai/scoutflow-ai-agent.git
cd scoutflow-ai-agent
python3 -m unittest discover -s tests -v
python3 scripts/check_repo.py .
```

## Install by platform

### Claude (Skills-capable surfaces)
1. Package the repository folder (must contain `SKILL.md` at its root, plus `references/`, `templates/`, `scripts/`) as a Skill and upload it in your Skills settings, or place the folder in the Skills directory your Claude product uses.
2. Connect the Notion, Vercel and email connectors in the product's connector settings. Add TinyFish if your platform offers it.
3. Start a chat and say `setup`.

Exact menus change between releases; follow the platform's current Skills documentation.

### ChatGPT / Codex
Use `SKILL.md` as project or agent instructions and attach the other folders as reference files. Connect equivalent tools for Notion, Vercel and email. Capabilities differ, so run `setup` and read the preflight result honestly. **Untested.**

### Cursor
Add `SKILL.md` as a rules file and configure MCP servers for Notion and Vercel. Email sending usually requires an additional MCP server. **Untested.**

### Gemini
Provide `SKILL.md` as system/context instructions and connect equivalent tools. **Untested.**

### Other agents
Any agent that satisfies the capability table can follow `SKILL.md`.

## First run
Say `setup`. The Skill will run a preflight, interview you, create the Notion workspace, and leave automation **paused**. See [onboarding.md](onboarding.md).

## Uninstall
Remove the Skill. Your Notion workspace is untouched; delete it manually if desired. Revoke connector access in each provider's settings.
