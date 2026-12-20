# Agent targets: where skills live and what differs

Verified against vendor docs in December 2026. Tools change fast, so if an install does not load, check the vendor page listed in the last column.

## Contents
- Quick table
- Per-agent notes
- Portable frontmatter
- Making one repo serve every agent

## Quick table

| Agent | Project path | User path | Vendor docs |
|---|---|---|---|
| Claude Code | `.claude/skills/<name>/` | `~/.claude/skills/<name>/` | code.claude.com/docs/en/skills |
| Claude.ai / Desktop | n/a | upload ZIP at Customize > Skills | claude.com/docs/skills/how-to |
| Codex CLI / ChatGPT desktop | `.agents/skills/<name>/` | `~/.agents/skills/<name>/` | learn.chatgpt.com/docs/build-skills |
| GitHub Copilot | `.github/skills/`, `.claude/skills/` or `.agents/skills/` | `~/.copilot/skills/` or `~/.agents/skills/` | docs.github.com (add-skills) |
| Gemini CLI | `.gemini/skills/` or `.agents/skills/` | `~/.gemini/skills/` or `~/.agents/skills/` | geminicli.com/docs/cli/creating-skills |
| Antigravity (App, CLI, IDE) | `.agents/skills/` (legacy `.agent/skills/`) | `~/.gemini/config/skills/` (legacy `~/.gemini/antigravity/skills/`) | antigravity.google/docs/skills |
| Freebuff / Codebuff | `.agents/skills/` or `.claude/skills/` | `~/.agents/skills/` or `~/.claude/skills/` | codebuff.com/docs/tips/skills |

## Per-agent notes

**Claude Code.** Supports the standard plus extras: `disable-model-invocation`, `user-invocable`, `argument-hint`, `context: fork`, `paths`, `$ARGUMENTS`, `${CLAUDE_SKILL_DIR}`, and `` !`cmd` `` injection. Type `/skill-name` to invoke directly. Live-reloads edits; run `/reload-skills` if a new one is missing. Skills can also ship inside plugins.

**Claude.ai.** Upload a ZIP whose top level is `<skill-name>/SKILL.md`. Only the six spec frontmatter fields are accepted. Team and Enterprise plans can share or publish to the org.

**Codex / ChatGPT.** Scans `.agents/skills` from the working directory up to the repo root. Optional `agents/openai.yaml` sets display name, icon, default prompt, `policy.allow_implicit_invocation`, and MCP tool dependencies. Since Codex CLI 0.176 the initial skill list omits descriptions by default, so the skill name should describe the task. Invoke with `$skill-name` (CLI/IDE) or `@` (ChatGPT). Distribute to others as a plugin.

**GitHub Copilot.** Works in cloud agent, code review, Copilot CLI, the Copilot app and VS Code agent mode. `gh skill install|update|preview|publish` (public preview, needs gh 2.90+). `gh skill publish --dry-run` validates against the spec. For code review, a directory such as `code-review` is more likely to be picked up.

**Gemini CLI.** Discovery precedence from lowest to highest: built-in, extension, user, workspace. `gemini skills link .` links a dev folder, `gemini skills install <git-url>` installs from a repo. `/skills` lists what loaded. Gemini asks permission before activating a skill. Note: the CLI docs say it was replaced by Antigravity CLI for unpaid tiers in June 2026.

**Antigravity.** Defaults to `.agents/skills`, still reads `.agent/skills`. Also reads `.agents/skills` in each parent folder up to the repo root. `name` is optional and defaults to the folder name. In the CLI every skill becomes a `/skill-name` slash command (`/skills reload` after adding). The CLI also reads `~/.gemini/antigravity-cli/skills/` and `~/.gemini/skills/`. `agy plugin install <github-url>` installs a skill bundle from a repo.

**Freebuff / Codebuff.** Search order, lowest to highest priority: `~/.claude/skills`, `~/.agents/skills`, `.claude/skills`, `.agents/skills`. Each skill becomes `/skill:<name>`. The agent can also call the `skill` tool itself. Project skills override global ones of the same name. Skills load even from an untrusted repo directory, but agents and `mcp.json` there are withheld until trusted. A reported issue (CodebuffAI/codebuff #767) rejected `references/` reads for globally installed skills with `FILE_OUTSIDE_PROJECT`; it may be fixed in newer versions, but test it. `npx skills add <owner>/<repo> --skill <name>` is used by community repos to install.

## Portable frontmatter

Use only these keys so every target accepts the file:

```yaml
---
name: my-skill                 # required, matches folder
description: What + when ...   # required, <= 1024 chars
license: MIT                   # optional
compatibility: Needs Python 3  # optional, <= 500 chars
metadata:                      # optional free-form map
  version: "1.0.0"
allowed-tools: Read Grep       # optional, avoid shell/bash
---
```

Agent-only extras go in a separate branch or are documented as optional in the README. Never mix them into the portable file.

## Making one repo serve every agent

Recommended repo layout (see `github-publishing.md`):

```
skills/<name>/SKILL.md     # canonical source
.agents/skills/<name>  -> symlink to ../../skills/<name>   (Codex, Antigravity, Gemini, Copilot, Freebuff)
.claude/skills/<name>  -> symlink to ../../skills/<name>   (Claude Code, Freebuff, Copilot)
```

Symlinks are followed by Codex and Claude Code. On Windows or for ZIP downloads, copy instead, which `scripts/install_skill.py` does by default.
