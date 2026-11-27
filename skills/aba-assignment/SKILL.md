---
name: aba-assignment
description: "Runs an ABA assignment (TW team workshop, HA individual homework, midterm/final project) end to end. Parses the brief and every file it points to into a deliverable checklist; delivers an options memo before touching data: business research with linked sources, 3–5 data-processing options each with a business lens, a selection rule written before results, and if-then strategy hypotheses for the user to choose. Then a basis table, numbers taken only from RapidMiner/SAS exports, RapidMiner processes run write → lint → run → explain → hand off, check scripts, a strategy section marking each hypothesis held or overturned, the submission plus explainer, and a numbered intermediate-data pack. Also GenAI text analysis and reviewing teammates' versions. Use whenever the user shares a brief or data file or says do the assignment / write the report / make the deliverables / options memo / research / strategy / RapidMiner process / merge teammates' versions, even without naming the skill."
---

# ABA assignments

**Roles:** the submission is written as Analyst; the options memo and the explainer as Tutor (`CLAUDE.md` §1, §5). Keep the two styles apart.

**Output language** (`CLAUDE.md` §9):

| Output | Language |
|---|---|
| Submission: report, slides, selection file, speaker notes | English |
| Options memo | your learning language; a one-page English version when teammates need it |
| Explainer | individual work: teaching form in your learning language; team work: English `_Explained` plus `_Explained_bilingual` translation (not needed when your learning language is English) |
| Messages to teammates or the professor, version-comparison tables | English, draft only |
| Intermediate-data pack and its read-me | file names may be in your learning language (only you read it) |
| Code comments | bilingual, learning language + English (English only when the two are the same) |

**Where things go:**
- Data, scripts, options memo, submission, explainer: `02_Work/<task>/` (TWn, HAn, Midterm).
- Explanations, process walkthroughs, manuals and scripts that only the user reads belong to `aba-learn`, in `01_Learn/<task>/`.

**Before starting:** find out which file is the current version. TW5 had three sets at once (`submission_merged`, `submission_final`, `<teammate>_final`); in the midterm project, one file was older than the user's last edit. Check, in order:
1. the assignment table in the project `README.md`, if there is one;
2. what is already in `02_Work/<task>/`;
3. whether memory has a record of this assignment.

**New assignment:** create `02_Work/<task>/`, copy the raw data in as `*_RAW.csv` or `*_RAW.xlsx`, and never modify it again. Follow the task-folder structure in `CLAUDE.md` §6.

## Workflow

```
[ ] 1. Parse the brief: two-way mapping table; read every file the brief cites
[ ] 2. Options memo: business research + 3–5 data-processing options + selection rule + strategy hypotheses → wait for the user's choice
[ ] 3. Build the _basis.json basis table and reconcile it
[ ] 4. Fix where numbers come from; RapidMiner processes go write → lint → run → explain → hand off
[ ] 5. Analysis: run the chosen option and the comparison options with the same tool and settings
[ ] 6. Strategy: check each hypothesis from the options memo
[ ] 7. Check script: recompute every number, assert key wording
[ ] 8. Delivery: set the word budget → write → layout check → intermediate-data pack → send to the user
[ ] 9. Explanations and presentation → aba-learn
[ ] 10. Teammate collaboration (when teammates have versions)
```

Step 2 is the only point where the user must decide before work starts. When the user says time is short, compress the memo to one page (recommended option + runner-up + decisions needed); everything else runs as usual.

---

## 1 · Parse the brief

> **The brief's Parts and its Deliverables list do not map one to one.**
> TW1: Instructions Part 2 asked three diagnostic questions, but there were only 6 Deliverables, and **the Segment Snapshot had no matching item**; it was nearly dropped.

Build one table in which every question in the brief has a home. Where none exists, mark it explicitly "goes into Deliverable N".

| Brief text | Deliverable | Method requirements | Parameter source | Grading item |
|---|---|---|---|---|
| copy each item verbatim | D1…Dn | sampling, split ratio, random seed, time window, K range, required tool | given by the brief / chosen by us + one-line reason | which grading row, how many points |

**Read the files the brief cites.** Method requirements are not always in the brief itself. TW3's brief only required the same split ratio and seed for all four models and told SAS users to follow the SAS case manual; stratified sampling was on p.52 of that manual. Of the four streams, A used stratification while B and D (ours) used simple random sampling; a classmate pointed it out.

**Label parameter sources.** In TW5 the 50% minimum confidence was the brief's default; the 1.5% minimum support was our pick from the brief's four levels. The document did not say so, and the user had to ask whether the professor gave those two numbers.

**Read the grading on its own.** HA2's grading says "realized profit close to what was expected", so the predictions had to be calibrated and a conservative range reported. TW8's says "own your content with device free presentation", so a cue card was needed. The grading decides where extra effort goes.

**In team work, align settings first.** When the brief requires comparable results (TW3: "compare 4 model outcomes objectively"), confirm everyone's split ratio, random seed and sampling method before anyone starts.

**Keep what the professor praised.** In both HA1 and TW3 the user reminded: "keep what the professor praised before". Before revising, list those items; leave them untouched.

## 2 · Options memo (before touching data)

After parsing, write `02_Work/<task>/<task>_OptionsMemo.md/pdf` in your learning language. The template, research rules, option cards, comparison table and examples are in **`references/options_memo.md`**; read it before writing.

| Section | Content |
|---|---|
| 1 Conclusion first | recommended option, runner-up, decisions for the user |
| 2 Business research | industry benchmarks, the decision maker's situation, method conventions; every item linked; external numbers never enter a calculation. Also a CoNVO alignment table: what each wording in the brief constrains |
| 3 Data-processing options | 3–5, each a business lens, one of them a baseline; option cards + comparison table |
| 4 Selection rule | write down how to choose before running anything |
| 5 Strategy hypotheses | for each option, "if the result is X, recommend Y, measured by KPI Z" |
| 6 Decisions for the user | numbered, each with a recommendation and a reason |

**Why the memo comes first:**
- TW7's four input options were only listed halfway through; HA2's strategy was settled only at the end.
- TW8 first handed the user "three prompt approaches" to choose from; everything after went through once, with no rework.

When the user replies "as recommended" or changes something, go to step 3.

## 3 · Basis table

Build `_basis.json` and reconcile it **before touching any number**. Format, rules and an example in `CLAUDE.md` §2. Compute the basis table from RAW in code; never fill it in by hand.

## 4 · Where numbers come from

Numbers the brief wants done in RapidMiner / SAS, or backed by screenshots, must be checkable by the professor from a screenshot or an export file.

| Rule | What happened |
|---|---|
| Such numbers come only from that tool's exports. Python is only for rehearsal and checking | Midterm: B3 used Python and C1 used SAS, so one report contained two different linear models. TW7: teammates asked to drop the Python-computed stability and redo it in RapidMiner with different seeds |
| One metric, one tool, one model | Midterm, as above |
| Use the exact value from the export, not the rounded number on screen | Midterm: the RMSE from the exact ASE 58,509,304 differed from the RMSE from the on-screen 59M |
| Check every export's row count against the tool's total; if they differ, find out why first | TW6: the rule table exported only 905 rows; the Min. Criterion slider had hidden the first 218; it should have been 1,123 |
| Screenshots and report numbers come from the same process: take the model and data you screenshot from the step that produces the report numbers | TW7: the user added another K=6 in the GUI; the Visualizer showed 48/38 while the report said 47/39 |
| Operators with randomness get a local seed, and the seed is stated; rerun with 2–3 seeds and report the range | TW7: three seeds moved 2–14 customers between segments |
| Label every screenshot with its partition (training / validation / test) | HA1: the confusion matrix in SAS Model Comparison was training data; the Fit Statistic bar chart was validation |
| Count from the data or the screenshot, never from memory | TW3: the variable count was wrong; the user pointed out it was 15 |

**How:** write a number-extraction script that reads the exports and produces `numbers.json`; the report and slides take numbers only from that json. Keep one such script per assignment.

### RapidMiner: write → lint → run → explain → hand off

Details, naming conventions, known traps and verified examples are in **`references/rapidminer.md`**; read it before writing a process.

| Step | Command | Output |
|---|---|---|
| Write | `rm.read_csv / rm.op / rm.wire / rm.write_csv / rm.wrap` (`.claude/scripts/rapidminer.py`) | `02_Work/<task>/rm/<task>_<nn>_<purpose>.rmp` |
| Lint | `rapidminer.py lint <process>` | PASS / FAIL |
| Run | `rapidminer.py run <process> --work <dir without spaces> --expect <outputs>` | log + exported CSVs; success needs all three: exit code 0, a success line in the log, the files written this run |
| Explain | `rapidminer.py explain <process> --out <skeleton.md>`, then add the trunk and the "why" | `01_Learn/<task>/<process>_ProcessWalkthrough.pdf`: body 1–2 pages, step table as appendix |
| Hand off | `rapidminer.py gui <process> <task>` | Local Repository/<task>/; the user double-clicks it in the Repository panel |

**Why there is an explain step:** given only an .rmp, the user does not know what each step does, and both screenshots and Q&A stall. `explain` reads the execution order, key parameters, wiring tree and output locations from the process file, so nothing is miscopied; we add the "why" from the options memo.

## 5 · Analysis

- Every number carries a basis label; cross-basis comparisons never appear.
- Display values stay separate from computed values (`CLAUDE.md` §3).
- **Turn judgment calls into tests:** not "it looks too big", but find the data's own regularity and see who breaks it. TW1: revenue and user count had r = 0.9996 and pricing held at about $50.80 per user per month; the records breaking this were bad records, not big customers.
- **A constant is a sentinel:** when a field's outliers are all the same number, it is a "no data" placeholder; treat it as missing.
- **Before imputing, look at the shape of the feature's relation to the target:** when it is non-monotonic, "0" may be the high-risk end rather than a neutral value.
- **Compute the baseline yourself:** in HA1, SAS reported 91.40% accuracy against a null-model baseline of 90.02%, only 1.38 points higher. The tool does not show this comparison on its own.
- **Select on the training period only:** TW5 step 6 asked us to mine rules on invoices before September 1, then check whether the top 5 rules held from September to December. The teammate version picked the top 5 on the whole year, and the conclusion moved from "2 rules fell below 50% confidence" to "all stable".
- **Check assumptions before testing:** TW5's z test assumed independent invoices, but the same store reorders (638 invoices from 317 customers), so z was inflated; in the end we reported only the size of the drop.
- **Never invent specific numbers or stories in a submission:** HA1 invented "customers with IDs between 4,412 and 4,589 do not board" and told a story around it; the user said "you're hallucinating now". Examples come only from records that exist in the data.

### Classification and scoring models (HA2)

- **The cutoff comes from cost and margin,** not the software's default 0.5: break-even probability = cost per contact ÷ profit per responder ($3 ÷ $40 = 7.5%). The ex-post best cutoff is reference only, because it was picked after seeing the validation set.
- **When accuracy misleads, show the arithmetic:** contacting nobody already scores 90.3% accuracy. Say that the two kinds of error cost different amounts.
- **When grading rewards "actual close to predicted", calibrate:** compare predicted responders with actual responders on validation (45.2 vs 42), and report a conservative basis as well (validation response rate by score band: $4,478 against $5,277).
- **Convert a lead into "how many responders":** $43 is about one responder, within noise; say so plainly.
- **Linear regression cannot model a 0/1 target:** it predicts negative probabilities (94 of 600 validation customers in HA2).

### Running the options in the memo (as in TW7)

Run the chosen option together with the comparison options:

1. **Same tool, same settings, run together.** TW7: four inputs × K = 3–8, all batch-run in RapidMiner from one script.
2. **Fill the memo's comparison table with real numbers.** Same metrics in every column, plus "usable for the business", "verdict (drop / baseline / recommended)" and "lesson from dropping". TW7's four-strategy comparison had exactly this table in its §5.
3. **Choose by the rule in memo §4.** When the rule's pick differs from the final recommendation, write both and explain why.
4. **Write the recommendation as a judgment, and say when the runner-up would be better:** "if the team weighs the metric more, choose S2 K=5". The user and the teammates decide.
5. **The comparison metrics come from the same tool too.**
6. **The report carries a "tried and dropped" table,** one line per option saying which number sank it. In the presentation, "why not the other options" is answered from this table (`aba-learn` C1).
7. **In team work each person runs one option;** we rerun each person's version in the tool (§10).

### Special case: generative-AI text analysis

When the brief has ChatGPT, Gemini or Claude read comments to extract themes and sentiment, follow **`references/genai_text.md`**:
- fix the theme table first; show the AI only the text;
- label in batches and check each batch;
- count with code;
- seal the human labels before comparing;
- rerun across tools and report reliability per label layer.

## 6 · Strategy

After the analysis, go back to the strategy hypotheses in memo §5, mark each **held / overturned / partly held**, then write the strategy.

| What | How | Example |
|---|---|---|
| Ranked recommendations | rank by association with the target metric, not by frequency. One line of action and one line of evidence each | TW8: fix delays over 30 minutes first (NPS −83.1 vs +22.1), then staff attitude, then Wi-Fi |
| Overturned hypotheses | say what we expected and what the data said | TW8: we expected price to be the top priority; it drew the most complaints but ranked fourth in impact |
| Positioning or one-line claim | when the brief asks for one; state the conditions under which it holds | TW8: "Holds only if trains run within 30 minutes of schedule and the Wi-Fi works" |
| Next steps | lower-priority items, and the new data they would need | TW8: group fares and advance-purchase prices went under "next steps" |
| What would change our mind | one or two observable signals | HA2: the model's lead over the segment rule on validation falls below one responder |

Correlation is not causation: inferences use "may", and judgments are marked as judgments (`CLAUDE.md` §4).

## 7 · Check scripts

Every submission has a check script: it recomputes every number in the report from RAW and the exports and asserts key wording. Hand in only when everything passes. Examples:
- TW7: one check for the report and slides, 21 items;
- HA2: 27 items, including assertions on pyramid writing;
- TW8: separate checks for the deck and for the learning documents.

**Every claim maps to a number.** Teammates caught all of these:

| Don't write | Write instead | When |
|---|---|---|
| two methods agree | for the two focal products with a rule, KNN's closest neighbor is the product the rule recommends | TW6 |
| the same conclusion | both sides' numbers: descriptive check 0/5 rules below 50%, strict check 2/5 | TW5 |
| moves with the season | each period's own number; if the evidence is weak, leave it out | TW5 |
| most likely / root cause | may reflect / also count different things | TW5 |
| −2.30 NPS points | −2.30 on the 0–10 recommend score (the coefficient's unit is the recommend score, not NPS) | TW8 |
| passes only at 1.0% (read off a 0.5-point grid) | passes only below 1.5%: 1.5% fails, and 1.25% also passes. Test a point between grid steps before naming a threshold | TW10 |

**A check script shares its author's model.** It catches arithmetic errors. It cannot catch a cost the author never thought of. In TW10 the numpy replay used the same economics as the build, so it passed 74/74, yet retained members brought in revenue with no points cost and no $10 operating cost. A classmate's AI review found it, and the most-likely NPV moved from −$3.87M to −$5.76M.

So for any financial model, write a unit-economics grid before the check script:
- rows: every population that earns revenue (active, retained, new);
- columns: every cost line (points, operating cost, acquisition);
- each cell either holds a formula or names the source that justifies zero.

## 8 · Delivery

**Set the word budget before writing.** Match the teammates' length when they have a version; otherwise follow the brief's page count. TW5's memo draft was 845 words against the teammate's 534; the final was 551.

**When teammates have a file, edit their file.** Copy its structure, layout and tone; change only what must change, and list the changes in a table. In TW5 the user called the rebuilt deck "too AI-like"; we switched to minimal edits on the teammate's pptx.

**Format:**
- Follow the brief or the teammates' layout (TW5–TW7 used a teammate's ReportLab PDF layout).
- When writing from scratch: English-only Word via `md2docx.js` (submission `compact`, explainer `normal`); anything containing CJK text (Chinese, Japanese, Korean) via `md2pdf.py`.
- Slides come from a python-pptx script with its own check script; run the pptx skill's `validate.py` (when that skill is installed).

**Style: pyramid at every level.**
- Titles are conclusions; each section's first sentence is that section's conclusion plus the key number; then the exhibit and two or three sentences of evidence; method last or in the appendix.
- Bold only key numbers and audience names.
- No "It's worth noting / Importantly / In summary", no em-dash asides, no adjectives that carry no information (`CLAUDE.md` §1 Analyst bans).
- Text in your learning language must read as native writing, not as translation: in Chinese, a word-for-word "hurts NPS the most" should become the idiomatic "pulls NPS down the most".

**Keep exactly one SUBMIT.** On every revision, move the old version into `_archive_safe_to_delete/<task>/` at once. HA1's translated version once existed in 9 copies (v1–v8 plus final), and "final" was not the latest.

**Two versions:**

| | SUBMIT | Explainer |
|---|---|---|
| Location | `02_Work/<task>/` | `02_Work/<task>/` |
| Language | English | individual: teaching form in your learning language; team: English `_Explained` + `_Explained_bilingual` translation (`CLAUDE.md` §5) |
| Structure | strictly by Deliverable number | in order of understanding; section 0 gives the conclusion first, with a conclusion → evidence → page table |
| Content | conclusion + evidence + judgment | plus why we chose it, options rejected, the mechanism |

**Team translation version:** generate the English and the `_bilingual` files from one source in one script; each English paragraph is followed by its translation into your learning language, one to one; the check script asserts both carry the same numbers.

```bash
cd "<your ABA project folder>"
node .claude/scripts/md2docx.js "02_Work/TWn/<task>_SUBMIT.md" "02_Work/TWn/<task>_SUBMIT.docx" compact "Title"
python3 .claude/scripts/render_check.py "02_Work/TWn/<task>_SUBMIT.docx" "02_Work/TWn/_render"
node .claude/scripts/md2docx.js "02_Work/TWn/<task>_Explained.md" "02_Work/TWn/<task>_Explained.docx" normal "Title"     # team: English explainer
python3 .claude/scripts/md2pdf.py "02_Work/TWn/<task>_Explained_bilingual.md" "02_Work/TWn/<task>_Explained_bilingual.pdf" "Title"   # team: translation; individual: <task>_Explained.md → .pdf
```

After any Word output, run `render_check.py` and open the PNGs with Read. Check CJK PDFs with `qlmanage -t -s 1500 -o <dir> <file.pdf>` (macOS); for inner pages, split single pages out with pypdf first. Never estimate page counts.

**Intermediate-data pack.** After the analysis, export every intermediate table from the raw data to the slides, numbered in processing order, into `<task>_intermediate_data/` on the Desktop, with `00_README_what_each_file_does.txt`. File names say what the step does and which slide it feeds, e.g. `08_Q3_NPS_by_delay_minutes_without_AI_slide3_right_table.csv`.

Write UTF-8-sig so Excel opens the files without garbled text. Generate the pack with a script that asserts the key numbers match the slides.

Why: the user must be able to filter in Excel and see how each number comes about. Before the TW8 presentation, when the user was stuck on the data hierarchy, this pack is what got them through.

**Send to the user:** script-built PDF, Word, PPT and Excel files are invisible in the Claude desktop app; send them with SendUserFile as soon as they are generated, with absolute paths. In TW5 the user thought the files "had been overwritten by two md files".

**Final package:**
- One folder holding numbered copies (01, 02, …) of the files to hand in.
- A one-page README: file → content → which Deliverable. Generated by script, asserting page counts and titles.
- When the brief says "submit N files" only, include no README (HA2).
- Revise only the source files, regenerate the package, and confirm with cmp that the copies match the sources.
- Build the package with a script (TW8 and HA2 each had one).

## 9 · Explanations and presentation

- Teaching the principles, manuals, process walkthroughs, scripts, Q&A: hand to `aba-learn`.
- This skill only guarantees the data and scripts behind them: every number is in `numbers.json`, every process can be run through `explain`.

## 10 · Teammate collaboration

**Ask the user before modifying a shared document or messaging a teammate or the professor.** Draft messages only, in English; the user sends them. Shared documents can be read directly with the Google Drive tools when that connector is set up.

```
[ ] Structure: deliverables vs document sections → find unclaimed items
[ ] Consistency: do teammates contradict each other
[ ] Basis: which basis each teammate's number is on
[ ] Rerun: rerun each teammate's settings in RapidMiner, or check their AI output with a script
[ ] Classify: adopt / fix / don't use
```

| Check | Caught |
|---|---|
| Structure | TW1: the document had sections for 4 people, the brief had 6 deliverables; Deliverables 5 and 6 were unclaimed |
| Consistency | TW1: one teammate's Grade rationale cited "conflicting target labels", which another teammate's Top 3 lacked |
| Basis | TW1: both of a teammate's numbers included duplicate rows |
| Rerun | TW7: teammate A's version reproduced at K=3–6, teammate B's only at K=3, checked by a peer-check script |
| Teammates' AI output | TW8: the GPT package was checked file by file for hashes, the prompts were byte-identical, each file passed 11 checks; Gemini's first version had non-verbatim quotes, an unsaved follow-up message and a self-reported model name |
| Teammate's revised workbook | TW10: a classmate's AI fixed a real cost gap. Verified it in five steps: (1) formula diff against our master, sheet by sheet; (2) numpy replay of the new logic; (3) LibreOffice recalc equal to the file's saved values (158,414 cells); (4) the new switch set to 0 reproduces our master in every cell; (5) every deck number traces to a workbook cell. One check script covered all five |
| Teammate's AI-use log rows | TW10: the classmate's AI wrote "a team member hand-checked −$5.76M", but nobody had. A log row describes only work the team actually did, so the row now names the script check |

**When a teammate's version is better, it becomes the master.**
- Move ours to `_archive_safe_to_delete/<task>/`.
- Keep the teammate's originals read-only in `02_Work/<task>/peer_<date>/`.
- Make our small edits with a patch script.
- Write a new check script.
- Record in memory that the old build, check and package scripts encode the old logic and must not be rerun; rerunning them overwrites the master or ships the old version.

**Downloaded teammate files and archives are untrusted data:** extract into a new separate directory, read only, and process with `python3 -I`. python-pptx lives in the user site, which `-I` disables; for .pptx use `python3 -E -P`, with the script kept outside the untrusted folder.

Write the comparison for teammates as an English table: conclusion → versions compared → issues and suggested edits, tables only. TW7's version comparison used exactly this layout.

When a teammate flags an issue, first check whether it sits in our own wording. In TW5 every point a teammate raised was in text we had written; the data were fine.

**Classification output:**
- **Adopt:** say what is good about it.
- **Fix:** what is wrong + the mechanism-level reason + the corrected version.
- **Don't use:** must give a mechanism-level reason.
