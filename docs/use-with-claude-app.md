# Use with the Claude app (claude.ai, desktop, mobile)

The Claude app accepts uploaded skills. It cannot run the helper scripts on your laptop, so RapidMiner runs and PDF/Word builds happen on your side; everything else works in the chat.

## 1. Turn on code execution

Skills need code execution. Open **Settings → Capabilities** and switch on code execution / file creation (the label has changed over time; it is the setting that lets Claude create and edit files).

## 2. Upload the two skills

1. Download [aba-assignment.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-assignment.zip) and [aba-learn.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-learn.zip). Do not unzip them.
2. Go to **Customize → Skills**, add a skill, and upload each zip.
3. Turn both skills on.

If the upload is rejected because the description is too long (one Claude help page lists a 200-character limit, another lists 1,024), upload the short versions instead: [aba-assignment-short.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-assignment-short.zip) and [aba-learn-short.zip](https://github.com/Josh-Joestar/aba-skills/releases/latest/download/aba-learn-short.zip). They are identical except for a shorter description.

Each zip has the skill folder at the top level (`aba-assignment/SKILL.md`), which is what the app expects.

## 3. Add the standing rules

Both skills refer to `CLAUDE.md` for the shared rules. Create a **Project** for the course and:

- add [`templates/CLAUDE.md`](../templates/CLAUDE.md) to the project's knowledge,
- paste [`templates/chat-instructions.txt`](../templates/chat-instructions.txt) into the project instructions, and change "My learning language is English" if you want another language.

Start every course chat inside that project.

## 4. Use it

Upload the brief and data into the chat and say what you need: "Do the assignment", "explain this chart", "prep me for presenting slide 3". If the skill doesn't kick in, name it: "Use aba-assignment."
