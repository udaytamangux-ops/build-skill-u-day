# Publishing a skill repo to GitHub

## Contents
- Repo layout
- Commands
- Release assets
- How users install it
- Pre-publish checklist

## Repo layout

Single skill:

```
my-skill/                      # repo root = skill folder
├── SKILL.md
├── scripts/  references/  assets/
├── README.md                  # for humans; not loaded by agents
├── LICENSE
└── .gitignore
```

Collection of skills (recommended for several):

```
my-skills/
├── README.md
├── LICENSE
├── skills/
│   ├── skill-one/SKILL.md
│   └── skill-two/SKILL.md
├── .agents/skills/skill-one -> ../../skills/skill-one     # symlink
├── .claude/skills/skill-one -> ../../skills/skill-one     # symlink
└── .github/workflows/validate.yml
```

Keep the canonical copy in `skills/`. Do not hand-edit the symlinked paths.

## Commands

Run these yourself, since a sandbox has no access to your GitHub account.

```bash
cd my-skills
git init -b main
git add .
git commit -m "Add skills"

# with GitHub CLI
gh auth login                       # once
gh repo create my-skills --public --source=. --remote=origin --push

# or with plain git, after creating an empty repo on github.com
git remote add origin git@github.com:<you>/my-skills.git
git push -u origin main
```

Optional, Copilot's validator and publisher (gh 2.90+, preview):

```bash
gh skill publish --dry-run     # validate against the Agent Skills spec
gh skill publish --fix         # auto-fix metadata
gh skill publish               # tag and release
```

Add topics so people can find it: `gh repo edit --add-topic agent-skills --add-topic claude-code --add-topic codex`.

## Release assets

Tag a version and attach one ZIP per consumer:

```bash
python scripts/install_skill.py skills/my-skill --zip dist/      # claude.ai upload: my-skill.zip
gh release create v1.0.0 dist/*.zip --title "v1.0.0" --notes "Initial release"
```

The ZIP's top level must be the skill folder (`my-skill/SKILL.md`), never `SKILL.md` at the ZIP root.

## How users install it

Put this in the README:

```bash
# any agent that reads ~/.agents/skills (Codex, Antigravity, Gemini CLI, Copilot, Freebuff)
git clone https://github.com/<you>/my-skills && cp -r my-skills/skills/my-skill ~/.agents/skills/

# Claude Code
cp -r my-skills/skills/my-skill ~/.claude/skills/

# Copilot CLI
gh skill install <you>/my-skills my-skill

# Antigravity
agy plugin install https://github.com/<you>/my-skills

# Gemini CLI
gemini skills install https://github.com/<you>/my-skills

# Freebuff / Codebuff and many others
npx skills add <you>/my-skills --skill my-skill

# Claude.ai: download the ZIP from Releases, then Customize > Skills > upload
```

Some of these installers (`agy plugin`, `gemini skills install`, `npx skills`) expect a particular repo shape. Check the vendor docs if one fails, and fall back to the `cp` commands, which always work.

## Pre-publish checklist

- [ ] `python scripts/validate_skill.py` passes with no ERROR for every skill
- [ ] Folder name equals frontmatter `name`
- [ ] No secrets, tokens, personal paths or private URLs (grep for `key`, `token`, `/Users/`, `/home/`)
- [ ] Scripts are readable, documented with `--help`, and do nothing destructive without a flag
- [ ] LICENSE present and matches the `license` field
- [ ] README states supported agents, install commands and an example prompt
- [ ] Tested in at least one agent from a clean install
- [ ] Any agent-specific extras are documented as optional

Users should read a skill before installing it. Skills can carry prompt injections or malicious scripts, so keep yours plain and reviewable.
