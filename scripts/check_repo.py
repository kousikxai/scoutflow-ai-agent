#!/usr/bin/env python3
"""Repository validator for SCOUTFLOW AI.

Checks: required files, SKILL.md frontmatter, example config, relative Markdown links,
secret-like strings, and accidental Supabase usage. Stdlib only. Exit code 1 on failure.

Usage: python3 scripts/check_repo.py [repo_root]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REQUIRED = [
    "SKILL.md", "README.md", "LICENSE", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", ".gitignore",
    "docs/architecture.md", "docs/installation.md", "docs/onboarding.md", "docs/integrations.md",
    "docs/notion-database-schema.md", "docs/lead-discovery.md", "docs/website-demo-generation.md",
    "docs/email-automation.md", "docs/reply-management.md", "docs/scheduling.md",
    "docs/security-and-safety.md", "docs/troubleshooting.md",
    "references/agency-profile.md", "references/lead-research.md", "references/outreach-policy.md",
    "references/email-management.md", "references/demo-generation.md", "references/workflow-rules.md",
    "templates/agency-config.example.json", "templates/outreach-email.md",
    "templates/reply-policy.example.md", "templates/demo-brief.md", "templates/scheduler-prompt.md",
    "examples/onboarding-example.md", "examples/lead-record-example.md", "examples/workflow-example.md",
    "tests/skill-validation.md", "tests/workflow-test-cases.md", "tests/safety-test-cases.md",
    "tests/test_gates.py", "scripts/scoutflow_core/gates.py",
]

SECRET_PATTERNS = [
    r"AKIA[0-9A-Z]{16}", r"ghp_[A-Za-z0-9]{30,}", r"github_pat_[A-Za-z0-9_]{30,}",
    r"sk-[A-Za-z0-9]{20,}", r"xox[baprs]-[A-Za-z0-9-]{10,}", r"secret_[A-Za-z0-9]{30,}",
    r"ntn_[A-Za-z0-9]{30,}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    r"(?i)(api[_-]?key|token|password)\s*[:=]\s*['\"][A-Za-z0-9_\-/+=]{16,}['\"]",
]
SUPABASE_PATTERNS = [r"supabase\.co", r"SUPABASE_[A-Z_]+", r"@supabase/", r"createClient\("]
TEXT_EXT = {".md", ".json", ".py", ".txt", ".yml", ".yaml", ".gitignore", ""}
SELF = {"scripts/check_repo.py"}
SKIP_DIRS = {".git", "__pycache__", "node_modules"}


def files(root: Path):
    for p in sorted(root.rglob("*")):
        if p.is_file() and not (set(p.relative_to(root).parts) & SKIP_DIRS):
            yield p


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    errors: list[str] = []

    for rel in REQUIRED:
        if not (root / rel).is_file():
            errors.append(f"missing required file: {rel}")

    skill = root / "SKILL.md"
    if skill.is_file():
        m = re.match(r"^---\n(.*?)\n---\n", skill.read_text(encoding="utf-8"), re.S)
        if not m:
            errors.append("SKILL.md: missing YAML frontmatter")
        else:
            fm = m.group(1)
            if not re.search(r"^name:\s*scoutflow-ai\s*$", fm, re.M):
                errors.append("SKILL.md: frontmatter 'name' must be scoutflow-ai")
            d = re.search(r"^description:\s*(.+)$", fm, re.M)
            if not d or len(d.group(1)) < 80:
                errors.append("SKILL.md: frontmatter 'description' missing or too short")
            elif len(d.group(1)) > 1024:
                errors.append("SKILL.md: description over 1024 chars")

    cfg = root / "templates/agency-config.example.json"
    if cfg.is_file():
        try:
            data = json.loads(cfg.read_text(encoding="utf-8"))
            for k in ("schema_version", "agency", "targeting", "limits", "schedule", "followups",
                      "automation", "compliance", "pricing", "demo", "notion"):
                if k not in data:
                    errors.append(f"agency-config.example.json: missing key '{k}'")
            if data.get("automation", {}).get("paused") is not True:
                errors.append("agency-config.example.json: automation.paused must default to true")
            if data.get("automation", {}).get("mode") == "auto_send":
                errors.append("agency-config.example.json: example must not ship in auto_send mode")
            if data.get("compliance", {}).get("legal_acknowledged") is not False:
                errors.append("agency-config.example.json: legal_acknowledged must default to false")
        except json.JSONDecodeError as e:
            errors.append(f"agency-config.example.json: invalid JSON ({e})")

    link_re = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")
    for p in files(root):
        rel = p.relative_to(root).as_posix()
        if p.suffix not in TEXT_EXT and p.name != ".gitignore":
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for pat in SECRET_PATTERNS:
            if re.search(pat, text):
                errors.append(f"{rel}: secret-like string matches /{pat}/")
        if rel not in SELF:
            for pat in SUPABASE_PATTERNS:
                if re.search(pat, text):
                    errors.append(f"{rel}: Supabase reference matches /{pat}/ (Notion is the only datastore)")
        if p.suffix == ".md":
            for target in link_re.findall(text):
                if re.match(r"^[a-z]+:", target) or target.startswith("mailto:"):
                    continue
                if not (p.parent / target).resolve().exists():
                    errors.append(f"{rel}: broken relative link -> {target}")

    if errors:
        print(f"FAILED ({len(errors)} problem(s)):")
        for e in errors:
            print("  -", e)
        return 1
    n = sum(1 for _ in files(root))
    print(f"OK: {n} files checked, structure/metadata/config/links/secrets/datastore rules pass.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
