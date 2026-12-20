#!/usr/bin/env python3
"""Validate an Agent Skills folder for portability across agents.

Usage: python validate_skill.py <skill-dir> [--strict]
Exit code 0 = no errors, 1 = errors (or warnings with --strict).
"""
import argparse
import re
import sys
from pathlib import Path

SPEC_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
CLAUDE_CODE_ONLY = {
    "when_to_use", "argument-hint", "arguments", "disable-model-invocation",
    "user-invocable", "disallowed-tools", "model", "effort", "context", "agent",
    "background", "hooks", "paths", "shell",
}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def parse_frontmatter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", text, re.S)
    if not m:
        return None, text
    raw, body = m.group(1), m.group(2)
    try:
        import yaml  # type: ignore
        data = yaml.safe_load(raw) or {}
        if not isinstance(data, dict):
            return None, text
        return data, body
    except ImportError:
        pass
    # Minimal fallback parser: top-level `key: value` and folded/indented continuation.
    data, key = {}, None
    for line in raw.splitlines():
        if re.match(r"^[A-Za-z_][\w-]*:", line):
            key, _, val = line.partition(":")
            val = val.strip()
            data[key] = "" if val in (">", "|", ">-", "|-") else val.strip("\"'")
        elif key and line.startswith((" ", "\t")):
            if isinstance(data[key], str):
                data[key] = (data[key] + " " + line.strip()).strip()
    return data, body


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("skill_dir")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = ap.parse_args()

    root = Path(args.skill_dir).resolve()
    errors, warns = [], []
    skill_md = root / "SKILL.md"

    if not root.is_dir():
        print(f"ERROR: {root} is not a directory")
        return 1
    if not skill_md.is_file():
        print("ERROR: SKILL.md not found (must be named exactly SKILL.md)")
        return 1

    text = skill_md.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)
    if fm is None:
        print("ERROR: SKILL.md must start with YAML frontmatter between --- lines")
        return 1

    # name
    name = fm.get("name")
    if not name:
        errors.append("frontmatter 'name' is missing")
    else:
        name = str(name)
        if len(name) > 64:
            errors.append(f"name is {len(name)} chars (max 64)")
        if not NAME_RE.match(name):
            errors.append("name must be lowercase letters, digits and single hyphens only")
        if name != root.name:
            errors.append(f"name '{name}' must match folder name '{root.name}'")
        if name in {"synced", "anthropic-skills"} or name.startswith("anthropic-skills"):
            errors.append(f"name '{name}' is reserved by Claude Code")

    # description
    desc = fm.get("description")
    if not desc or not str(desc).strip():
        errors.append("frontmatter 'description' is missing or empty")
    else:
        desc = " ".join(str(desc).split())
        if len(desc) > 1024:
            errors.append(f"description is {len(desc)} chars (max 1024)")
        if len(desc) < 60:
            warns.append("description is very short; say what it does AND when to use it")
        if not re.search(r"\b(use when|use this|use for|when the user|whenever)\b", desc, re.I):
            warns.append("description has no clear 'Use when ...' trigger")
        if "<" in desc or ">" in desc:
            warns.append("description contains < or >; some agents escape these")
        first = desc[:250]
        if len(desc) > 250 and not re.search(r"\b(use|when|whenever)\b", first, re.I):
            warns.append("put the key use case in the first ~250 chars; some agents truncate")

    # compatibility
    comp = fm.get("compatibility")
    if comp is not None and len(str(comp)) > 500:
        errors.append("compatibility exceeds 500 chars")

    # portability of keys
    for k in fm:
        if k in CLAUDE_CODE_ONLY:
            warns.append(f"'{k}' is Claude Code-only; claude.ai upload and the spec reject it")
        elif k not in SPEC_KEYS:
            warns.append(f"'{k}' is not in the Agent Skills spec; some tools will reject or ignore it")
    ato = str(fm.get("allowed-tools", ""))
    if re.search(r"\b(shell|bash)\b", ato, re.I):
        warns.append("allowed-tools pre-approves shell/bash; avoid in published skills")

    # size
    lines = text.count("\n") + 1
    if lines > 500:
        warns.append(f"SKILL.md is {lines} lines; move detail into references/ (aim < 500)")

    # links to local files
    for target in set(re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", body)):
        if re.match(r"^[a-z]+://|^mailto:", target):
            continue
        if not (root / target).exists():
            errors.append(f"broken relative link: {target}")
    for target in set(re.findall(r"`((?:scripts|references|assets)/[\w./-]+)`", body)):
        if not (root / target).exists() and "<" not in target and "*" not in target:
            warns.append(f"referenced file not found: {target}")

    # secrets / absolute paths
    for p in root.rglob("*"):
        if p.is_file() and p.suffix in {".md", ".py", ".sh", ".js", ".json", ".yml", ".yaml", ".txt"}:
            try:
                t = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            rel = p.relative_to(root)
            if re.search(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]", t):
                errors.append(f"possible hardcoded credential in {rel}")
            if re.search(r"/Users/\w+|/home/(?!claude\b)\w+|C:\\Users\\", t) and p.name != "validate_skill.py":
                warns.append(f"absolute personal path in {rel}")

    if not re.search(r"(?im)^#{1,3}\s+.*gotcha", body):
        warns.append("no Gotchas section; add one for mistakes the agent would otherwise make")

    for e in errors:
        print(f"ERROR: {e}")
    for w in warns:
        print(f"WARN:  {w}")
    if not errors and not warns:
        print(f"OK: {root.name} is valid and portable")
    elif not errors:
        print(f"OK with {len(warns)} warning(s): {root.name}")
    else:
        print(f"FAILED: {len(errors)} error(s), {len(warns)} warning(s)")
    return 1 if errors or (args.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())
