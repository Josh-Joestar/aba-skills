# Options memo: business research + data-processing options + strategy hypotheses

Hand this to the user after parsing the brief (SKILL.md §1) and before touching any data. It answers three things: what the business reality is, how many ways there are to process the data, and which decision each way leads to. Execution starts after the user picks an option.

**Why the memo comes first:**
- TW7's four input options were listed only halfway through; the user never got to choose by business lens before work began.
- HA2's profit comparison settled the strategy only at the very end.
- TW8's three prompt approaches were put to the user first, in a short document of their own; everything after went through once, with no rework.

The memo turns the TW8 practice into a fixed step.

**Location and language:** `02_Work/<task>/<task>_OptionsMemo.md`, converted to PDF with `md2pdf.py`, written in your learning language. When teammates need to read it, add a one-page English version.

## Contents

1. Conclusion first
2. Business research
3. Data-processing options
4. Selection rule
5. Strategy hypotheses
6. Decisions for the user
7. Writing check

## 1 · Conclusion first (half a page)

- What the assignment wants, in one sentence.
- The recommended option and the runner-up, one reason each.
- Decisions for the user, numbered (see §6).

## 2 · Business research

**Purpose:** from the start, the analysis should know what counts as a good or bad number and what the decision maker actually cares about. TW8's NPS of 5.71 means nothing alone; only next to an industry benchmark does it read as high or low. HA2's 9.6% response rate likewise needs to be compared with typical direct-mail response rates.

**What to look up:**

| Kind | Examples | Used for |
|---|---|---|
| Industry benchmarks | NPS ranges for rail and airlines; response rates for direct mail and app push; monthly churn for B2B SaaS | judging where the assignment's numbers sit |
| The decision maker's situation | competitors, budget, seasonality in the brief; what comparable companies do publicly | the Context and Need in CoNVO |
| Method conventions | how the industry defines the metric; common traps (e.g. NPS counted per person or per response) | setting the basis; writing limitations |
| Course frameworks | the matching framework and session page in `Reference/course_framework.md` | aligning the method with what was taught |

**Rules:**
- Search with WebSearch. One row per external source: finding + number + source name + clickable link + year. Write "not found" when nothing turns up; never fill in a number from impression.
- Keep external numbers apart from the assignment data. External numbers only serve comparison and explanation and never enter a calculation. When cited in a submission, give the source and label it an external benchmark.
- The assignment data are fictional (TW7, HA2 and TW8 all say they are simulated), so an external benchmark can only show "is the magnitude plausible", never serve as evidence for a conclusion.
- At most 6–8 rows. Each must answer "which of our choices would this change"; if it cannot, delete it.

**Table format:**

| Question | What the source says | Source (link, year) | What it means for this assignment |
|---|---|---|---|

**CoNVO alignment:** the brief's wording directly decides technical choices. Copy the key words one by one and state what each constrains. TW1 example:

| Key words in the brief | What they constrain |
|---|---|
| "identifying which companies" | the output is a **list**, not a report |
| "retention campaign" (limited budget) | **a ranking problem, not an accuracy problem** |
| "proactively" | scores must be available before the outcome happens → leakage test |
| "backlogged" | bad records go **back**, not into the bin → quarantine, not delete |

Every cleaning and modeling decision must trace back to a row of this table. One that cannot is being done out of technical habit.

## 3 · Data-processing options (3–5)

**Each option represents a business lens, not just a different parameter.** TW7's four options were four ways of looking at customers:

| Option | Lens |
|---|---|
| S1 the professor's demo inputs | baseline |
| S2 wallet × spending | purchasing power |
| S3 shopping behavior | behavior |
| S4 one column per driver | balance |

**Options can differ along these dimensions:**

| Dimension | Examples |
|---|---|
| Input columns | which variables; whether to add derived ones (e.g. spend per visit = spend ÷ visits) |
| Cleaning and basis | how to treat duplicates; fill missing values with 0 or quarantine them; count per person or per response |
| Method | k-Means vs hierarchical clustering; logistic regression vs decision tree; association rules vs KNN; an LLM reading each response vs a lexicon |
| Granularity | per customer, per order, per segment |
| Target definition | predict "response" or "profit"; cutoff at break-even or at a quota |
| Tool | RapidMiner, SAS, Python, generative AI; a tool named in the brief comes first |

**Must include:**
- A **baseline option**: the professor's demo, or the simplest approach such as "contact everyone" or "contact by segment". Without a baseline, there is no saying what the other options are better than.
- Any option the brief explicitly requires.

**Write each option as a card:**

| Item | Content |
|---|---|
| Lens | one sentence: what this option takes the problem to be |
| Approach | inputs, cleaning, method, tool, key parameters and where each comes from (given by the brief / chosen by us) |
| Answers | which questions of the brief |
| Expected output | what a table or number will look like, e.g. "a profile table of 6 segments", "one probability per customer" |
| Risk | when it would fail or mislead (e.g. TW7 S1: distance dominated by gender) |
| Cost | how many runs, whether screenshots are needed, what teammates must do |

Then put them in one **comparison table**, with the same columns as TW7's strategy comparison:

| Option | Lens | Metric 1 | Metric 2 | Stability | Usable for the business | Risk | Estimate |
|---|---|---|---|---|---|---|---|

"Estimate" is a pre-execution judgment and is labeled as such. After execution the same table is filled with real numbers and becomes the report's "tried and dropped" table (SKILL.md §5).

## 4 · Selection rule (written before running)

**Write the rule first, then look at the results,** e.g. "lowest Davies–Bouldin, with no more than 5% of customers changing segment across seeds", or "highest validation profit, leading by more than one responder's profit".

When the rule's pick differs from the final recommendation, write both and the reason. TW7 example: the rule chose K=4, we recommended K=6, balancing statistical evidence, interpretability and business use.

## 5 · Strategy hypotheses

**Purpose:** when the analysis ends, the strategy follows directly instead of being invented at the last minute. Write 2–4 "if … then …" lines per option:

| Option | If the result is | Then recommend | Measured by |
|---|---|---|---|
| HA2 model list | validation profit clearly above the segment rule | send vouchers by model-score cutoff | net profit, return on spend |
| HA2 model list | only one or two responders apart from the segment rule | send by segment; use the model only to pick people inside low-response segments | same |
| TW8 themes × NPS | the most-complained-about theme is not the one with the largest NPS gap | prioritize by NPS gap, not by complaint frequency | NPS gap, regression coefficient |

After execution, return to this table and mark each line "held / overturned / partly held". The strategy section (SKILL.md §6) is written from here.

## 6 · Decisions for the user

Number them, each with a **recommendation + reason**, so the user can reply "as recommended" and work can start. TW8 example:

| # | Decision | Recommendation | Reason |
|---|---|---|---|
| 1 | which approach | approach two | see §3 |
| 2 | how many sentiment levels | four levels + a −1 to +1 score | matches Session 10 Slide 7 |

## 7 · Writing check

- Pyramid: titles are conclusions; each section's first sentence is its conclusion (the pyramid rule in SKILL.md §8).
- Every external source has a link. A number without a link does not appear.
- Every option's parameters carry their source (given by the brief / chosen by us + reason), per SKILL.md §1.
- At most 4 pages; detail goes into appendix tables.
