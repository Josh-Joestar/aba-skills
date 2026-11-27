# RapidMiner processes: write → lint → run → explain → hand off

These skills were built on **Altair AI Studio (RapidMiner) 2026.0.5 on Apple Silicon**. The tool is `.claude/scripts/rapidminer.py`; it works from the command line and via `import`, with usage at the top of the file. Before starting, run `python3 .claude/scripts/rapidminer.py check` to confirm the software works.

**Why processes are written in code instead of dragged together in the GUI:**
- A coded process can batch-run several options (TW7: 4 inputs × K = 3–8).
- Every result is written to CSV and read by a script, never copied off the screen.
- A process dragged together in the GUI cannot prove that the report's numbers came from it.

It still goes into the GUI at the end, so the user can open it, take screenshots and reproduce it.

## Contents

1. The five steps
2. Write: naming and structure conventions
3. Run: the three signs of success
4. Explain: the process walkthrough
5. Hand off: Local Repository
6. Known traps
7. Verified examples

## 1 · The five steps

| Step | Command or function | Output | Why |
|---|---|---|---|
| Write | `rm.read_csv / rm.op / rm.wire / rm.to_result / rm.write_csv / rm.wrap` | `02_Work/<task>/rm/<task>_<nn>_<purpose>.rmp` | copy operator class names, parameter keys and port names from processes that already ran (§7), never from memory |
| Lint | `rapidminer.py lint <process>` | PASS / FAIL plus a list of problems | checks the XML, duplicate operator names, wiring and read/write paths, and flags class names never seen in a verified process. A misspelled class name otherwise fails only when the batch run reaches that step |
| Run | `rapidminer.py run <process> --work <dir without spaces> --expect <output file>`, or `rm.run(...)` | log + exported CSVs | the batch script builds its command with eval, so a path with spaces gets split; copy to a directory without spaces and run there |
| Explain | `rapidminer.py explain <process> --out <skeleton.md>`, then fill it in | `01_Learn/<task>/<process>_ProcessWalkthrough.md/pdf` (body 1–2 pages + step-table appendix) | given an .rmp, the user must know what each step does, why, and where to look after the run; otherwise screenshots and Q&A stall |
| Hand off | `rapidminer.py gui <process> <task>` | the process inside Local Repository/<task>/ | the software has no registered .rmp file type, so `open` cannot launch it; it has to go into the repository and be double-clicked in the Repository panel |

**Tell the user to open it in the GUI only after everything has run and the walkthrough is written.**

## 2 · Write: naming and structure conventions

- **Name operators in business language,** e.g. `Split 70-30`, `Threshold LR 7.5%`, `Profile by Segment`, not the default `Split Data (2)`. Both `explain` and the GUI show this name, so the user can match a screenshot to the report at a glance.
- **One process, one purpose,** numbered in processing order: HA2 has `HA2_1_Segments.rmp` and `HA2_2_Response_Models.rmp`.
- **Load data with `rm.read_csv`,** never Retrieve. Retrieve points at a repository path on one particular computer (the professor's TW7 demo did this) and cannot run anywhere else. `rm.read_csv` declares column types automatically, so the GUI shows no yellow warnings.
- **Connect every result you need to `rm.write_csv`.** Metrics go through Performance to Data first, then to CSV.
- **Also connect a result port (`rm.to_result`) for the GUI,** so the user sees the same number in Results when opening it and can screenshot it.
- **Random operators get a local seed:** turn on use local random seed in k-Means and Split Data, and state the seed.
- **Put a comparison inside one process.** One split feeds both models; one model gets both cutoffs (HA2). That guarantees the comparison is on the same data.

## 3 · Run: the three signs of success

A run succeeds only when all three hold; missing any one is a failure:

1. Exit code 0.
2. The log contains "Process finished successfully".
3. The files listed in `--expect` were written again this run (check the modification time).

The few SEVERE lines at startup (license, certificates) appear every time and are not errors.

The command line runs fine while the GUI is open (tested 11-07).

Right after a run, check that each export's row count matches the total in the tool (that is how the 218 rows missing from TW6's rule table were found).

## 4 · Explain: the process walkthrough

**Output:** `01_Learn/<task>/<process>_ProcessWalkthrough.md`, converted to PDF with `md2pdf.py` (teaching form in the learning language, `CLAUDE.md` §9). Keep the body (one sentence, trunk, parameter effects, screenshot points) to 1–2 pages; the step table and wiring tree follow as an appendix, which may run past ten pages when there are many operators and need not be compressed. It lets the user understand the process first; the full manual for redoing it by hand or taking screenshots belongs to `aba-learn` mode B2b.

**Example:** in HA2 a short script generated the response-model walkthrough. The script calls `rm.explain()` for the skeleton, fills in "why" by step number, and asserts nothing is left blank.

**How:**

1. Run `rapidminer.py explain <process> --out <skeleton.md>`. From the process file it generates:
   - the operator execution-order table (step number, name, type, role, key parameters);
   - the wiring tree (non-data ports such as model, threshold and partition in square brackets);
   - a "where to look after the run" table (which Results tab, which CSV is written).

   This part is read from the file, so it cannot be miscopied.
2. Add three things to the skeleton, following this template (write the headings in the document's language; shown here in English):

```
# <process>: process walkthrough

## One sentence
What data this process turns into what result, answering which question of the brief.

## Trunk (3–6 segments, a few operators each)
| Segment | Steps included | Why, for the business | What, technically | What to look at after the run, and what the number means |
Example: HA2_2 steps 3–5 "split": hold 30% of customers out of training so the models can be compared fairly; stratified sampling keeps the response rate near 9.6% on both sides; look at the 1,400 rows of Training IDs.

## Step table (generated by explain; fill in the "Why this way" column)

## Wiring tree (generated by explain; keep as is)

## Where to look after the run (generated by explain) + screenshot points
Which step, which tab, what to capture, the file name to save as, where it goes in the report.

## What changes if a parameter changes (2–4 items)
Example: moving the cutoff from 7.5% to 0.5 shrinks the list from 234 to 12 customers and profit from $978 to $204.
```

3. Every segment carries at least one real data row or one exported number; no abstract description (`CLAUDE.md` §1 Tutor rules).
4. Every "why" must trace back to a choice in the options memo or to the brief (options memo §3, SKILL.md §1).

**Why trunk and step table are separate:** HA2_2 has 43 operators; the step table alone is too long to show the structure. The trunk compresses it into 5 segments: load data → split → train two models → score validation with two cutoffs → apply to new customers. Understand the trunk first, then look things up in the step table.

## 5 · Hand off: Local Repository

- `rapidminer.py gui <process> <task>` puts it in Local Repository/<task>/. A file with the same name but different content is not overwritten, because the user may have edited it in the GUI; add `--force` only after confirming the overwrite.
- Keep a copy of the .rmp you hand in under `02_Work/<task>/`.
- When a process is updated on disk, remind the user: close the old tab open in the GUI without saving, or the old version will overwrite the new file (TW7).
- When a process writes CSVs to locations such as `02_Work/<task>/rm_final/`, tell the user that running it in the GUI overwrites those exports (HA2). Compare before and after a rerun with the check script.

## 6 · Known traps

| Trap | Consequence | Fix | Source |
|---|---|---|---|
| H2O logistic regression labels predictions with the max-F1 cutoff, not 0.5 | confusion matrix does not match the report | set the cutoff by hand with Create Threshold + Apply Threshold | HA2 |
| Decision tree prunes by default while only 9.6% of cases are positive | every leaf predicts No, pruning removes every branch, AUC falls to 0.52 | turn off apply_pruning; keep pre-pruning and a minimum leaf size | HA2 |
| k-Means without a local seed | the result depends on how many operators drew random numbers before it: DB 0.920 alone, 0.936 when run after K=3–5 | turn on use local random seed and state the seed | TW7 |
| FP-Growth's find min number of itemsets is on by default | support is lowered automatically | turn it off | TW5 |
| Create Association Rules defaults to minimum confidence 0.8 | does not match the brief's 0.5 | set the brief's value | TW5 |
| Replace Missing Values fills with the mean by default | shopping baskets should be filled with 0 | set it to zero | TW5 |
| ID columns are read as numbers by default | they enter calculations as inputs | Set Role to id, or make them nominal; put Set Role before Numerical to Binominal | TW5 |
| The Min. Criterion slider hides some rules | the export was 218 rows short | confirm the row count equals the total before exporting | TW6 |
| The professor's demo uses Retrieve, one-hot encodes gender into the distance, and runs only K=3–5 | cannot run on another computer; distance is dominated by gender | switch to Read CSV; keep it in the options memo as the baseline option and state the problem | TW7 |
| Cluster Distance Performance has maximize set to true | DB and average within-cluster distance show as positive numbers, but lower is still better | say so in the walkthrough | TW7 |

## 7 · Verified examples

Copy class names, parameter keys and port names from processes that already ran. These ran on 2026.0.5; `rapidminer.py` carries their class names as a built-in list, and **`rapidminer_ports.md`** lists each operator's port names and key parameters:

| Process | Operators used |
|---|---|
| TW7 clustering batch run | Read CSV, Select Attributes, Set Role, Normalize, k-Means, Cluster Distance Performance, Performance to Data, Write CSV, Multiply |
| TW7 process rebuilt for the GUI | Subprocess, Generate Attributes, Append, Filter Examples, Pivot, Rename, Sort, Cluster Model Visualizer |
| HA2 response models | Split Data (stratified, local seed), H2O Logistic Regression, Decision Tree, Apply Model, Create / Apply Threshold, Performance (Binominal Classification), Join, Aggregate |
| TW9 text pipeline | Nominal to Text, Process Documents (Tokenize, Transform Cases, Filter Stopwords, Stem, Generate n-Grams), WordList to Data, Extract Sentiment, Correlation Matrix, Read RSS Feed |
| TW7 professor's demo | the professor's demo: Retrieve, One Hot Encoding, Optimize Parameters (Grid) |

`rapidminer.py lint` flags class names that appear neither in that built-in list nor in any process under your `02_Work/`. When it does, look the operator up in the 2026.0 documentation or drag one out in the GUI to read its class name, then write it into the process.

TW9 lessons: operator names must be unique across the whole process, including inside subprocesses (prefix inner steps); Extract Sentiment gives "Scoring String" a special role, so set it back to regular before Nominal to Text.
