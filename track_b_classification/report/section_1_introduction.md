# 1. Introduction

Children who are curious about learning, finish what they start and stay calm under pressure are described as flourishing. Flourishing is more than the absence of illness: it covers how well a child is doing, not only what is wrong. In the United States, the National Survey of Children's Health (NSCH) measures it through questions to parents. The Census Bureau runs the survey for the Health Resources and Services Administration, and one child is selected at random from each eligible household [Census2025].

Survey data of this kind is hard to use for prediction. Most answers are categories stored as numeric codes, and an empty cell can have several meanings. A follow-up question may not apply to the child, or the parent may have left a question unanswered. The survey's own documentation separates these cases [Census2025]. A classifier needs a complete numeric table, so somebody has to decide how the codes are represented and how the gaps are filled. These decisions are often mentioned in one sentence and rarely tested.

This project studies those decisions on a published dataset built from the 2023 NSCH [Arcos2026]. It holds 32,934 children aged 6 to 17. The target, `flourishing_all4`, is 1 when the parent answered "Always" or "Usually" to all four questions on curiosity, finishing tasks, staying calm and caring about doing well in school. This is true for 57.7% of the children. We keep one fixed set of 131 features and change only the preprocessing.

We address one primary research question (RQ2) and one extension question (E3):

1. **RQ2.** How do missing-value and preprocessing strategies affect the classification results, the cluster structure and the stability of both?
2. **E3.** Are the same children misclassified under every strategy, and what do these children have in common?

The work has three parts:

- We compare four preprocessing strategies. Three planned comparisons each change a single decision: the encoding and the scaling that comes with it, the representation of missing values, or the fill method.
- We evaluate twelve classifiers and three clustering algorithms under all four strategies. The classifiers share the same five folds.
- We examine where the predictions can be trusted, by predictor, by subgroup of children and by the errors that all strategies share.

The study is about prediction. The answers describe a single point in time, and the same parent reported both the features and the target. The results therefore show associations and do not identify causes of flourishing.

Section 2 reviews related work. Section 3 describes the methods and Section 4 the data. Section 5 gives the results, Section 6 covers the shared errors, and Section 7 concludes.
