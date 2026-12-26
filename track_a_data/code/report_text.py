"""The text of the report sections of Track A: 3.1, 3.2, 4, 5.1, 7.1 and the appendices.

Results appear only as names such as {children}; numbers.py replaces them. Keys
such as [Bethell2019] stand for the entries of report/references.csv. The
numbers of sections, tables and figures are reserved in section 4.5 of the plan.
"""

from __future__ import annotations

from typing import NamedTuple

from track_a_data.code import tables


class Heading(NamedTuple):
    level: int
    number: str  # empty: not numbered
    title: str


class Paragraph(NamedTuple):
    text: str
    lead: str = ""  # bold words at the start
    first: bool = False  # first paragraph of a section, not indented


class TableItem(NamedTuple):
    build: object  # returns a tables.Table


class Figure(NamedTuple):
    number: str
    file: str  # name in figures/, without the extension
    caption: str
    alt: str
    width: float = 12.2  # cm; the text is 12.2 cm wide


CONTENT = [
    Heading(1, "3", "Methodology"),
    Heading(2, "3.1", "Pipeline"),
    Paragraph(
        "Figure 1 shows the pipeline of the project. It starts from one file, the strict extract of the public "
        "dataset NSCH-Flourishing-ML [Arcos2026], with {children} children and {columns} columns (Sect. 4.1). "
        "Before the code uses the data, it compares the SHA-256 checksum of this file with a stored value. After "
        "{excluded} columns are set aside (Table 4), {features} valid features remain, and every experiment uses "
        "all of them. The special survey codes in these features then become missing values (NA).", first=True),
    Figure(
        "1", "fig01_pipeline",
        "The pipeline of the project. Dashed boxes mark the clustering branch, which uses all children and reads "
        "the target only after the clusters are final.",
        "Flow chart from the strict extract through column selection, the conversion of special codes, the "
        "five-fold split and the four strategies S0 to S3 to the four analyses and the answer to RQ2.", 10.6),
    Paragraph(
        "All classification experiments share one split. The children are divided into five stratified folds with "
        "random seed 464, and a file in the repository records the fold of each child. Filling, encoding and "
        "scaling are fitted on four folds and applied to the fifth. A held-out child therefore influences neither "
        "the preparation of the data nor the classifier. Only the analysis in Sect. 5.1 repeats the split with "
        "four further seeds, to show how much a result moves by chance.", first=True),
    Paragraph(
        "Four analyses build on the prepared data. Section 5.1 changes one preprocessing decision at a time and "
        "measures the consequence for three classifiers. Sections 5.2 and 5.3 compare the classification "
        "algorithms and examine predictors and subgroups. Section 5.4 clusters the children. Clustering has no "
        "held-out fold, so its preparation is fitted on all children, and the target is left out until the "
        "clusters are final. Section 6 contains the extension E3, which examines the children who are "
        "misclassified under every strategy. Together, the analyses answer RQ2: how do missing-value and "
        "preprocessing strategies affect classification performance, cluster structure and the stability of "
        "conclusions?"),
    Paragraph(
        "One command per part of the project rebuilds its tables and figures from the source file. The results are "
        "stored with the checksum of the data, the random seed and the library versions (Python {python}, "
        "scikit-learn {scikit_learn}, pandas {pandas}, NumPy {numpy})."),
    Heading(2, "3.2", "Preprocessing Strategies"),
    Paragraph(
        "RQ2 asks for at least three strategies; we compare four, which Table 1 defines. S0, S2 and S3 each differ "
        "from S1 in one decision. S0 against S1 measures the encoding together with the scaling that belongs to "
        "it: standardized code numbers against unscaled columns of zeros and ones. S1 against S2 measures the "
        "representation of missing values, and S1 against S3 the fill method. All four strategies use the same "
        "{features} features and leave no cell empty. The reasons for each step follow.", first=True),
    TableItem(tables.strategies),
    Paragraph(
        "In the 2023 data, code 95 marks a legitimate skip: another answer, for example that the child had no "
        "medical visit in the past year, shows that the question does not apply. Code 99 marks a question without "
        "a valid answer [CAHMI2026]. Both codes explain why an answer is absent and say nothing about its content, "
        "so both become NA. In {zero_features} derived features, code 0 means that the item does not apply, for "
        "example because the child never received special education. The codebook declares this code as missing "
        "(for CareCoor_23 in its identical copy CareCoorR_23) [CAHMI2026], so it becomes NA as well. Where the "
        "codebook keeps code 0 as an answer, we keep it too. In CSHCNtype_23, for example, it marks the children "
        "without special health care needs.", lead="Special codes.", first=True),
    Paragraph(
        "Almost every child has at least one NA (Sect. 4.3), so removing incomplete rows is not an option, and "
        "most algorithms cannot handle an empty cell. S0 and S1 write the most frequent code of the feature, a "
        "common baseline for categorical data. S2 gives NA a level of its own (constant-category imputation) and "
        "thus claims nothing about the answer. The official guide to the survey advises against this for "
        "unanswered questions, because their true answer belongs to one of the existing categories [HRSAGuide]. We "
        "still test it, because most missing cells in this dataset are not unanswered questions (Sect. 4.3). S3 "
        "draws a random answer from the answers of the training children. This keeps the distribution of the "
        "feature, which the most frequent code would narrow.", lead="Filling."),
    Paragraph(
        "Only {counts} of the {features} features are counts. The others are categories, and their code numbers "
        "are labels or, at best, an order. S1, S2 and S3 use one-hot encoding, which turns each code into a column "
        "of zeros and ones and assumes nothing about distances between codes. S0 treats the code number as a "
        "measurement. It is a deliberate baseline that shows what this shortcut changes, and we do not interpret "
        "its distances or coefficients.", lead="Encoding."),
    Paragraph(
        "The {counts} count features are filled with the median and standardized in all four strategies, so they "
        "cannot cause a difference between strategies. We chose the median because a few children with many "
        "conditions do not shift it.", lead="Count features."),
    Paragraph(
        "Count features, and in S0 all features, are standardized to mean 0 and standard deviation (SD) 1, because "
        "k-nearest neighbors, penalized logistic regression and principal component analysis depend on the scale "
        "of the columns. One-hot columns keep the values 0 and 1. They already share one range, and standardizing "
        "them would give rare answers a large weight.", lead="Scaling."),
    Paragraph(
        "The two strategies of a comparison are scored on the same folds, and the five differences are averaged. "
        "This pairing removes the variation between folds. It matters because the area under the ROC curve (AUC) "
        "varies between the folds of a run, with an average SD of {fold_sd_low} to {fold_sd_high} depending on the "
        "classifier. The comparison uses three classifiers that work in different ways: logistic regression "
        "(LogReg), histogram gradient boosting (HistGB) and k-nearest neighbors (kNN). It runs with five seeds (464 "
        "to 468), which change the folds and the random values of S3 but not the random state of HistGB. We call a "
        "difference an effect only if the size of its mean exceeds its SD over the seeds, all five seeds agree on "
        "its sign, and its size is at least 0.001. The first two conditions were set before the runs. We added the "
        "third after the first run, because the SDs were so small that a difference of {smallest_steady_auc} met "
        "the first two. It can only remove effects, never add one, and its value is the tolerance that the project "
        "accepts between two computers.", lead="Judging a difference."),
    Heading(1, "4", "Data"),
    Heading(2, "4.1", "Source and Target"),
    Paragraph(
        "The data come from the 2023 National Survey of Children’s Health (NSCH), which the U.S. Census Bureau "
        "conducts every year. The survey selects one child per household at random, and a parent or another "
        "caregiver answers the questions about this child [Census2025]. Arcos-Argudo et al. turned the public file "
        "into the machine-learning dataset NSCH-Flourishing-ML [Arcos2026]. Of {survey_records} records, "
        "{aged_6_to_17} belong to children aged 6 to 17, and {children} of these have a valid answer to all four "
        "target items. We use the final file of the authors’ public repository (its name is in Table 4) and call "
        "it the strict extract. Its SHA-256 checksum starts with {sha256_start}. It has {children} rows, one per "
        "child, and {columns} columns: {candidates} candidate predictors, the target, a row number and three survey "
        "design columns.", first=True),
    Paragraph(
        "The target, flourishing_all4, states whether a child meets four criteria. It is 1 if the respondent "
        "answered “always” or “usually” to all four items: the child shows interest and curiosity in learning new "
        "things, works to finish tasks, stays calm and in control when faced with a challenge, and cares about "
        "doing well in school. Otherwise it is 0. The national index for this age group uses only the first three "
        "items [Bethell2019, CAHMI2026], so the rates in this report must not be compared with published national "
        "rates. We use the target as stored and do not recompute it."),
    Paragraph(
        "The classes are mildly imbalanced (Fig. 2a): {flourishing} children ({flourishing_share}) meet all four "
        "criteria and {not_flourishing} do not. With the survey weights, the share is "
        "{flourishing_share_weighted}. Always predicting the larger class gives a classification accuracy (CA) of "
        "{majority_accuracy}, the reference for all later results. Stratification keeps the balance: each fold "
        "holds {smallest_fold} or {largest_fold} children, and {flourishing_per_fold} of them flourish. We neither "
        "oversample nor undersample, because the imbalance is small."),
    Figure(
        "2a", "fig02a_class_balance",
        "Class balance of the target for all children and for each held-out fold.",
        "Bar chart with {flourishing} flourishing and {not_flourishing} not flourishing children, and five stacked "
        "bars that show the same balance in every fold."),
    Heading(2, "4.2", "Excluded Columns and Leakage"),
    Paragraph(
        "A predictor that contains the target, or a part of it, makes every score look better than it is. Table 4 "
        "shows how the {columns} columns divide into {features} valid features and {excluded} excluded columns.",
        first=True),
    TableItem(tables.exclusion_groups),
    Paragraph(
        "Four checks support this division. First, the file contains neither the four target items nor K7Q83_R, a "
        "related item on homework. The {removed_by_authors} further flourishing variables that the dataset authors "
        "removed [Arcos2026] are absent as well. Second, no single feature gives the target away. We scored "
        "each feature alone, using the target rate of each answer among the training children. The strongest "
        "feature, K8Q32 (how often the respondent felt that the child does things that bother them a lot), reaches "
        "an AUC of {best_single_auc}. Third, no answer settles the target: among answers given by at least "
        "{smallest_group} children, the smallest group recommended for this survey [HRSAGuide], the target rate "
        "lies between {lowest_rate} and {highest_rate}. Fourth, FamResilience_23 is documented as a “family "
        "flourishing” measure, but it counts positive answers to four questions about how the family faces "
        "problems [CAHMI2026] and contains no target item.", first=True),
    Paragraph(
        "One further column, ASDDrType_23, is excluded by a general rule: a feature with more than 90% NA would "
        "consist mostly of filled values. This column names the type of doctor who first diagnosed autism. It is "
        "defined only for children with this diagnosis, and {sparse_feature_na_share} of its cells are NA. Among "
        "the kept features, the highest NA share is {highest_na_share}."),
    Heading(2, "4.3", "Data Quality and Missing Values"),
    Paragraph(
        "We checked the file for duplicates, constant columns and invalid codes. The row number child_id is "
        "unique, and no two rows are equal when it is ignored. For {same_answers} children, the answers to all "
        "features equal those of an earlier child, but other columns differ, so we keep them. No column is "
        "constant, but {duplicate_columns} columns repeat another column exactly. We exclude them (Table 4), "
        "because a copy adds no information and would count the same answer twice, for example in the distances of "
        "kNN. All {observed_codes} combinations of column and code in the file are documented, the two target "
        "values by the dataset authors and all others by the official survey documents. No cell is blank, so the "
        "file contains no invalid code.", first=True),
    Paragraph(
        "Missing values need more attention. After the special codes are converted, {na_cells} feature cells "
        "({na_share}) are NA. They are spread over almost all children: {na_children} have at least one, with a "
        "median of {na_median} per child. Only {complete_children} children have none, which rules out an analysis "
        "of complete rows."),
    Paragraph(
        "Most of these cells are not lost answers. Figure 2b separates the causes. In {not_applicable} cells the "
        "item does not apply to the child, {legitimate_skip} cells are legitimate skips, and only {nonresponse} "
        "cells are questions without a valid answer. Thus, {not_nonresponse} of the missing cells belong to "
        "children to whom the question does not apply. All of these cells lie in {structural_features} features. "
        "In the other {other_features} features, the mean NA share is {other_features_na_share}."),
    Figure(
        "2b", "fig02b_missing_values",
        "Share of children with a missing value, by cause. The {structural_features} features shown hold every "
        "cell to which the question did not apply.",
        "Stacked bar chart of the NA share per feature. Codes for not applicable and legitimate skip make up most "
        "of each bar; nonresponse is a thin part."),
    Paragraph(
        "A filled cell of this kind looks like an answer that nobody gave. The clearest case is SpEdAge_23, the "
        "age at which special education started. In the file, {never_special_education} children never received "
        "special education and have no such age. S0 and S1 write “at age 6-17 years” for every one of them, and S3 "
        "draws one of the three age groups at random. Only S2 keeps these children apart. A classifier can still "
        "recover the lost information for {revealed_features} of the {structural_features} features, because "
        "another question identifies the same children exactly. For SpEdAge_23 this is K6Q15, which records "
        "whether the child ever had a special education or early intervention plan. A coefficient or a cluster "
        "profile of SpEdAge_23 under S0, S1 or S3, however, must not be read as a statement about starting ages.",
        first=True),
    Heading(2, "4.4", "Predictors"),
    Paragraph(
        "The {features} features are answers to single questions or indicators that the data providers derived "
        "from several answers. Of these, {nominal} are nominal, {ordinal} ordinal, {binary} binary and {counts} "
        "counts. The remaining {mixed} are mixed: they combine an ordered scale with one answer outside the order, "
        "such as “this child’s school does not give these grades”. No feature is continuous. The types follow the "
        "type table of the project, which counts some features with a natural order, such as MotherMH_23, as "
        "nominal. This changes no model input, because the strategies only separate the count features from all "
        "others.", first=True),
    Paragraph(
        "Table 3 groups the features into {blocks} blocks of related questions. The blocks come from the rank "
        "correlations between the features (average linkage on one minus the absolute correlation, cut at 0.6); "
        "the target was not used. They show that many features repeat the same information. The largest block "
        "holds {largest_block} features on health conditions and care needs. The strongest single features belong "
        "to the blocks on parenting strain, social and relational risks, and health conditions. Table A1 in the "
        "appendix lists all {columns} attributes with description, type and role. The meaning of every answer code "
        "is in the data dictionary of the submitted workbook."),
    TableItem(tables.blocks),
    Heading(1, "5", "Analysis and Results"),
    Heading(2, "5.1", "Effect of Preprocessing Decisions"),
    Paragraph(
        "This section answers the classification part of RQ2, one decision at a time. Table 5 and Fig. 3 show how "
        "AUC and CA change when one decision changes and everything else stays the same.", first=True),
    TableItem(tables.effects),
    Figure(
        "3", "fig03_strategy_effects",
        "Change in AUC and CA for each preprocessing decision. Large markers show the mean over five seeds.",
        "Dot plot of the change in AUC and CA. Only the change from S0 to S1 has effects: positive for LogReg, "
        "negative for kNN. All other means lie close to zero."),
    Paragraph(
        "Encoding is the only decision with an effect, and its direction depends on the classifier. Replacing code "
        "numbers with one-hot columns raises the AUC of LogReg by {LogReg_S0_S1_auc} and its CA by "
        "{LogReg_S0_S1_ca}, which is about {LogReg_S0_S1_children} more correctly classified children. The same "
        "change lowers the AUC of kNN by {kNN_S0_S1_auc} and its CA by {kNN_S0_S1_ca}, or about "
        "{kNN_S0_S1_children} children. HistGB shows no measurable effect. One split can mislead: with seed 464, "
        "the split of Sect. 5.2, the CA of LogReg rises by {LogReg_S0_S1_ca_464}, more than with any other seed.",
        first=True),
    Paragraph(
        "We see a likely explanation in how the models work, although we did not test it. A linear model can weight "
        "each answer separately only after one-hot encoding, whereas a tree model can already split the code numbers "
        "where it needs to. For kNN, one-hot encoding removes the order of the answers: “never” is then as far from "
        "“rarely” as from “always”. The change of scale may also play a part, because distances depend on it."),
    Paragraph(
        "The treatment of missing values makes no practical difference to these scores; Sect. 5.4 examines the "
        "clusters separately. Replacing the most frequent code with a separate level (S2) or a random draw (S3) "
        "changes the mean AUC by at most {largest_na_auc}, and none of the {na_contrasts} comparisons meets the "
        "three conditions. In {na_steady_contrasts} of them all seeds agree on the sign of the AUC difference, so a "
        "very small difference may exist, but its mean stays below 0.001. The largest change in CA "
        "({largest_na_ca}, kNN) is about as large as its SD, and the seeds disagree on its sign. The step from S1 "
        "to S2 also shows that knowing which answers are missing adds almost nothing to the prediction once the "
        "other features are known."),
    Paragraph(
        "This result holds for the gaps in this dataset, not in general. Outside the {structural_features} features "
        "of Fig. 2b, only {other_features_na_share} of the cells are NA. As a stress test, we deleted each answer "
        "with a probability of 20%, whatever its content, and repeated all comparisons. The AUC then falls by "
        "{stress_loss_low} to {stress_loss_high}, and the treatment of missing values matters (Table A2). Compared "
        "with S1, the random draw (S3) lowers the AUC of LogReg by {stress_LogReg_S3_auc} and that of HistGB by "
        "{stress_HistGB_S3_auc}; for kNN, it raises the CA by {stress_kNN_S3_ca}. All three are effects. The "
        "separate level (S2) scores higher than S1 for every classifier in both AUC and CA. Three of these six "
        "differences are effects, the largest in the CA of kNN ({stress_kNN_S2_ca}). The test may understate the "
        "loss: some features recode the same question, so a deleted answer can stay visible in another feature. It "
        "also does not cover nonresponse that depends on the answer itself."),
    Paragraph(
        "The encoding also changes a conclusion, which is the stability aspect of RQ2. With S0, HistGB has a "
        "higher AUC than LogReg by {gap_S0}. With S1, S2 and S3, LogReg leads by {gap_S2} to {gap_S1}. CA shows "
        "the same reversal, and all five seeds agree in every case. A team that had tried only S0 would have "
        "preferred another model than a team that had tried only S1. The choice among S1, S2 and S3 would not have "
        "changed this preference."),
    Paragraph(
        "Two practical conclusions follow. First, the encoding should be chosen together with the classifier, and "
        "both should be reported. Second, with the gaps of this dataset, the treatment of missing values can be "
        "chosen for its meaning, because it makes no practical difference to the scores. This does not extend to "
        "the clusters: with more than two clusters, the representation of missing values can change which groups "
        "appear (Sect. 5.4). S2 is the natural choice for profiles and explanations, since it is the only strategy "
        "that writes no answer where a question did not apply. In the stress test, it also scored highest among the "
        "strategies with one-hot encoding. One caution concerns the SDs. The seeds change the folds but not the "
        "children, so the SDs describe the randomness of the procedure and not the uncertainty of a new survey."),
    Heading(1, "7", "Conclusions"),
    Heading(2, "7.1", "Limitations and Responsible Use"),
    Paragraph("The following limitations apply to all results in this report.", first=True),
    Paragraph(
        "The dataset authors selected the {candidates} candidate predictors by their mutual information with the "
        "target, computed on {selection_children} of the children [Arcos2026]. In our cross-validation, each "
        "of these children is held out once, although the list of candidates already contains information about "
        "them. Our scores may therefore be too optimistic. We cannot measure by how much, because the file "
        "contains only the selected candidates. Comparisons between strategies should be affected less, because "
        "all strategies use the same features.", lead="Candidates chosen with the target."),
    Paragraph(
        "One caregiver answers the questions behind the target and behind most predictors. A parent who finds the "
        "care of a child difficult may also judge the behavior of the child more severely, so a part of these "
        "associations may describe the respondent rather than the child. Parents also tend to report positively, "
        "which can overstate flourishing [Bethell2019].", lead="One respondent."),
    Paragraph(
        "The file has no columns for age, sex, race or insurance and no direct measure of income. We therefore "
        "cannot check whether the models work equally well for these groups, and we cannot adjust for them. The "
        "closest item to income, ACE1, asks how often it was hard to cover basics such as food or housing. The "
        "subgroup analysis in Sect. 5.3 is limited to health and risk indicators.", lead="No demographic columns."),
    Paragraph(
        "We did not tune hyperparameters. Tuning could change the order of the algorithms and the small "
        "differences in Sect. 5.1.", lead="Fixed settings."),
    Paragraph(
        "The survey observes each child once, so the results describe associations and not causes. The models are "
        "trained without the survey weights and therefore describe the {children} children in the file, not all "
        "children in the United States. The {without_valid_target} children without a valid answer to every target "
        "item are not included.", lead="Scope."),
    Paragraph(
        "The prototype can support planning for groups, for example by showing which topics a family-support "
        "program should cover. It must not be used to label, rank or select individual children. It misclassifies "
        "many children (Sect. 5.2), often the same ones under every strategy (Sect. 6), and a prediction is not a "
        "diagnosis. The predictors include sensitive information about the health of parents and about adverse "
        "experiences at home, so access to the data should be restricted. Before any use in practice, the agency "
        "should validate the model on its own current data, check the groups that are missing here, and leave "
        "every decision about a child to qualified staff.", lead="Responsible use."),
]

APPENDIX = [
    Heading(1, "", "Appendix A: Data Dictionary"),
    Paragraph(
        "Table A1 lists every attribute of the file and the pages that describe it. The sheet data_dictionary of "
        "the submitted workbook adds the answer codes.", first=True),
    TableItem(tables.dictionary),
    Heading(1, "", "Appendix B: Stress Test with Deleted Answers"),
    Paragraph(
        "Table A2 repeats the comparisons of Table 5 on data in which each answer of a child was deleted with a "
        "probability of 20%, separately in every feature and whatever the answer was. For a given seed, all "
        "strategies and classifiers receive the same gaps, in the training folds and in the held-out fold. Section "
        "5.1 discusses the result.", first=True),
    TableItem(tables.effects_after_deletion),
    Heading(1, "", "Appendix C: Program Output of the Data and Preprocessing Steps"),
    Paragraph(
        "The figures below are screenshots of the program runs behind Sects. 3, 4 and 5.1. Figure A1 belongs to "
        "the data dictionary (Table A1), Fig. A2 to the excluded columns (Table 4), Fig. A3 to the data quality "
        "checks (Sect. 4.3), Fig. A4 to the comparison of the strategies (Table 5) and Fig. A5 to the stress test "
        "(Table A2). Figure A6 shows the submitted workbook, and Fig. A7 the check that compares it with the source "
        "file.", first=True),
    Figure(
        "A1", "run_a1_dictionary",
        "Building the data dictionary.",
        "Console window with the number of columns per role."),
    Figure(
        "A2", "run_a2_exclusions",
        "Building the exclusion table and scoring each feature alone.",
        "Console window with the column count and the five strongest single features."),
    Figure(
        "A3", "run_a3_quality",
        "Checking data quality.",
        "Console window with the counts of duplicates, constant columns, codes and missing cells."),
    Figure(
        "A4", "run_a4_effects",
        "Comparing the strategies over five seeds.",
        "Console window with the mean change, SD and verdict for every decision and classifier."),
    Figure(
        "A5", "run_a5_stress",
        "Repeating the comparison after 20% of the answers were deleted.",
        "Console window with the scores before and after the deletion and the verdict for every comparison."),
    Figure(
        "A6", "run_a6_workbook",
        "The submitted workbook in Excel, sheet modelling_data.",
        "Excel window with the first rows of the sheet modelling_data."),
    Figure(
        "A7", "run_a6_delivery",
        "Writing the workbook and comparing it with the source file.",
        "Console window with rows, columns and the number of different cells per sheet."),
]


def all_texts() -> list[str]:
    """Return every text that is typed by hand, for the check that no result is typed."""
    texts = []
    for item in [*CONTENT, *APPENDIX]:
        if isinstance(item, Heading):
            texts.append(item.title)
        elif isinstance(item, Paragraph):
            texts += [item.lead, item.text]
        elif isinstance(item, Figure):
            texts += [item.caption, item.alt]
        else:
            table = item.build()
            texts += [table.title, table.note]
    return [text for text in texts if text]
