# 2. Related Work

This is a targeted review of four themes relevant to our study—child flourishing in the NSCH, machine learning on NSCH data, handling missing and categorical survey values, and comparing tabular classifiers—rather than a systematic review. The search queries, dates, and source-verification records are documented in the project's supplementary repository.

## 2.1 Child flourishing in the NSCH

Bethell et al. [Bethell2019] studied a three-item index for children aged 6 to 17: curiosity, finishing tasks and staying calm. In the 2016-2017 surveys, 40.3% of children met all three items. The share rose with family resilience and connection at every level of adversity, income and health care need. An earlier study of 59,362 children used the 2011-2012 survey and found 48.4% flourishing [Kandasamy2018]. After adjustment, flourishing was associated with special health care needs, sleep, adverse experiences, family meals and safety at school and in the neighborhood. Children with chronic pain were less likely to flourish, and the gap was larger when they also had an emotional, developmental or behavioral condition [Foster2023]. The Integrated Child Risk Index—incorporated into the 2023 NSCH as the Whole Child Risk Index—groups risks into medical, social and relational domains and was validated against flourishing, among other outcomes [Bethell2022].

These percentages cannot be compared directly with each other or with ours, because the definitions differ. Bethell et al. counted only the answer "definitely true" [Bethell2019], whereas later surveys use "Always" or "Usually" [Foster2023]. Our target also adds a fourth item, caring about doing well in school [Arcos2026]. Bethell et al. used that question for school engagement, which they kept separate from flourishing.

The measure has known limits. It depends on parents, whose reports tend to be positive [Bethell2019]. In a broader ten-item flourishing measure from the 2018-2019 NSCH, Ross et al. found measurement bias for autistic children in six of the ten items [Ross2023]. Differences between groups of children therefore need careful wording.

## 2.2 Machine learning on NSCH data

The closest work is the paper that released our dataset [Arcos2026]. Its authors replaced missing codes with -1, kept the other codes as numbers and trained two baseline models. On a held-out 30% of the data, logistic regression reached an accuracy of 0.773 and an AUC of 0.847, and random forest reached 0.774 and 0.845. They tested one way of preparing the data and did not compare alternatives.

Other studies predict different outcomes. Tawiah et al. [Tawiah2025] predicted adverse childhood experiences and removed every record with a missing value, which left 47.8% of the sample. Maniruzzaman et al. [Maniruzzaman2022] predicted ADHD, also after removing records with missing or unusual values. Random forest was the most accurate model in both studies. Their scores are not comparable with ours, because the outcomes, samples and class balance differ.

In our search we found no study that compares preprocessing strategies for predicting flourishing in the NSCH.

## 2.3 Missing values and categorical codes

In surveys, skip patterns create blocks of missing values that follow from the design of the questionnaire [Mitra2023]. Whether this pattern should be kept depends on the goal. For questions that were left unanswered, the NSCH analytic guide calls a missing indicator the least desirable option, because it can bias estimated effects [HRSAGuide]. This warning is not about questions that the survey skipped. Sperrin et al. argue that prediction is a different task and that methods which use the pattern of missing values should be explored [Sperrin2020].

Experiments on prediction give some support to the second view. In a benchmark on health databases with gradient-boosted trees, adding indicators for imputed values improved the predictions [PerezLebel2022]. A preprint with twenty datasets reports that indicators generally helped, and that with them, more complex imputation was no better than the mean or the mode [Lenz2024]. Poulos and Valle compared imputation with one-hot encoding that keeps missing answers visible [Poulos2018]. Without added missing values, one-hot encoding generally gave the higher accuracy. When they deleted further answers from the training data, imputation gave the higher accuracy on the larger dataset, and the deletion could even raise the accuracy of the models with imputation. They used only two datasets.

Encoding is a separate decision. Turning categories into integers assumes an order and distances that may not exist. Pargent et al. describe this assumption as unreasonable in their comparison of encodings [Pargent2022]. Their study concerns features with many levels, while most NSCH questions have few.

Our four strategies test these decisions one at a time: encoding and the scaling that comes with it, a separate level for missing answers, and the fill method. Because changing how categorical codes and missing values are represented also changes the feature space and distances between children, these preprocessing choices can alter unsupervised cluster structure even when aggregate classification scores barely move; we evaluate both effects under RQ2.

## 2.4 Choosing and comparing classifiers

No single type of model is the clear choice for tabular data. Across 45 datasets, tree-based models stayed ahead of neural networks on samples of about 10,000 rows [Grinsztajn2022]. In clinical prediction, a review of 71 studies found no advantage of machine learning over logistic regression in the comparisons with a low risk of bias [Christodoulou2019]. We therefore include linear models, tree ensembles, a neural network and other common classifiers.

The comparison itself can mislead. Tuning and evaluating on the same data can produce a bias of similar size to the differences between algorithms [Cawley2010]. We use fixed settings for this reason and do not tune them on the folds. Aggregate metrics also do not show whether different preprocessing pipelines make mistakes on the same individuals: strategies with nearly identical overall accuracy can still disagree on individual children or repeatedly misclassify the same difficult subgroup, which motivates our cross-strategy error analysis (E3).
