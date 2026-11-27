# Use with other AI tools

The skills are plain Markdown in the open Agent Skills format (a folder with a `SKILL.md` that has a `name` and a `description`). Any assistant that can read files can follow them. Pick the row that matches your tool.

| Tool | Setup |
|---|---|
| Gemini (Gems) | create a Gem, paste [`chat-instructions.txt`](../templates/chat-instructions.txt) into its instructions, and add the 7 files listed in [use-with-chatgpt.md](use-with-chatgpt.md) as knowledge (Google announced a 10-file knowledge limit for Gems) |
| OpenAI Codex | copy `skills/aba-assignment` and `skills/aba-learn` into `~/.agents/skills/` (older Codex versions use `~/.codex/skills/`), or into `.agents/skills/` inside your project; put `templates/CLAUDE.md` and `templates/AGENTS.md` in the project root and `scripts/` in `.claude/scripts/` |
| Cursor, GitHub Copilot, Gemini CLI and other coding agents | put `CLAUDE.md` and `AGENTS.md` in the project root, the `skills/` folder in the project, and `scripts/` in `.claude/scripts/`; check your tool's docs for where it reads rules or skills, and point it there |
| Any chat AI that takes file uploads (Copilot, DeepSeek, Kimi, Qwen, Perplexity, …) | upload the 7 files at the start of a chat and paste `chat-instructions.txt` as your first message |

## What changes outside Claude Code

- **Scripts run on your laptop.** Coding agents (Codex, Cursor, Copilot in an editor) can run them for you; chat apps can't. See [scripts.md](scripts.md).
- **Triggering.** Tools that load skills pick one from its description. Elsewhere, name it: "Use aba-assignment."
- **Paths.** The skills say `.claude/scripts/...` and `CLAUDE.md` because they were written for Claude Code. Keep those names and every reference still resolves.

## Tip for weaker or smaller models

Ask for one step at a time ("give me only the options memo"), and always ask for the check script. The rules in `CLAUDE.md` are what keep the numbers honest; a model that skips them will still sound confident.
