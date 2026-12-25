## Effect of the preprocessing strategy on the clusters (part of section 5.4, RQ2)

We compared the cluster labels of the same children between each pair of strategies with the adjusted Rand index (ARI). It is 1 for identical groupings and about 0 for unrelated ones (Fig. 10). There are 54 comparisons: three algorithms, k = 2, 3 and 4, and six strategy pairs.

**Two clusters.** With k-means the one-hot strategies S1, S2 and S3 almost agree: ARI 0.95 to 0.98, and 167 to 436 children (0.5% to 1.3%) change cluster. The numeric coding of S0 matters more: ARI 0.73 to 0.77, and 1,893 to 2,247 children (5.7% to 6.8%) change cluster. The order is the same for the other two algorithms. S1, S2 and S3 agree with ARI 0.97 to 0.98 for approximate Ward and 0.86 to 0.92 for GMM, while S0 agrees with them at 0.64 to 0.65 and 0.40 to 0.47.

**Three clusters.** The strategy now decides which groups appear. With k-means, S1 and S3 agree (ARI 0.93), and S0 and S2 are similar (0.76), but S1 and S2 reach only 0.34 and 43.5% of the children change cluster. This is not caused by the random start: three other seeds give ARI 0.98 or higher within each strategy. Instead, two different groupings fit almost equally well. If k-means under S1, S2 or S3 starts from the grouping of the other pair, it stays in that grouping, and its within-cluster sum of squares is only 0.2% to 0.5% higher. A small change in how missing values are represented is enough to switch between them.

**Algorithm noise.** Approximate Ward depends on its sample of 8,000 children. Three other samples lower its ARI within one strategy to 0.58 for k = 2 (S0) and to 0.39 for k = 3. GMM with k = 3 falls to 0.48 under other seeds. For these solutions a low ARI between strategies cannot be attributed to the strategy alone. The k-means results do not have this problem.

**Answer to RQ2 for clustering.** The two-cluster result is robust to how missing values are filled or represented and moderately sensitive to how categories are encoded. The three-cluster result is not robust and is reported only as extra detail.
