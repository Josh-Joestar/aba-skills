# Generative AI for text analysis (the TW8 method)

Applies when the brief asks for ChatGPT, Gemini, Claude or similar tools to read open-ended answers, reviews or posts, extract themes and sentiment, and assess reliability.

Session 10 Slide 19 (and its speaker notes) sets four requirements:

1. state the analysis method;
2. keep the method transparent;
3. support findings with evidence;
4. validate the results.

Every step below serves one or more of them. The worked example is TW8, which kept its prompts, a run log, a batch-check script, an analysis script, a question-6 comparison script and a GPT rerun script.

## Workflow

| Step | What to do | Why | TW8 example |
|---|---|---|---|
| 1 Fix the theme table first | start from the survey's rating items, then add topics that appear in ≥ 3% of a sample. Each theme has a definition, includes and excludes, plus a set of decision rules | themes don't overlap, so tools and people can be compared row by row; themes tied to rating items let text and scores check each other | 9 + 6 = 15 themes and 25 rules, drafted on a 200-response sample, finalized by the team as codebook v1 |
| 2 Reserve the human-coded rows | rows to be hand-coded for question 6 must never serve as examples in the theme table | otherwise the AI has seen the answers when compared with the human coders | the drafting prompt lists 20 IDs to exclude |
| 3 Show the AI only the text | build a file with only the ID and the open-ended answers | labels can't be swayed by scores, so "text contradicts score" later means something | a text-only input file, 6 columns |
| 4 Write shared rules | the first message of every new chat: state the method, confirm coverage, give evidence, use only the file, fixed output columns | covers the four requirements; fixed columns allow script checks | 5 Common Rules |
| 5 Label in batches | 100 responses per batch, output a fixed 8-column CSV | large files get partly processed without notice (Session 10 notes) | 16 batches |
| 6 Check every batch | each ID exactly once, legal values, theme names from the table, quotes appearing verbatim in the source | catches dropped rows, invented quotes and made-up themes | a batch-check script with 11 checks; Gemini's first version failed the verbatim-quote check |
| 7 Count with code | join labels back to the source by ID and group, count and compute NPS in code; numbers the AI computed itself are only for comparison | LLMs read text well and count badly | Claude's 17 statistics, recomputed by us: 17/17 match |
| 8 Seal the human labels | don't open the AI's labels for those rows until hand-coding is finished; the script refuses to compare until coding is complete | keeps people from being led by the AI | the comparison script stops when labels are missing |
| 9 Rerun across tools | the same prompt, byte for byte, given to other tools or rerun in the same tool | separates "is the method stable" from "this tool's preferences" | GPT-6 ran twice, Gemini once plus a self-check; six label sets compared pairwise |
| 10 Report reliability per label layer | report agreement and κ separately per layer: theme mentioned, theme polarity, main theme, overall sentiment | layers differ hugely in stability; pooling them misleads | theme mentioned 98.5–100%; overall sentiment 55–96% |

## Judgments and wording

- **When most overall sentiment is Mixed** (77.9% in TW8), don't rank priorities by overall sentiment; use theme-level polarity. Report the evidence that the Mixed share rises with the number of questions answered: 30% when one question was answered, 86% when all five were.
- **Human–human agreement is the ceiling.** With no gold standard, when the AI agrees with each person more than the two people agree with each other (main theme 60–65% vs 38%), the AI is at least as good as one more human reader.
- **Report κ alongside agreement.** When both sides favor the same category, chance agreement is high: Claude and GPT agreed on overall sentiment 91% of the time, but κ was only 0.75.
- **"Text contradicts score" uses only the purely positive and purely negative levels,** and is flagged as the least stable label; read those cases by hand before any follow-up call.
- **Follow-up messages are prompts too.** One self-check request to Gemini changed 83 labels. Save every follow-up message verbatim; for any not saved, say so in the appendix.
- **Model names and dates need a screenshot or interface evidence.** A name the model reports about itself is written "as reported in the chat".
- **Compare with the lexicon method.** In Session 10 Slide 15's speaker notes, the lexicon method correlates about 0.39 with NPS; our LLM response-by-response scores had a Pearson correlation of 0.60 with the recommend score. (TW9 measured the RapidMiner lexicon route on the same data: r = 0.256.)

## What the appendix holds

The brief requires "keep every prompt". The appendix lists, in order:

1. tool, model, date;
2. the full text of every prompt, including wrapper instructions and continuation messages;
3. the result of each prompt;
4. a number reconciliation table: Excel, AI and Python columns;
5. reliability tables: human vs AI, AI vs AI;
6. a "how far can the VP trust this" table.

Example: TW8 deck appendix A1–C3.
