# AI usage log of Track A

The headings follow the declaration form in the assignment.

## AI tools used

Claude Code (Anthropic), model Claude Opus 5.6 (`claude-opus-5-6`), on 25 and 26 December 2026.

## Purpose of use

- Writing the code and the tests in `track_a_data/`.
- Running the analyses and drawing the figures.
- Drafting report sections 3.1, 3.2, 4, 5.1 and 7.1, the appendices, slides 5 to 10 and 23, and the speaker notes.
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
- **Comparison with Track B.** Track B scored the same three classifiers on the same folds with its own code. The largest difference in a single fold is 0.0005 in AUC and 0.0006 in CA.
- **Sources.** Every page that the text cites was opened. A script compared the page numbers in Table A1 with the documents: each page names the attribute or an identical column, or defines the codes 95 and 99. `references.csv` records what was checked and when.
- **Layout.** All Word pages, slides and figures were rendered with Word and PowerPoint and inspected.
- **Tests.** `python -m pytest track_a_data` and `python -m flourish.validate --track a`.
- **Clean copy.** `run_all` ran in a fresh clone on the same computer, without any stored run. It gave the committed files again; only the commit number in `run_info.json` was different.
- **Review by two other AI agents.** They had not written the work. The first compared the report and the slides with the results, the sources and the drafts of the other tracks. It found one factual error, a slide that said the clustering uses the folds, and several sentences that claimed more than the results show. The second read the code and repeated parts of the analysis from the raw data with code of its own, which gave the same scores. It found that a workbook with wrong cells would have been accepted by the next run, that six tests could fail on another processor, and that the report quoted a mean deviation as a range. Each finding was checked before anything was changed. These reviews do not replace the review by a person.
- **Review on the pull request.** A review written with Claude Code was posted on pull request 3. It found no error that blocks the merge and two statements that claimed too much: that the file has no data on income, although `ACE1` asks about hardship, and a conclusion on missing values that did not say that it leaves out the clusters. Both were checked against the files and corrected. Before the commit, another AI agent that had not written the corrections checked them. It found the second statement in the notes of slide 10 as well, and this was also corrected.

Two decisions differ from the plan or came after the first results:

- Differences as small as 0.0003 met the original definition of an effect, so a minimum size of 0.001 was added. It can only remove effects, and Sect. 3.2 of the report says so.
- The test with deleted answers (A5) runs with five seeds instead of one, because one seed gives no deviation to compare a difference with.

Still open: the review by the person who checks Track A, and a run on another computer.
