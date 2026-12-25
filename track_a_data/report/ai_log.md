# AI usage log of Track A

The headings follow the declaration form in the assignment.

## AI tools used

Claude Code (Anthropic), model Claude Opus 5.6 (`claude-opus-5-6`), on 25 and 26 December 2026.

## Purpose of use

- Writing the code and the tests in `track_a_data/`.
- Running the analyses and drawing the figures.
- Drafting report sections 3.1, 3.2, 4, 5.1 and 7.1, the appendix, slides 5 to 10 and 23, and the speaker notes.
- Opening the cited sources and checking what they say.

The feature blocks in `inputs/` come from the research branch, which was also written with Claude Code.

## Example prompts or requests

The requests were in Turkish. Three of them, translated:

1. "I am Track A. Complete tasks A1 to A7 of the team plan from start to finish."
2. "Do not invent numbers, sources or screenshots. Every number in the report must come from a file in `results/`. Do not force a result that does not match; find the reason and report it."
3. "Do not call small differences an effect; compare them with the deviation over the seeds. Do not use causal language."

## Code or text accepted from AI

All files in `track_a_data/` were written by the tool, including the report text and the slides. The preprocessing, the folds and the metrics come from `flourish/`, which this track uses and does not change.

## Code or text substantially modified by the team

None yet. Update this section after the review.

## How the team verified correctness

Checks that ran:

- **Data.** The target counts, missing cells, duplicates and constant columns equal the values that the plan fixed in advance. `Data.xlsx` was read back and has no cell that differs from the source. Excel opened it and showed the expected number of rows.
- **Method.** The preprocessing is fitted inside each training fold by `flourish.oof.oof_predict`. The scores for seed 464 agree with the values in `contract/DECISIONS.md` within the tolerance of 0.001.
- **Numbers in the text.** The report and the slides contain no typed results. The code fills them in from `results/`, and `report_numbers.csv` names the source of each one. A test fails if a text contains any other number.
- **Sources.** Every cited page was opened. `references.csv` records what was checked and when.
- **Layout.** All Word pages, slides and figures were rendered with Word and PowerPoint and inspected.
- **Tests.** `python -m pytest track_a_data` and `python -m flourish.validate --track a`.

One rule changed after the first results were known. Differences as small as 0.0003 met the original definition of an effect, so a minimum size of 0.001 was added. It can only remove effects, and Sect. 3.2 of the report says so.

Still open: the review by the person who checks Track A, and a run on another computer.
