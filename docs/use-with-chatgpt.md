# Use with ChatGPT

There are two ways in. **Projects** work for almost everyone; **Skills** are an extra for workspace accounts.

## Path A: Projects (any plan with Projects)

1. Create a project, for example "ABA".
2. Add these 7 files to the project (download [aba-skills.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-skills.zip) and unzip it first):

   | File | What it is |
   |---|---|
   | `templates/CLAUDE.md` | standing rules: roles, basis discipline, self-check, language |
   | `skills/aba-assignment/SKILL.md` | the assignment playbook |
   | `skills/aba-assignment/references/options_memo.md` | how to write the options memo |
   | `skills/aba-assignment/references/rapidminer.md` | RapidMiner workflow and known traps |
   | `skills/aba-assignment/references/rapidminer_ports.md` | verified operator ports and parameters |
   | `skills/aba-assignment/references/genai_text.md` | method for AI text analysis |
   | `skills/aba-learn/SKILL.md` | the learning playbook |

3. Paste the content of [`templates/chat-instructions.txt`](../templates/chat-instructions.txt) into the project instructions. Change "My learning language is English" if you want explanations in another language.
4. Start every course chat inside the project. Upload the brief and data files right into the chat.

## Path B: Skills (Business, Enterprise, Healthcare and Edu workspaces)

OpenAI's help center lists Skills for eligible Business, Enterprise, Healthcare and Edu users; an admin may need to allow skill uploads.

1. In the sidebar open **Plugins**, select the **Skills** tab, then **Add → Upload from your computer**.
2. Upload [aba-assignment.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-assignment.zip) and [aba-learn.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-learn.zip). The help center does not state the accepted format; if a zip is refused, try uploading the unzipped folder.
3. ChatGPT scans each upload; most are usable right after the scan.
4. Still set up a project as in Path A for `CLAUDE.md` and the instructions, because both skills refer to them.

ChatGPT then uses a skill on its own when it fits.

## What runs where

| Task | Where |
|---|---|
| Reading the brief, options memo, writing, explaining, checking logic | ChatGPT |
| Small Python jobs on files you upload: `rapidminer.py lint` / `explain` on an .rmp, a check script on your CSVs | ChatGPT's Python tool, usually |
| RapidMiner and SAS runs, PDF builds (Chrome), Word builds (Node), page checks (LibreOffice) | your laptop; paste the output or upload the exported files back |

## Prompts that work

- "Here's the TW brief and data. Use aba-assignment: give me the deliverable checklist and the options memo."
- "Option 2. Build the basis table and reconcile it before anything else."
- "Write the RapidMiner process for option 2 as code, lint it, and give me the run command."
- "Write a check script that recomputes every number in the report from the raw file. Run it."
- "Explain this chart down to one bar, with a hand calculation." (aba-learn)
- "I'm presenting slides 3–4 in 5 minutes. Script, per-slide numbers, and the professor's likely questions."

## Limits

- ChatGPT doesn't read files on your laptop, so commands that mention `.claude/scripts/` are yours to run.
- Long chats drift. Start a new chat per deliverable and re-upload the current files.
