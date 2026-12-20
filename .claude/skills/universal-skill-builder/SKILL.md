---
name: universal-skill-builder
description: Create, validate, install and publish Agent Skills (SKILL.md folders) that work across Claude, Claude Code, Codex / ChatGPT, GitHub Copilot, Gemini CLI, Antigravity and Freebuff / Codebuff, and publish them to GitHub. Use this whenever the user wants to create a skill, turn a prompt or workflow into a reusable skill, make a skill portable across AI agents, fix a skill that does not trigger, convert a skill between tools, or upload a skill repo to GitHub, even if they only say "make this reusable" or "save this as a skill".
license: MIT
compatibility: Needs Python 3.8+ for scripts/validate_skill.py and scripts/install_skill.py. Needs git, and optionally the gh CLI, to publish.
metadata:
  version: "1.0.0"
---

# Universal Skill Builder

Build one skill that follows the open Agent Skills standard (agentskills.io) so it loads in every major agent, then validate it, install it per agent and publish it.

## Workflow

Copy this checklist and tick it off:

```
- [ ] 1. Capture intent (one job, trigger phrases, output format)
- [ ] 2. Pick target agents
- [ ] 3. Write SKILL.md from assets/SKILL.template.md
- [ ] 4. Validate: python scripts/validate_skill.py <skill-dir>
- [ ] 5. Test on 2-3 realistic prompts (and 1 that should NOT trigger)
- [ ] 6. Install for each target: python scripts/install_skill.py ...
- [ ] 7. Publish to GitHub (read references/github-publishing.md)
```

### 1. Capture intent

If the conversation already contains a workflow the user wants captured, extract the steps, corrections they made and input/output formats first. Then confirm only the gaps:

1. What single job should the skill do?
2. What would a user actually type to need it? (these words go in the description)
3. What does a good result look like? Ask for an example if they have one.
4. Does it need scripts, or are instructions enough? Default to instructions only.

One skill = one coherent job. If the request spans two jobs, propose two skills.

### 2. Pick targets

Default to **portable mode** unless the user names a tool. Portable mode means: frontmatter limited to the six spec fields, relative paths only, no tool-specific syntax. Read `references/agent-targets.md` for per-agent install paths, extras and caveats. Only add agent-specific features (Claude Code `disable-model-invocation`, Codex `agents/openai.yaml`) after the portable core works, and say so in the README.

### 3. Write SKILL.md

Start from `assets/SKILL.template.md`. Rules that matter most:

- **name**: lowercase letters, digits, hyphens, max 64 chars, identical to the folder name. Make it task-descriptive (`write-release-notes`, not `release`), because some agents list only names.
- **description**: max 1,024 chars, but put the key use case in the first ~250 chars, since some agents truncate. Say what it does and when to use it, using the user's own words. Be slightly pushy: agents under-trigger skills. Avoid `<` and `>` characters.
- **Body**: imperative steps, a default tool or approach rather than a menu, a short example of the expected output, and a Gotchas section for mistakes the agent would otherwise make. Skip what the agent already knows.
- **Size**: under 500 lines. Move long material into `references/` and say exactly when to read each file, for example: "If the API returns non-200, read the errors file in references/."
- **Scripts**: only for deterministic or fragile steps. Reference them by relative path from the skill folder, tell the agent to run `--help` before reading source, and never embed credentials.

Full guidance and anti-patterns: `references/writing-guide.md`. Read it when drafting a description or when a skill is not triggering.

### 4. Validate

```bash
python scripts/validate_skill.py path/to/skill-dir
```

It checks frontmatter, name/folder match, description length and brackets, line count, broken relative links and non-portable frontmatter keys. Fix every ERROR. Treat WARN items as advice. If the official validator is available, also run `skills-ref validate path/to/skill-dir`.

### 5. Test

Run the skill by hand on realistic, messy requests, not tidy ones. Check two things separately: did the agent load the skill, and did the output follow it? Include one near-miss prompt that should not trigger it. If it did not load, rewrite the description. If it loaded but the output is off, tighten the instructions or add a gotcha. Two or three passes is normal.

### 6. Install

```bash
# preview what would be written
python scripts/install_skill.py path/to/skill-dir --targets all --scope project --dry-run
# install for real
python scripts/install_skill.py path/to/skill-dir --targets claude-code,codex,antigravity,freebuff --scope user
```

Targets: `claude-code`, `codex`, `copilot`, `gemini`, `antigravity`, `freebuff`, `agents` (the shared `.agents/skills` folder), `all`. Scope is `project` (current directory) or `user` (home directory). Existing installs are never overwritten without `--force`.

Claude.ai (web/app) takes a ZIP instead. Build it with `python scripts/install_skill.py <skill-dir> --zip out/` and upload under Customize > Skills. The ZIP's top level must be the skill folder itself.

### 7. Publish to GitHub

Read `references/github-publishing.md` for the repo layout, README template, `gh` commands and release steps. You cannot push to the user's account from a sandbox, so give them the exact commands and ask them to run them.

## Gotchas

- `.agents/skills/` is the closest thing to a universal location: Codex, Antigravity, Gemini CLI, Copilot and Freebuff all read it. Claude Code reads `.claude/skills/` instead, so a cross-agent repo ships both or tells users to symlink.
- Claude Code's extra frontmatter (`argument-hint`, `disable-model-invocation`, `context`) makes claude.ai uploads fail with an "unexpected key" error. Keep portable skills to `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`.
- Do not pre-approve `shell` or `bash` in `allowed-tools` for a skill you publish. Users will not expect it.
- A folder named differently from `name`, or a `SKILL.md` sitting at the root of a ZIP, is silently not loaded.
- Freebuff/Codebuff has had trouble reading `references/` files from skills installed globally, outside the project. For skills that depend on references, prefer a project install, or keep the essential rules inside `SKILL.md`.
- Never put the "when to use" text only in the body. The body loads after the trigger decision.
