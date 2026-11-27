# ABA Skills

[![validate](https://github.com/Josh-Joestar/aba-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/Josh-Joestar/aba-skills/actions/workflows/validate.yml)

**AI playbooks for Advanced Business Analytics: run an assignment end to end, and actually understand it.**

Two skills, written from a full semester of team workshops, individual homework and a midterm project. They tell an AI assistant *how* to work: what to ask before touching data, how to keep every number traceable, when to stop and let you decide, and how to explain the result so you can defend it in class. They're plain Markdown, so they work with Claude, ChatGPT, Gemini, Codex and most other assistants.

| | |
|---|---|
| **aba-assignment** | brief → options memo → clean data with a basis table → RapidMiner/SAS numbers → check script → submission + explainer |
| **aba-learn** | lecture previews, from-zero explanations on real data rows, RapidMiner walkthroughs, presentation scripts and likely professor questions |

> Use these within your course's AI policy. They make the AI more rigorous; they don't replace doing the work.

---

## Contents

- [What it does](#what-it-does)
- [Quick start: pick your AI](#quick-start-pick-your-ai)
- [Which files to give your AI](#which-files-to-give-your-ai)
- [How an assignment runs](#how-an-assignment-runs)
- [How you know the results hold up](#how-you-know-the-results-hold-up)
- [Repository layout](#repository-layout)
- [Helper scripts](#helper-scripts)
- [Learning language](#learning-language)
- [FAQ](#faq)
- [What's been tested](#whats-been-tested)

---

## What it does

| You want to… | Skill | What you get |
|---|---|---|
| Start an assignment | aba-assignment | a deliverable checklist that maps every question in the brief to a deliverable, then an **options memo**: 3–5 ways to do it, a rule for picking one, if-then strategy ideas |
| Get numbers you can defend | aba-assignment | a **basis table** (which version of the data each number uses, reconciled), numbers taken only from tool exports, a **check script** that recomputes everything |
| Build a RapidMiner process | aba-assignment | the process written in code, linted, run headless, explained step by step, then dropped into your GUI |
| Hand in | aba-assignment | a short, conclusion-first submission and an explainer that teaches the why; an intermediate-data pack you can filter in Excel |
| Analyze open-ended text with an LLM | aba-assignment | theme table first, batch labeling, verbatim-quote checks, counts done in code, reliability across tools |
| Review a teammate's version | aba-assignment | structure, consistency and basis checks, a rerun of their settings, then adopt / fix / don't use, each with a reason |
| Prep for a lecture | aba-learn | a preview card: the lecture's storyline, concept cards, the professor's speaker notes decoded, open questions |
| Finally get a concept | aba-learn | one real record first, then the reason, a hand calculation, the full result, and a sentence you can say in class |
| Learn RapidMiner or SAS | aba-learn | a 1–2 page process walkthrough, or a click-by-click manual with wiring tables and a screenshot list |
| Present or get grilled | aba-learn | a script in the speaker notes, a number table per slide, likely professor questions with short answers, a device-free cue card, debate cards |

---

## Quick start: pick your AI

| Your AI | Effort | What you do | Guide |
|---|---|---|---|
| **Claude Code** (terminal or desktop app) | 5 min | copy `skills/`, `scripts/` and `CLAUDE.md` into your course folder; everything runs, scripts included | [use-with-claude-code.md](docs/use-with-claude-code.md) |
| **Claude app** (claude.ai, desktop, mobile) | 3 min | upload two skill zips, add `CLAUDE.md` to a project | [use-with-claude-app.md](docs/use-with-claude-app.md) |
| **ChatGPT** | 3 min | make a Project, upload 7 files, paste the instruction block (workspace accounts can also upload Skills) | [use-with-chatgpt.md](docs/use-with-chatgpt.md) |
| **Gemini, Codex, Cursor, Copilot, any other** | 3–5 min | upload the 7 files and paste the instruction block, or install the skill folders where your tool looks for them | [use-with-other-ais.md](docs/use-with-other-ais.md) |

**Downloads** (latest release):
[aba-skills.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-skills.zip) (everything) ·
[aba-assignment.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-assignment.zip) ·
[aba-learn.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-learn.zip) ·
short-description versions for apps that cap descriptions at 200 characters:
[aba-assignment-short.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-assignment-short.zip) ·
[aba-learn-short.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-learn-short.zip)

Not technical? Click **aba-skills.zip**, unzip it, open the guide for your AI above, and follow the numbered steps.

---

## Which files to give your AI

Seven text files carry everything. Tools that install skills get them from the skill folders; for any chat AI, upload these:

| File | What it is | Needed for |
|---|---|---|
| [`templates/CLAUDE.md`](templates/CLAUDE.md) | standing rules: two writing roles, basis discipline, display vs computed values, delivery self-check, language matrix, folder layout | both skills |
| [`skills/aba-assignment/SKILL.md`](skills/aba-assignment/SKILL.md) | the assignment playbook, steps 1–10 | assignments |
| [`skills/aba-assignment/references/options_memo.md`](skills/aba-assignment/references/options_memo.md) | options memo template and rules | assignments |
| [`skills/aba-assignment/references/rapidminer.md`](skills/aba-assignment/references/rapidminer.md) | RapidMiner write → lint → run → explain → hand off, known traps | RapidMiner work |
| [`skills/aba-assignment/references/rapidminer_ports.md`](skills/aba-assignment/references/rapidminer_ports.md) | port names and key parameters of 50 operators that ran on AI Studio 2026.0.5 | RapidMiner work |
| [`skills/aba-assignment/references/genai_text.md`](skills/aba-assignment/references/genai_text.md) | method for theme and sentiment analysis with LLMs | text analysis |
| [`skills/aba-learn/SKILL.md`](skills/aba-learn/SKILL.md) | the learning playbook, modes A, B1, B2, C | learning, presenting |

Then paste [`templates/chat-instructions.txt`](templates/chat-instructions.txt) as the project or first-message instructions. It tells the AI which file to follow when, and to show you the options memo before any analysis.

---

## How an assignment runs

1. **You share the brief and data.** The AI maps every question in the brief to a deliverable and reads every file the brief cites (method requirements often hide there).
2. **Options memo.** Business research with linked sources, 3–5 options each with a business lens and a baseline, a selection rule written before results, and if-then strategy hypotheses. **The AI stops here until you pick.** This is the only decision you must make.
3. **Basis table.** Raw → deduplicated → cleaned, with row counts that reconcile exactly.
4. **Where numbers come from.** Anything the brief wants in RapidMiner or SAS comes only from that tool's exports, collected into `numbers.json`.
5. **Analysis.** The chosen option and the comparison options run with the same tool and settings; random steps get fixed seeds.
6. **Strategy.** Each hypothesis from the memo gets marked held, overturned or partly held.
7. **Check script.** Recomputes every number from raw and asserts key wording. Must PASS.
8. **Delivery.** Word budget first, then the submission (conclusion-first, numbers in tables), a layout check with the real page count, an intermediate-data pack, and an explainer.
9. **Learning and presenting** hand over to aba-learn.
10. **Teammates.** Their versions get the same structure, consistency, basis and rerun checks.

The full workflow with every rule and the past-assignment story behind it: [`skills/aba-assignment/SKILL.md`](skills/aba-assignment/SKILL.md). How to write the memo: [docs/options-memo.md](docs/options-memo.md).

---

## How you know the results hold up

- The raw file is never edited, and the basis counts tie out (`2510 − 10 = 2500 − 4 = 2496`).
- Every number shown carries its basis label; numbers from different bases are never compared.
- Numbers come from export files, and export row counts match the tool's totals.
- A check script recomputes every reported number from raw before hand-in.
- The selection rule is written before results; the method is tested on data it never saw; random steps rerun with 2–3 seeds.
- Facts and judgments are labeled; no invented examples.

Full checklist, red-flag table and the exact questions to ask your AI: [docs/checking-results.md](docs/checking-results.md).

---

## Repository layout

```
aba-skills/
├── README.md                       you are here
├── LICENSE                         MIT
├── skills/                         the two skills (Agent Skills format: folder + SKILL.md)
│   ├── aba-assignment/
│   │   ├── SKILL.md                assignment playbook
│   │   └── references/             options_memo.md · rapidminer.md · rapidminer_ports.md · genai_text.md
│   └── aba-learn/
│       └── SKILL.md                learning playbook
├── templates/                      files you copy into your own course folder or AI project
│   ├── CLAUDE.md                   standing rules the skills refer to
│   ├── AGENTS.md                   pointer file for Codex, Cursor and other coding agents
│   └── chat-instructions.txt       instruction block for ChatGPT, Gemini and other chat AIs
├── scripts/                        helper scripts the skills call (.claude/scripts/ in your project)
│   ├── rapidminer.py               write, lint, run, explain RapidMiner processes
│   ├── extract_deck.py             lecture deck → outline + images + speaker notes
│   ├── md2pdf.py                   Markdown → PDF/HTML via Chrome
│   ├── md2docx.js                  Markdown → Word
│   ├── render_check.py             real page count + page images
│   ├── requirements.txt            Python packages (pandas, pdfplumber)
│   └── package.json                Node package (docx)
├── docs/                           guides
│   ├── use-with-claude-code.md
│   ├── use-with-claude-app.md
│   ├── use-with-chatgpt.md
│   ├── use-with-other-ais.md
│   ├── scripts.md
│   ├── checking-results.md
│   └── options-memo.md
├── tools/
│   ├── build_release.py            builds the release zips into dist/
│   └── validate.py                 repo checks: frontmatter, links, scripts, RapidMiner lint, release zips
└── .github/workflows/validate.yml  runs validate.py on every push
```

---

## Helper scripts

The skills run fine as plain instructions. These scripts make a few steps exact instead of approximate.

| Script | Does | Needs |
|---|---|---|
| `rapidminer.py` | RapidMiner processes in code: lint, headless run, step-by-step explanation, hand-off to the GUI | Python + pandas; Altair AI Studio for runs (macOS path) |
| `extract_deck.py` | pulls text, speaker notes and every image out of a .pptx/.pdf deck | Python; pdfplumber; LibreOffice for EMF images |
| `md2pdf.py` | Markdown → PDF that keeps Chinese/Japanese/Korean text intact | Google Chrome |
| `md2docx.js` | Markdown → Word, compact or normal layout | Node.js + `npm install` |
| `render_check.py` | real page count and page images | LibreOffice + pdfplumber |

Commands, options and platform notes: [docs/scripts.md](docs/scripts.md).

---

## Learning language

Submissions are always in English. Explanations, study cards and walkthroughs come in your **learning language**:

- Claude Code: line 4 of `CLAUDE.md`, **Learning language: English** → change it to yours.
- Chat AIs: the line "My learning language is English" in `chat-instructions.txt`.

With a language other than English you get the bilingual teaching form: body in your language, English terms on first use, each section's key sentence in both languages, and one English sentence per concept that you can say in class.

---

## FAQ

**Do I need RapidMiner?** No. The skills handle SAS, Python and AI-only assignments too. RapidMiner just gets extra support because most assignments used it.

**Will it write my assignment for me?** It will run the analysis and draft the documents, and it stops for your decision on the approach. Follow your course's AI policy, and read the explainer: the whole point is that you can defend every number.

**Which AI works best?** Claude Code was the tested setup and runs the scripts itself. Chat apps work for planning, writing and explaining; you run the tools on your laptop and paste results back.

**Windows?** The skills and `md2docx.js` work anywhere. `md2pdf.py` and `rapidminer.py` (run/check/gui) use macOS paths; [scripts.md](docs/scripts.md) says what to edit.

**Can I change the rules?** Yes. Edit `CLAUDE.md` for project-wide rules, or the SKILL.md files. Keep the `description` line in quotes.

**Where do the examples come from?** Real assignments from the course (team workshops, homework, a midterm), with people's names removed. Each rule keeps the case that produced it.

**The AI isn't using the skill.** Name it: "Use aba-assignment." In tools without skill support, make sure the files are uploaded and the instruction block is pasted.

---

## What's been tested

- **Claude Code on macOS, end to end**: install from this repo layout, a full self-test assignment (Google Trends retail forecast with a CRISP-DM framework, options memo, basis table, two-season backtest, RapidMiner k-Means with three seeds, a 96-item check script, submission, explainer, process walkthrough). All scripts ran, including RapidMiner on Altair AI Studio 2026.0.5.
- **Claude app, ChatGPT, Gemini, Codex and others**: setup steps follow each vendor's current documentation but haven't been run by the author. If a step doesn't match what you see, open an issue.

## License

[MIT](LICENSE). Use it, change it, share it.
