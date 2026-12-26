# 6. Extension E3: Children Misclassified Under Every Strategy

## 6.1 Are the same children misclassified?

Yes, to a large extent. Each strategy misclassifies between 7,227 and 7,451 children, and **6,244 children (19.0%) are misclassified under all four** (Table 9). They make up 84% to 86% of the errors of each strategy. If the errors were unrelated, only 79 such children would be expected (Fig. 11). Some overlap is unavoidable, because the four models share their training data.

The more useful number is how few results depend on the preprocessing. For 2,204 children (6.7%), the strategy decides whether the prediction is correct. This is not a number of errors that a better strategy would repair, because each strategy is right for some of these children and wrong for others. They are borderline cases: their predicted probability lies a median of 0.03 to 0.06 from the 0.5 threshold, depending on the number of strategies that fail. For the shared errors the median distance is 0.21. The model is often confident about them, and it is wrong.

Of the shared errors, 4,154 are false positives and 2,090 are false negatives. This is 29.8% of all children who do not flourish and 11.0% of those who do.
<!-- Numbers: results/e3_membership.csv, e3_error_counts.csv; Table 9 -->

## 6.2 Two groups of errors

All three metrics choose k = 2 for each algorithm. The k-means solution has a silhouette of 0.249 and a Davies-Bouldin index of 1.836. It changes little in the spaces of the other strategies (ARI 0.86 to 0.96). Ward gives a similar division (0.82), but GMM does not (0.36).
<!-- Numbers: results/e3_cluster_metrics.csv, e3_cluster_choice.csv, e3_cluster_agreement.csv -->

The groups differ in health needs and in the direction of the error (Table 10):

- **Few health needs** (4,396 children). Only 2.1% have special health care needs, and 77.0% of the errors are false positives.
- **Special health care needs** (1,848 children). The share is 89.2%, and 58.4% of the errors are false negatives.

These groups largely repeat the two clusters of all children (ARI 0.86). The errors do not reveal a new type of child. What E3 adds is that the model errs in opposite directions in the two groups.
<!-- Numbers: results/e3_cluster_profiles.csv, e3_cluster_agreement.csv -->

## 6.3 How do the misclassified children differ?

**False positives look like children who flourish.** Only 4.3% of them are hard to care for at least sometimes, against 50.5% of the correctly classified children who do not flourish either (Fig. 12). For difficulties with friends, the shares are 15.4% and 61.5%. These values are close to those of the correctly classified children who flourish, 2.0% and 8.7%. The other leading features show the same pattern, compared again with the correctly classified children who do not flourish: 30.6% against 71.8% do not share ideas very well, 11.5% against 38.3% have grades of mostly B's and C's or lower, 14.3% against 53.0% had the school contact the family about problems, and 37.0% against 69.1% were bullied in the past year.

Part of this gap comes from the share of special health care needs, which is 18.6% among the false positives and 65.2% in the comparison group. If the comparison group is weighted to the same share, the gap for children who are hard to care for falls from 46 to 35 percentage points. Most of the gap remains.
<!-- Numbers: results/e3_cluster_profiles.csv, e3_adjusted_gaps.csv -->

**False negatives lie between the two classes.** Of these children, 28.6% are hard to care for at least sometimes and 46.3% have difficulties with friends. Both shares are well above those of the correctly classified children who flourish, and below those of the children who do not. The other four features also lie between the two classes: 62.4% do not share ideas very well, 22.8% have lower grades, 38.7% had contact from the school and 62.0% were bullied. For the correctly classified children who flourish, the shares are 18.8%, 5.6%, 9.0% and 29.4%.
<!-- Numbers: results/e3_cluster_profiles.csv; choice of the features: results/e3_error_features.csv, e3_feature_ranks.csv -->

**The model misses children who differ from the usual outcome of their group.** Section 5.3 showed a low specificity for children without special health care needs and a low recall for children with them. The shared errors show the same pattern under every strategy:

| Group | Outcome | Share of group | Shared errors |
| --- | --- | ---: | ---: |
| No special health care needs | Flourishing (usual) | 68.2% | 7.2% |
| No special health care needs | Not flourishing | 31.8% | 46.8% |
| Special health care needs | Not flourishing (usual) | 65.9% | 11.5% |
| Special health care needs | Flourishing | 34.1% | 27.8% |

<!-- Numbers: results/e3_group_pattern.csv -->

## 6.4 What follows from this

The largest gap concerns children without special health care needs who do not flourish. At the usual threshold of 0.5, almost half of them (46.8%) are missed under all four strategies, because their answers show few of the usual signs. A programme that used this model alone to find children who need support would overlook them. Changing the preprocessing does not solve this.

The threshold does change it, at a price. If a child is predicted to flourish only from a probability of 0.6, the share missed under all four strategies falls from 46.8% to 34.7%. In the same group, the share of flourishing children who are wrongly flagged under all four strategies rises from 7.2% to 12.8%, and the accuracy of S1 falls from 0.781 to 0.776. We did not tune the threshold. Which error matters more is a decision for the programme.
<!-- Numbers: results/e3_thresholds.csv -->

Information that the 131 features do not contain might help, but we did not test that.

**Limits.** A misclassified child is, by definition, one whose answers point to the other class. Some similarity to that class is therefore expected and is not a separate finding. The profiles do not explain why these children differ. Parents report both the features and the target, and their reports tend to be positive [Bethell2019], so some shared errors may reflect the reporting. The analysis covers one classifier and unweighted data.
