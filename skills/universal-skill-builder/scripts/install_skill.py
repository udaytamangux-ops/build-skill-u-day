#!/usr/bin/env python3
"""Install an Agent Skill folder into one or more AI agents, or build a claude.ai ZIP.

Examples:
  python install_skill.py my-skill --targets all --scope project --dry-run
  python install_skill.py my-skill --targets claude-code,codex --scope user
  python install_skill.py my-skill --zip dist/
  python install_skill.py --list
"""
import argparse
import shutil
import sys
import zipfile
from pathlib import Path

# target -> (project-relative dir, user-relative dir under $HOME)
TARGETS = {
    "agents":      (".agents/skills",  ".agents/skills"),          # shared: Codex, Antigravity, Gemini, Copilot, Freebuff
    "claude-code": (".claude/skills",  ".claude/skills"),
    "codex":       (".agents/skills",  ".agents/skills"),
    "copilot":     (".github/skills",  ".copilot/skills"),
    "gemini":      (".gemini/skills",  ".gemini/skills"),
    "antigravity": (".agents/skills",  ".gemini/config/skills"),
    "freebuff":    (".agents/skills",  ".agents/skills"),
}
ALL = ["claude-code", "codex", "copilot", "gemini", "antigravity", "freebuff"]
IGNORE = shutil.ignore_patterns(".git", "__pycache__", "*.pyc", ".DS_Store", "evals", "node_modules")


def dest_for(target, scope, base):
    proj, user = TARGETS[target]
    return (Path.cwd() if scope == "project" else Path.home()) / (proj if scope == "project" else user)


def make_zip(src: Path, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{src.name}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(src.rglob("*")):
            rel = p.relative_to(src)
            if any(part in {".git", "__pycache__", ".DS_Store", "evals", "node_modules"} for part in rel.parts):
                continue
            if p.is_file():
                z.write(p, Path(src.name) / rel)   # top level = skill folder
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skill_dir", nargs="?")
    ap.add_argument("--targets", default="agents", help=f"comma list or 'all'. Options: {', '.join(TARGETS)}")
    ap.add_argument("--scope", choices=["project", "user"], default="project")
    ap.add_argument("--force", action="store_true", help="overwrite an existing install")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--zip", metavar="OUT_DIR", help="build a claude.ai-uploadable ZIP instead of installing")
    ap.add_argument("--list", action="store_true", help="print install locations and exit")
    a = ap.parse_args()

    if a.list:
        for t, (p, u) in TARGETS.items():
            print(f"{t:12} project: {p:18} user: ~/{u}")
        return 0
    if not a.skill_dir:
        ap.error("skill_dir is required")

    src = Path(a.skill_dir).resolve()
    if not (src / "SKILL.md").is_file():
        print(f"ERROR: {src}/SKILL.md not found")
        return 1

    if a.zip:
        if a.dry_run:
            print(f"[dry-run] would write {Path(a.zip) / (src.name + '.zip')}")
            return 0
        out = make_zip(src, Path(a.zip))
        print(f"Wrote {out}  (upload at Customize > Skills in claude.ai)")
        return 0

    names = ALL if a.targets == "all" else [t.strip() for t in a.targets.split(",") if t.strip()]
    bad = [t for t in names if t not in TARGETS]
    if bad:
        print(f"ERROR: unknown target(s): {', '.join(bad)}. Use --list.")
        return 1

    done = set()
    rc = 0
    for t in names:
        dest = dest_for(t, a.scope, None) / src.name
        if dest in done:
            print(f"skip   {t:12} -> {dest} (same folder as an earlier target)")
            continue
        done.add(dest)
        if dest.exists() and not a.force:
            print(f"EXISTS {t:12} -> {dest} (use --force to overwrite)")
            rc = 1
            continue
        if a.dry_run:
            print(f"[dry-run] {t:12} -> {dest}")
            continue
        if dest.exists():
            shutil.rmtree(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dest, ignore=IGNORE)
        print(f"ok     {t:12} -> {dest}")
    if not a.dry_run:
        print("Restart the agent or run its reload command (e.g. /reload-skills, /skills reload) if the skill does not appear.")
    return rc


if __name__ == "__main__":
    sys.exit(main())
