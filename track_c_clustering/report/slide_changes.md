# Changes for the Track C slides in the team package

These changes refer to the 25-slide presentation on the branch `deliverables` (commit `5e72c76`). Slides that are not listed need no change from Track C. All numbers come from the files in `track_c_clustering/results/`.

## Slides 1, 2 and 24

No change to the content.

## Slide 17: setup and k = 2

- **Picture:** replace with the new `fig08_cluster_metrics.png`. Hollow markers are solutions that were not eligible.
- **Caption:** "Fig. 8. Internal metrics for k = 2 to 6. All 12 cases select k = 2. Hollow markers: smallest cluster below 5%."
- **Second bullet (Hopkins):** replace with "Modest separation: silhouette 0.29 to 0.40 for k-means. Shuffled data without groups reach 0.26 to 0.30, so the clusters summarise a continuous range."
- **Add:** "Main solution (S2, k-means, k = 2): silhouette 0.293, Davies-Bouldin 1.593, Calinski-Harabasz 11,581."
- **Notes:** "95-96% own-center agreement" becomes "94.8% to 96.1%". Source: `cluster_fit_notes.csv`.

## Slide 18: profiles

- **Picture:** replace with the new `fig09_cluster_profiles.png`. It is now tall (4.8 x 7.2 inches), so place it in one column at full height, or crop it to the first panel. Orange squares now always mean the cluster with special health care needs.
- **Numbers:** no change.
- **Notes, add:** "The authors of the data set chose the 150 candidate features by their relation to the target, so part of the difference in flourishing may come from that choice."

## Slide 19: stability (RQ2)

- **Picture:** replace with the new `fig10_strategy_stability.png`.
- **Second box (0.73 to 0.77):** add "S0 differs in encoding together with scaling. With equal feature weights, S0 and S1 agree at 0.93."
- **Last line:** replace with "This holds for k-means and approximate Ward. GMM draws other clusters: it agrees with k-means at only 0.17 to 0.30 (k = 2)."
- **Notes:** "two local optima" can stay. Add: "The algorithm GMM changes the clusters more than any strategy does."

## Slide 20: shared errors

- **Picture:** replace with the new `fig11_shared_errors.png`.
- **Caption:** "misclassified under 0-4 strategies" becomes "misclassified under 1 to 4 strategies".
- **Numbers:** use the final numbers from one computer:

| Place | Package | Final |
| --- | --- | --- |
| Large number and "All 4 strategies" | 6,242 | 6,244 |
| All 4 strategies, FP / FN | 4,152 / 2,090 | 4,154 / 2,090 |
| S1, children and FP / FN | 7,231; 4,680 / 2,551 | 7,227; 4,680 / 2,547 |
| S1, share | 22.0% | 21.9% |
| S2, children and FP / FN | 7,230; 4,673 / 2,557 | 7,232; 4,674 / 2,558 |
| At least 1 strategy, children and FP / FN | 8,449; 5,305 / 3,144 | 8,448; 5,304 / 3,144 |
| Notes: borderline children | 2,207 | 2,204 |

- **Notes:** "Changing preprocessing only moves 2,207 borderline children across the threshold" becomes "For 2,204 borderline children (6.7%), the strategy decides whether the prediction is correct." Do not call them repaired errors.

## Slide 21: error clusters

- **Picture:** replace with the new `fig12_error_profiles.png`. It is now tall (4.8 x 6.2 inches). It shows the class that the model predicted as well as the same true class.
- **Error Cluster 0:** n = 4,394 becomes 4,396, and 3,383 FP becomes 3,385 FP. Replace "0.8% depression" with "18.2% had contact from the school about problems".
- **Error Cluster 1:** no change in the numbers.
- **Core Blind Spot:** "missed under all 4 strategies" becomes "missed under all 4 strategies at the threshold 0.5".
- **Add:** "With a threshold of 0.6 the share falls from 46.8% to 34.7%. The price: wrongly flagged flourishing children in the same group rise from 7.2% to 12.8%, and the accuracy of S1 falls from 0.781 to 0.776."
- **Add, if there is room:** "False positives look like flourishing children: 30.6% do not share ideas very well, against 71.8% of the correctly classified children who do not flourish. Grades of B-C or lower: 11.5% against 38.3%. Bullied: 37.0% against 69.1%."
- **Notes:** "6,242" becomes "6,244", and "escape detection regardless of preprocessing" becomes "are missed under every strategy at the usual threshold".

## Report text in the package

The same corrections apply to sections 5.4, 6 and 7 of the report. Take 5.4 and 6 from `section_5_4_clustering_results.md` and `section_6_shared_errors.md`. In section 7:

- 6,242 becomes 6,244, and n = 4,394 becomes 4,396.
- "changing preprocessing repairs very few errors" becomes "few predictions depend on the preprocessing".
- "46.8% ... are missed under every strategy" needs "at the threshold 0.5".
- "categorical encoding is the decisive preprocessing choice" should say "encoding together with its scaling" where it covers the clusters.
