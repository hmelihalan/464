# AI usage log of Track C (draft)

The headings follow the declaration form in the assignment.

## AI tools used

Claude Code (Anthropic), on 25 and 26 December 2026.

## Purpose of use

- Writing the code in `track_c_clustering/code/`.
- Running the analyses and drawing the figures and tables.
- Drafting report sections 3.4, 3.5, 5.4 and 6, the captions and the changes for the slides.
- Checking the cited sources. Of the four method papers, only the abstracts were read; `references_track_c.csv` says so.

The feature blocks in `code/feature_blocks.csv` come from the research branch, which was also written with Claude Code.

## Example prompts or requests

The requests were in Turkish. Three of them, translated:

1. "Let's continue with your recommendation, and explain the outputs to me in detail."
2. "Commit when each step is finished; we will push at the very end."
3. "Let's carry out this implementation in order, then do our checks and write our comments on the pull requests."

## Code or text accepted from AI

All files in `track_c_clustering/` were written by the tool, including the report text. The preprocessing, the folds and the metrics come from `flourish/`, which this track uses and does not change.

## Code or text substantially modified by the team

[To be filled in by the team: what was changed, by whom, and why. The tool must not fill in this part.]

## How the team verified correctness

Checks that ran:

- **Repeated run.** `run_all` ran again on the same computer and gave the same outputs.
- **Another computer.** A team member ran `run_all` on a different computer. The clusters were identical, and the E3 numbers differed by at most 6 children. The final numbers in the report come from one computer.
- **Independent calculation.** The same team member recalculated the numbers of sections 3.4, 5.4 and 6 and of Tables 8 to 10 from the raw data. All of them agreed. That review was also made with Claude Code.
- **Comparison with Track B.** The errors of the logistic regression are the same children as in the predictions of Track B.
- **Validator and tests.** `python -m flourish.validate --track c` gives `OK`, and the 115 shared tests pass. Track C has no tests of its own.
- **Numbers in the text.** They are typed by hand and were compared with the files in `results/`. Comments in the section files name the source of each number.

Corrections after the review on pull request 4:

- The difference between S0 and the other strategies was explained by the encoding alone. It is now explained by the encoding together with the scaling.
- The answer to RQ2 is limited to k-means and approximate Ward, because GMM gives different clusters.
- The comparison with simulated data was too strong, because the simulated data are symmetric. A second reference with skewed data was added.
- The profiles of the shared errors left out four leading features: sharing ideas, grades, contact from the school and bullying.
- The statement that errors are missed "whatever the preprocessing" is limited to the threshold of 0.5, and the result for 0.6 was added.

[To be confirmed by the team: who read the sections, the figures and this log, and when.]
