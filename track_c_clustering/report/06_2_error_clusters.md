## Who are the misclassified children? (part of section 6, extension E3)

We clustered the 6,244 shared errors in the S2 representation. The three internal metrics chose k = 2 for k-means, Ward and GMM (k-means silhouette 0.249, Davies-Bouldin 1.836). Ward used all rows here and needed no approximation. The k-means clusters hardly depend on the strategy that defines the space (ARI with S2: 0.86 for S0, 0.96 for S1 and 0.95 for S3). GMM divides the children differently (ARI 0.36).

**Two groups of errors (Table 10).** The larger cluster (4,396 children) has few health needs: 2.1% have special health care needs, and 77.0% of its errors are false positives. The smaller cluster (1,848 children) has special health care needs in 89.2% of cases, and 58.4% of its errors are false negatives. The clusters largely repeat the two clusters of all children (ARI 0.86), so they are not a new type of child. What is specific to E3 is that the direction of the error differs between them.

**The errors look like the class that the model predicted (Fig. 12).** We compared them with children of the same true class whom all four strategies classify correctly.

- False positives do not flourish, but only 4.3% are hard to care for at least sometimes, against 50.5% of the correctly classified children who do not flourish. For difficulties with friends the shares are 15.4% and 61.5%. They resemble children who flourish (2.0% and 8.7%).
- False negatives flourish, but 28.6% are hard to care for at least sometimes and 46.3% have difficulties with friends, against 2.0% and 8.7% of the correctly classified children who flourish. They lie between the two classes.

**The model misses children who differ from the usual outcome of their group.** This agrees with the subgroup results in section 5.3.

| Group | Outcome | Share of group | Misclassified under all strategies |
| --- | --- | ---: | ---: |
| No special health care needs | Flourishing (usual) | 68.2% | 7.2% |
| No special health care needs | Not flourishing | 31.8% | 46.8% |
| Special health care needs | Not flourishing (usual) | 65.9% | 11.5% |
| Special health care needs | Flourishing | 34.1% | 27.8% |

Almost half of the children who have no special health care needs and do not flourish are missed whatever the preprocessing. A screening use of this model would overlook them, because their answers show few of the usual signs.

**Limits.** An error is by definition a child whose answers point to the other class, so the similarity in Fig. 12 is partly expected. The profiles describe where the features carry too little information. They do not explain why these children differ, and answers given by a parent may also contain reporting error. The analysis covers one classifier.
