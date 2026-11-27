# How to structure the options memo

The options memo comes after you read the brief and before you touch the data. It answers three questions: what the business reality is, how many ways there are to process the data, and which decision each way leads to. You (or your team) pick an option; only then does the analysis start.

Why first: when options were listed halfway through an assignment, the team never got to choose by business logic. When three approaches were put up front, everything after went through once, with no rework.

The full rules are in [`options_memo.md`](../skills/aba-assignment/references/options_memo.md). Keep it to 4 pages at most; detail goes into appendix tables.

## The six sections

| # | Section | What goes in |
|---|---|---|
| 1 | Conclusion first | what the assignment wants in one sentence; recommended option and runner-up, one reason each; the decisions you need |
| 2 | Business research | at most 6–8 external benchmarks (industry numbers, what the decision maker faces, method conventions), each with source, link and year. They explain and compare; they never enter a calculation |
| 3 | Options | 3–5 options, **each a different business lens**, one of them a baseline (the professor's demo or the simplest approach). One card per option, then one comparison table |
| 4 | Selection rule | how you'll pick, written before running anything |
| 5 | Strategy hypotheses | for each option: "if the result is X, recommend Y, measured by Z" |
| 6 | Decisions | numbered, each with a recommendation and a reason, so the reply can be "as recommended" |

## Copy-paste skeleton

```markdown
# <task> options memo

## 1 · Conclusion first
<What the assignment wants, one sentence.> Recommended: <option>, because <reason>. Runner-up: <option>.
Decisions needed: see §6.

## 2 · Business research
| Question | What the source says | Source (link, year) | What it means for this assignment |
|---|---|---|---|

CoNVO alignment: what each key phrase of the brief constrains.
| Key words in the brief | What they constrain |
|---|---|

## 3 · Options
| Option | Lens | Approach (inputs, method, tool, key parameters + where each comes from) | Risk | Cost | Estimate (pre-run judgment) |
|---|---|---|---|---|---|

## 4 · Selection rule
<e.g. lowest validation error; within 2 points, the simpler option wins>

## 5 · Strategy hypotheses
| Option | If the result is | Then recommend | Measured by |
|---|---|---|---|

## 6 · Decisions
| # | Decision | Recommendation | Reason |
|---|---|---|---|
```

## Rules that make it work

- **Each option is a way of seeing the problem**, not a different parameter. Four clustering inputs were four lenses: the professor's demo (baseline), purchasing power, shopping behavior, balance.
- **Label where each parameter comes from**: given by the brief, or chosen by you plus one line of why.
- **Map every phrase of the brief to a choice.** "Retention campaign" with a limited budget means a ranking problem, not an accuracy problem; "proactively" means scores must exist before the outcome, so test for leakage.
- **External numbers only for scale.** Course datasets are usually simulated, so a benchmark can show whether a magnitude is plausible, never prove a conclusion.
- **After the analysis, come back** to the comparison table with real numbers (it becomes the report's "tried and dropped" table) and mark each hypothesis held, overturned or partly held.

## Worked example

A self-test assignment: from five years of weekly US Google Trends data, which retail categories to push December–February, and for whom.

| Option | Lens | Average error, 2 held-out seasons |
|---|---|---|
| O1 same as last year | baseline | **12.8%**, the winner |
| O2 seasonal ratio | yearly rhythm | 13.2% |
| O3 ratio × momentum | rhythm plus this year's trend | 14.6% |
| O4 k-Means on 12-month shape (RapidMiner) | assortment groups | descriptive; only one group stayed the same across 3 seeds |

Rule written first: lowest average error over two held-out seasons; within 2 points, the simpler option wins. The simplest option won, and the winner changed between seasons, so the report says "expect about 13% average error per category" instead of overselling. One hypothesis was overturned: "jewelry" showed no February bump (1.01× its yearly average).
