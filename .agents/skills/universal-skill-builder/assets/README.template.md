# {{skill-name}}

{{One-line description.}}

Works with: Claude / Claude Code, Codex / ChatGPT, GitHub Copilot, Gemini CLI, Antigravity, Freebuff.

## Install

```bash
# Shared folder read by Codex, Antigravity, Gemini CLI, Copilot, Freebuff
cp -r skills/{{skill-name}} ~/.agents/skills/

# Claude Code
cp -r skills/{{skill-name}} ~/.claude/skills/

# Claude.ai: upload dist/{{skill-name}}.zip at Customize > Skills
```

## Try it

> "{{Example prompt that should trigger the skill}}"

## What is inside

- `SKILL.md`: instructions and metadata
- `references/`: loaded only when needed
- `scripts/`: optional helpers (run with `--help`)

## Contributing

Run `python scripts/validate_skill.py skills/{{skill-name}}` before opening a PR.

## License

MIT
