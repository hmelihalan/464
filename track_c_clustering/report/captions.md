# Captions of the Track C figures and tables

The figures are drawn 4.8 inches wide, which is the text width of the report template. Insert them at 100% and do not enlarge or shrink them.

**Fig. 8.** Silhouette, Davies-Bouldin and Calinski-Harabasz for k = 2 to 6, by algorithm and strategy. Hollow markers are solutions that were not eligible, because their smallest cluster holds less than 5% of the children. Values of different strategies come from different spaces and must not be compared.

**Fig. 9.** Profiles of the k-means clusters: S2 with two and three clusters, and S1 with three. Each marker is the unweighted share of the children in the cluster who have the stated answer. Children without an answer stay in the denominator. A colour stands for the same kind of cluster in every panel. Flourishing was read only after the clusters were final.

**Fig. 10.** Agreement of the clusters between two strategies, measured by the adjusted Rand index (ARI), for three algorithms and k = 2, 3 and 4. A value of 1 means identical clusters and a value near 0 means unrelated ones.

**Fig. 11.** Children misclassified under one, two, three or all four strategies, compared with the number expected if the errors of the strategies were unrelated. The 24,486 children who are never misclassified are not shown. Logistic regression, out-of-fold predictions, threshold 0.5.

**Fig. 12.** Children misclassified under all four strategies, compared with children whom all four strategies classify correctly. Top: false positives. Bottom: false negatives. Shares are unweighted, and children without an answer stay in the denominator.

**Table 8.** Profiles of the k-means clusters under S2 (two and three clusters) and S1 (three clusters). Unweighted shares of all children in the cluster. The flourishing rate of all children is 57.7%. "Few" stands for few health needs and "Special" for special health care needs; "more strengths" and "less strengths" tell how often the family draws on its strengths when it faces problems.

**Table 9.** Children misclassified by logistic regression under each strategy, under at least one and under all four. The FP rate is the share of the 13,944 children who do not flourish, and the FN rate the share of the 18,990 who do. Out-of-fold predictions, threshold 0.5.

**Table 10.** Profiles of the two clusters of shared errors, of all shared errors, and of the children whom all four strategies classify correctly. Unweighted shares of all children in the group.

**Appendix figure (file `appendix_c1_representation.png`).** Top: variance kept by the first 20 principal components under each strategy. Bottom: all children in the first two components. Darker cells hold more children (log scale).

## Short labels in Tables 8 and 10

| Label | Meaning |
| --- | --- |
| Special needs | Meets the screener for special health care needs |
| All 3 risks | Has medical, social and relational health risks together |
| Hard to care for | The parent felt at least sometimes that the child is hard to care for |
| Difficulty with friends | Has a little or a lot of difficulty making or keeping friends |
| Weekly care | The family arranges health care for the child every week |
| Health good or worse | General health is good, fair or poor, not excellent or very good |
| Depression | Currently has depression |
| Family strengths | The family draws on its strengths all of the time when it faces problems |
| Ideas not shared very well | Shares ideas with the parent somewhat well, not very well or not well at all |
| Grades B-C or lower | Grades are mostly B's and C's, mostly C's and D's, or mostly D's or lower |
| School contact | The school contacted the family about problems at least once |
| Bullied | Was bullied, picked on or excluded at least once in the past 12 months |

## Changes to the captions in the team package

- **Fig. 8:** explain the hollow markers and the warning about strategies.
- **Fig. 9 (package):** says "key feature shares"; name the solutions, the denominator and the colour rule.
- **Fig. 10:** add what ARI 1 and 0 mean.
- **Fig. 11:** the package says "0-4" strategies, but the figure starts at 1; the 24,486 children with no error are not drawn.
- **Fig. 12:** the package names only the comparison with the same true class; the figure also shows the class that the model predicted.
- **Tables 12, 13 and 14 of the package** are Tables 8, 9 and 10 of the plan. Use the new layout with one column per cluster or group; it fits the page at 7.5 points.
