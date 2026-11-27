# Use with Claude Code

Claude Code is the setup these skills were built and tested in. It loads the skills automatically, reads `CLAUDE.md` every turn, and runs the helper scripts itself, so every feature works.

## 1. Get the files

Either clone the repo:

```bash
git clone https://github.com/Josh-Joestar/aba-skills.git
```

or download [aba-skills.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-skills.zip) and unzip it.

## 2. Install into your course folder

Pick one folder for the whole course (your "project folder"). Everything below happens inside it.

```bash
cd "<your ABA project folder>"
mkdir -p .claude/skills .claude/scripts
cp -R <path-to>/aba-skills/skills/* .claude/skills/
cp <path-to>/aba-skills/scripts/* .claude/scripts/
cp -n <path-to>/aba-skills/templates/CLAUDE.md ./CLAUDE.md
```

| What | Where it goes | Why |
|---|---|---|
| `skills/aba-assignment/`, `skills/aba-learn/` | `<project>/.claude/skills/` (this project only) or `~/.claude/skills/` (every project) | Claude Code loads skills from either place |
| `scripts/*` | always `<project>/.claude/scripts/` | the skills call them as `.claude/scripts/...` from the project root |
| `templates/CLAUDE.md` | `<project>/CLAUDE.md` | standing rules the skills refer to (`CLAUDE.md` §1–§10) |

`cp -n` will not overwrite an existing `CLAUDE.md`; if you already have one, paste the template's content into it. Folders starting with a dot are hidden in Finder: press **Cmd + Shift + .** to show them.

## 3. Set your learning language

Open `CLAUDE.md` and change line 4, **Learning language: English**, to the language you want explanations in (for example Hindi, Indonesian or Chinese). Submissions stay in English either way.

## 4. Install what the scripts need

| If you want to… | Run once |
|---|---|
| use any Python helper | `pip install -r .claude/scripts/requirements.txt` (pandas, pdfplumber) |
| build Word files from Markdown | `cd .claude/scripts && npm install` (needs Node.js) |
| run RapidMiner from the command line | install Altair AI Studio in `/Applications` (macOS) |
| turn Markdown into PDF | have Google Chrome installed |
| check page counts of Word files | install LibreOffice |

Details for each script: [scripts.md](scripts.md).

## 5. Check it works

Start a **new** Claude Code session in the project folder (skills load at session start), then:

```bash
python3 .claude/scripts/rapidminer.py check
```

`PASS smoke test passed` means RapidMiner runs from the command line. Then type `/aba-assignment` or `/aba-learn` to see the skills respond.

## 6. Use it

Just talk. Claude picks the skill from what you say:

- "Here's the TW brief and the data. Do the assignment." → aba-assignment: checklist, then options memo, then it waits for your pick.
- "As recommended." → it builds the basis table, runs the analysis, writes the check script, the submission and the explainer.
- "I don't get the lift chart on slide 3." → aba-learn explains it down to one bar.
- "I'm presenting slides 5–6 tomorrow." → script, per-slide numbers, likely questions, cue card.

## Folder layout it creates

The skills create these as you go (full list in `CLAUDE.md` §6):

```
00_Source/Lecture/    lecture decks (read-only)
01_Learn/             everything that teaches you: preview cards, explanations, manuals
02_Work/<task>/       one folder per assignment: raw data, options memo, scripts, submission
Reference/            course_framework.md, grows with each lecture you preview
```
