# universal-skill-builder

One skill that teaches an AI agent how to create, validate, install and publish
[Agent Skills](https://agentskills.io) that work across tools.

**Works with:** Claude / Claude Code, Codex / ChatGPT, GitHub Copilot, Gemini CLI, Antigravity, Freebuff / Codebuff.

## What it does

- Interviews you about the one job a skill should do
- Writes a portable `SKILL.md` (spec-only frontmatter, relative paths, a strong trigger description)
- Validates it (`scripts/validate_skill.py`)
- Installs it into each agent's skills folder or builds a claude.ai ZIP (`scripts/install_skill.py`)
- Walks you through publishing the repo to GitHub

## Install

```bash
git clone https://github.com/<you>/universal-skill-builder
cd universal-skill-builder

# Shared folder read by Codex, Antigravity, Gemini CLI, Copilot, Freebuff
mkdir -p ~/.agents/skills && cp -r skills/universal-skill-builder ~/.agents/skills/

# Claude Code
mkdir -p ~/.claude/skills && cp -r skills/universal-skill-builder ~/.claude/skills/

# Antigravity global folder
mkdir -p ~/.gemini/config/skills && cp -r skills/universal-skill-builder ~/.gemini/config/skills/

# Or let the script do it
python skills/universal-skill-builder/scripts/install_skill.py skills/universal-skill-builder --targets all --scope user

# Claude.ai: build the ZIP, then upload it at Customize > Skills
python skills/universal-skill-builder/scripts/install_skill.py skills/universal-skill-builder --zip dist/
```

Inside this repo, `.agents/skills/` and `.claude/skills/` are symlinks to `skills/`, so the skill
loads automatically when you open the repo in a supported agent. On Windows, copy instead of linking.

## Use it

> "Create a skill that turns my meeting notes into a client follow-up email, and make it work in Claude Code and Codex."

> "Convert this prompt into a portable skill and give me the GitHub commands."

## Validate

```bash
python skills/universal-skill-builder/scripts/validate_skill.py skills/universal-skill-builder
```

## Notes

Install paths were checked against each vendor's docs in December 2026. Tools change quickly;
see `skills/universal-skill-builder/references/agent-targets.md` for the table and sources.
Read any third-party skill before installing it.

## License

MIT
