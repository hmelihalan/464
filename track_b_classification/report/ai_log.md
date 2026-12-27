# AI usage log of Track B

**Draft.** The headings follow the declaration form in the assignment. Lines marked "To fill in" need an answer from the team.

## AI tools used

- Claude Code (Anthropic), on 25 and 26 December 2026.
- To fill in: Melih started this work in a ChatGPT conversation and continued it in Claude Code. Melih confirms what came from that conversation.
- To fill in: exact model names, if the form asks for them.

## Purpose of use

- Writing the code in `track_b_classification/code/` and running it.
- Making the tables and figures.
- Searching for sources, opening them and checking the cited claims.
- Drafting report sections 1, 2, 3.3, 5.2 and 5.3, the captions and the slide changes.
- Working through the review comments on pull request 5.

## Example prompts or requests

The requests were in Turkish. Translated:

1. "Commit when each step is finished. We will push at the very end."
2. "Let's continue with your suggestion. Explain the outputs to me in detail."
3. "Let's carry out this ordered implementation. Then we do our checks and post our comments on the pull requests."

## Code or text accepted from AI

The files in `track_b_classification/` were written with the tool, including the report drafts. The preprocessing, folds and metrics come from `flourish/` and `contract/`, which this track uses and does not change. `feature_blocks.csv` comes from the research branch.

## Code or text substantially modified by the team

To fill in.

## How correctness was verified

Checks that ran:

- **Predictions.** For the best strategy, the metrics of the top five classifiers are recomputed from the stored predictions of each child and must equal `fold_metrics.csv`. The importance step refits logistic regression and compares its AUC with the same file.
- **Validator and tests.** `python -m flourish.validate --track b`, `--contract` and the shared test suite.
- **Clean copy.** `run_all --skip-grid` in a fresh clone on the same computer gave the committed files again.
- **Other computer.** The reviewer of pull request 5 recomputed all metrics, and they matched. A full run on another computer gave 211 of 240 identical rows. It also showed that a fresh clone could stop with an error and that S1 or S2 could be selected depending on the computer. Both were corrected.
- **Sources.** 14 of the 22 sources that this track searched were checked in the full text and 8 only in the abstract. `references.csv` shows which.
- **Figures.** Each figure was opened and checked for overlapping or cut text.

To fill in: which parts a team member checked by reading, and what they found.
