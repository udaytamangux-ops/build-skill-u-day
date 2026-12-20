# Writing a skill that triggers and performs

## Contents
- Descriptions
- Body content
- Calibrating control
- Patterns
- Anti-patterns
- Iterating

## Descriptions

The description is the only thing the agent reads before deciding to load the skill.

Formula: **what it does + when to use it + the words a user would type + near-misses to skip (optional)**.

Weak: `Helps with writing.`

Strong: `Drafts a client follow-up email from meeting notes. Use when the user pastes notes, a transcript or bullet points from a call and wants a recap, next steps or a thank-you email, even if they never say "follow-up".`

Checks:
- Key use case in the first 250 characters.
- No `<` or `>` (some tools escape them).
- Written in third person, no "I" or "you".
- Does not overlap another skill you ship. Overlap causes the wrong one to fire.
- If a tool shows only names, the name alone should hint at the task.

## Body content

Add what the agent would not know: your conventions, exact commands, non-obvious edge cases, file locations. Cut what it already knows (what a PDF is, how HTTP works). Ask of each paragraph: would the agent get this wrong without it? If not, delete it.

Moderate detail beats exhaustive detail. Concise steps plus one working example outperform a manual.

## Calibrating control

- **Flexible tasks** (reviews, writing, research): describe goals and criteria, and explain why. The agent adapts.
- **Fragile tasks** (migrations, releases, file format surgery): give the exact command and say "do not modify". Put it in a script if it must be identical every time.
- **Defaults, not menus**: name one tool and mention an escape hatch ("for scanned PDFs use OCR instead").
- **Procedures, not answers**: teach a method that generalizes, not the answer to one instance.

## Patterns that work

- **Gotchas section**: concrete corrections to mistakes the agent makes. Add one every time you correct the agent.
- **Output template**: a literal skeleton the agent can pattern-match. Inline if short, in `assets/` if long.
- **Checklist**: for multi-step flows with dependencies.
- **Validation loop**: do work, run a checker, fix, repeat until it passes.
- **Plan, validate, execute**: for batch or destructive work, write the plan to a file, validate it against the source of truth, then run it.
- **Decision tree**: for skills with several approaches, a short "if X use A, if Y use B".
- **Approval gate**: anything that sends, publishes, deletes or spends money pauses for the user's okay.
- **Progressive disclosure**: `SKILL.md` has the core; `references/` has depth with explicit "read X when Y" pointers. Give files over 300 lines a table of contents.

## Anti-patterns

| Problem | Fix |
|---|---|
| Vague trigger ("helps with docs") | Name the task, inputs and phrases |
| One skill doing three jobs | Split it |
| Generic advice ("follow best practices") | Replace with the specific rule or delete |
| Instructions in the body about when to trigger | Move to description |
| Long preamble explaining the domain | Start at the first action |
| Scripts that read secrets or embed keys | Use env vars or a connector; never ship credentials |
| Absolute or tool-specific paths | Use paths relative to the skill folder |
| Time-sensitive facts ("before August 2026 use...") | Remove or isolate in a clearly marked section |
| Menus of five equal options | Pick a default |

## Iterating

1. Run on a real task. Read the agent's trace, not only the result.
2. If it wandered, the instructions were vague, irrelevant or offered too many options.
3. If it did not load, fix the description.
4. If it loaded for the wrong request, narrow the description or add "Do not use for ...".
5. Repeat. Keep a small set of should-trigger and should-not-trigger prompts and rerun after each change.

For a structured eval loop, use the skill-creator skill (Claude) or `claude plugin eval` (Claude Code plugins).
