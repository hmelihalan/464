"""The text of slides 5 to 10 and 23. Results appear only as names such as {children}, see numbers.py."""

from __future__ import annotations

from typing import NamedTuple


class Slide(NamedTuple):
    title: str
    texts: dict[str, str | list[str]]
    notes: str
    sources: str


SLIDES = {
    5: Slide(
        "Each row is one child, the target is one yes or no",
        {
            "facts": [
                "{children} children, aged 6 to 17",
                "One child per household. A parent or another caregiver answered the survey.",
                "Flourishing = four positive answers",
                "“Always” or “usually” to all four items: curious to learn, finishes tasks, stays calm, cares about "
                "school.",
                "The score to beat: CA {majority_accuracy}",
                "This is what always predicting the larger class achieves.",
            ],
            "chart": "Children per class",
            "chart_alt": "Column chart: {flourishing} flourishing and {not_flourishing} not flourishing children.",
            "source": "Data: 2023 National Survey of Children’s Health, NSCH-Flourishing-ML strict extract",
        },
        "Our data come from the 2023 National Survey of Children's Health in the United States. Each row is one child "
        "aged 6 to 17, and a parent or another caregiver answered the questions. The target is 1 only if all four "
        "items were answered always or usually. {flourishing_share} of the children meet this. So a model that always "
        "says yes already reaches an accuracy of {majority_accuracy}. Every model has to beat this value. The target "
        "is not the national index, which uses only three of the four items, so we do not compare our rate with "
        "national figures.",
        "results/data_quality.json"),
    6: Slide(
        "{features} of the {columns} columns are valid predictors",
        {
            "header": ["Columns", "Group", "Reason"],
            "panel": [
                "Does a feature leak the target?",
                "No target item is in the file.",
                "The best single feature reaches an AUC of {best_single_auc}.",
                "Among answers of at least {smallest_group} children, the target rate stays between {lowest_rate} "
                "and {highest_rate}.",
            ],
        },
        "We keep {features} of the {columns} columns. The rest are the target, the row number, three survey design "
        "columns, {duplicate_columns} exact copies and one column that is almost empty. We then looked for leakage. "
        "The four target items are not in the file. No single feature gives the target away: the best one, how often "
        "the child does things that bother the parent a lot, reaches an AUC of {best_single_auc}. And among answers "
        "given by at least {smallest_group} children, none belongs to only one class.",
        "results/exclusions.csv, results/feature_screening.csv, results/data_quality.json"),
    7: Slide(
        "Most missing values are not lost answers",
        {
            "number": "{not_nonresponse}",
            "number_label": "of the {na_cells} missing cells belong to children to whom the question does not apply",
            "categories": ["Does not apply\n(code 0)", "Legitimate skip\n(code 95)", "No valid answer\n(code 99)"],
            "chart": "Missing cells by cause",
            "chart_alt": "Bar chart: {not_applicable} cells where the item does not apply, {legitimate_skip} "
                         "legitimate skips and {nonresponse} cells without a valid answer.",
            "example": [
                "Example:",
                "{never_special_education} children never had special education. Any starting age that we fill in is "
                "invented.",
            ],
        },
        "{na_cells} cells, {na_share} of the feature values, are missing, and {na_children} of the children have at "
        "least one. Deleting incomplete rows would leave only {complete_children} children, so we have to fill. But "
        "look at why the cells are missing. Only {nonresponse} are questions without a valid answer. All others belong "
        "to children to whom the question does not apply. The best example is the age at which special education "
        "started: {never_special_education} children never received it. Any filled value would be an invented answer. "
        "This is why we compare different ways of filling.",
        "results/data_quality.json, results/na_by_feature.csv"),
    8: Slide(
        "One pipeline feeds every analysis",
        {
            "boxes": [
                "Strict extract", "{children} children\n{columns} columns",
                "Valid features", "{features} columns,\nthe same everywhere",
                "Codes become NA", "{na_cells} cells",
                "Five folds", "stratified, seed 464",
            ],
            "strategies": ["Four strategies", "fitted on the training folds,\nfor clustering on all children"],
            "analyses": [
                "One decision at a time", "Sect. 5.1",
                "Classification", "Sects. 5.2, 5.3",
                "Clustering", "Sect. 5.4, without folds",
                "Extension E3", "Sect. 6, shared errors",
            ],
            "question": "RQ2: Do preprocessing choices change performance, clusters and conclusions?",
        },
        "Every analysis starts from the same file and the same {features} features. The code checks the file with a "
        "checksum before it starts. For classification and for the extension E3, all models use the same five folds. "
        "The strategies are fitted on the training folds only, so a held-out child never influences its own "
        "preparation. Clustering has no held-out fold. There the strategies are fitted on all children, and the "
        "target is read only after the clusters are final.",
        "results/data_quality.json, results/run_info.json"),
    9: Slide(
        "Four strategies, one decision changed at a time",
        {
            "header": ["Strategy", "A missing value becomes", "Encoding", "Columns",
                       "Example: starting age written for a child who never had special education"],
            "example": ["6-17 years", "6-17 years", "none, own level", "a random age group"],
            "steps": [
                "S0 → S1", "measures the encoding",
                "S1 → S2", "measures the representation of NA",
                "S1 → S3", "measures the fill method",
            ],
        },
        "S0, S2 and S3 each differ from S1 in one decision. S0 and S1 both write the most frequent answer. S0 keeps "
        "the code as a standardized number, S1 turns every code into its own column. S2 gives missing values a level "
        "of their own, and S3 draws a random answer from the training children. So each comparison measures one "
        "decision. The last column shows the consequence for a child who never had special education. S0, S1 and S3 "
        "write a starting age that does not exist. Only S2 does not.",
        "results/strategy_outputs.csv, results/fill_example.csv"),
    10: Slide(
        "Encoding changes the scores, filling hardly does",
        {
            "points": [
                "Encoding: the direction depends on the model",
                "One-hot instead of code numbers: LogReg +{LogReg_S0_S1_auc} AUC, kNN −{kNN_S0_S1_auc}, HistGB no "
                "effect.",
                "Missing values: no practical difference",
                "None of the {na_contrasts} comparisons has an effect. The largest mean AUC change is "
                "{largest_na_auc}.",
                "The better model changes",
                "HistGB beats LogReg with S0. LogReg beats HistGB with S1, S2 and S3.",
                "With many more gaps, filling matters",
                "After 20% of the answers were deleted, S3 scores lower than S1: LogReg −{stress_LogReg_S3_auc} AUC, "
                "HistGB −{stress_HistGB_S3_auc}.",
            ],
            "picture_alt": "Dot plot of the change in AUC and CA for each decision and classifier. Only the change "
                           "from S0 to S1 has effects.",
            "source": "Mean and SD over five seeds. Effect: size of the mean above the SD and at least 0.001, same "
                      "sign in all seeds.",
        },
        "Each row compares two strategies on the same folds, repeated with five seeds. Filled markers are effects: "
        "the size of the mean exceeds the deviation over the seeds, all seeds agree, and the size is at least 0.001. "
        "We added the last condition after the first run, and it only removes effects. For these scores, the encoding "
        "is the only decision with an effect, and it helps logistic regression but hurts kNN. The way we treat missing "
        "values makes no practical difference to the scores, but with more than two clusters it can change the groups. "
        "So for the scores we can choose the treatment by its meaning, and S2 writes no answer where a question does "
        "not apply. The choice of the model also depends on the encoding: with S0 we would have picked HistGB, with "
        "the other strategies logistic regression. The last point is a stress test. We deleted 20% of all answers at "
        "random, separately in every feature. Then the filling matters: the random draw loses the most for LogReg and "
        "HistGB, and S2 scores highest of the three strategies with one-hot encoding.",
        "results/strategy_effects_summary.csv, results/classifier_gap.csv, results/strategy_effects_context.json, "
        "results/stress_effects_summary.csv, results/stress_mcar20.csv"),
    23: Slide(
        "Plan for groups, do not judge single children",
        {
            "limits": [
                "What limits the results",
                "Candidate features were chosen with the target",
                "One caregiver reports target and most predictors",
                "No age, sex, race, insurance or direct income data",
                "No hyperparameter tuning",
                "One survey year: associations, not causes",
            ],
            "use": [
                "What this means for the agency",
                "Use the results to choose topics for programs",
                "Never label, rank or select a child with them",
                "Test the model on your own current data first",
                "Check the groups that this file does not show",
                "Leave each decision to qualified staff",
            ],
        },
        "Five limits matter most. The dataset authors chose the {candidates} candidate features by looking at the "
        "target, so our scores may be too high. One caregiver answers the questions behind the target and behind most "
        "predictors. The file has no age, sex, race or insurance and no direct measure of income, so we cannot check "
        "fairness for these groups. We did not tune the models. And one survey year shows associations, not causes. "
        "For the agency this means: use the results to plan programs for groups, and never to decide about a single "
        "child.",
        "results/data_quality.json"),
}


def all_texts() -> list[str]:
    """Return every text that is typed by hand, for the check that no result is typed."""
    found = []
    for slide in SLIDES.values():
        found += [slide.title, slide.notes]
        for value in slide.texts.values():
            found += value if isinstance(value, list) else [value]
    return found
