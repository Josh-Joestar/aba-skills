# How to tell if your results hold up

An AI writes confident prose whether the numbers are right or not. These checks are how the playbook keeps them right. They're built into the skills; this page lets you run them by eye, or ask your AI for them by name.

## 1. Is the data right?

- **Never edit the raw file.** Name it `*_RAW.csv` and treat it as read-only.
- **Build a basis table before touching any number.** Each cleaning step creates a new basis (A raw → B deduplicated → C cleaned), saved as `_basis.json`.
- **Reconcile the bases.** The counts must tie out exactly, e.g. `2510 − 10 = 2500 − 4 = 2496`. If they don't, stop: something was dropped or double-counted.
- **Label every number with its basis**, e.g. `$985.13 (basis C)`, and never compare numbers from two bases. Mixing three bases once left ten numbers in one report contradicting each other.
- **Check export row counts against the tool's total.** One assignment's rule export was 218 rows short because a slider in the GUI hid them.
- **Take numbers from export files, not off the screen.** The on-screen "59M" and the exported 58,509,304 give different RMSEs.

## 2. Are the numbers right?

- **Write a check script.** It recomputes every number in the report from the raw file (not from intermediate variables) and asserts key wording. Hand in only when it prints PASS.
- **Round only for display.** A value rounded to `0.02` and reused as a divisor turned 1/2,242 into 1/2,540.
- **Compute the baseline yourself.** 91.40% accuracy looks great until you see that predicting "no" for everyone already scores 90.02%.
- **A check script shares its author's blind spots.** It catches arithmetic, not a cost nobody thought of. For any financial model, first draw a grid: every population that earns revenue × every cost line, each cell a formula or a reason it's zero.

## 3. Do the conclusions hold?

- **Write the selection rule before you see results**, and include a simple baseline option. Otherwise you're picking the winner after the fact.
- **Test on data the method never saw**: a held-out period or a validation set. Pick on the training period only.
- **Rerun anything random with 2–3 seeds** and report the range. Act only on what stays the same.
- **Check the assumption before the test.** A z test that assumes independent rows is inflated when the same customer appears many times.
- **Separate fact from judgment.** Correlation gets "may", never "causes". Label judgments as judgments.
- **Never let the AI invent an example.** Every example must be a record that exists in the data.

## Red flags

| You see | Likely problem | Do this |
|---|---|---|
| Two numbers that should match don't | mixed bases or a stale file | rebuild the basis table; label every number |
| A neat example or story you can't find in the data | the AI made it up | delete it; use a real row |
| "Final" isn't the newest file | version drift | keep exactly one SUBMIT; archive the rest |
| Results flip when you rerun | no fixed seed, or the pattern is too weak | set seeds; report only what's stable |
| "The two methods agree" with no number | a claim without evidence | write both sides' numbers |
| A metric looks great (e.g. 0.99 rank correlation) | the comparison is too easy | ask "what would a naive method score?" |
| The AI's count differs from yours | LLMs count badly | always count with code |

## Ask your AI directly

- "Show me the basis table and the reconciliation before any analysis."
- "Which numbers in this draft can't be traced to a file?"
- "Write a check script that recomputes every number from the raw file, and run it."
- "What does a naive baseline score on this metric?"
- "Rerun with seeds 7 and 42 and tell me what changed."
- "Which sentences here are judgments? Label them."
