## 5.4 Clustering results

**The data show structure, but no clear gaps.** The Hopkins statistic with plain distances is 0.81 to 0.85, against 0.73 for one simulated Gaussian group. The children are therefore spread more unevenly than a single Gaussian group. In the first two components they form one dense region with a wide tail (Appendix, `appendix_c1_representation.png`).
<!-- Numbers: results/representation.csv -->

**Every metric chooses two clusters.** All three metrics vote for k = 2 under each strategy and algorithm (Fig. 8). For S0, the Ward solutions with k = 3 to 6 were not eligible because of a small cluster. The separation is modest: the silhouette is 0.29 to 0.40 for k-means, 0.27 to 0.39 for approximate Ward and 0.12 to 0.21 for GMM. Data without groups can come close to this. For k-means, a simulated single Gaussian group gives 0.18 to 0.19, but that group is symmetric and our components are skewed. When we shuffle each component separately, which keeps the skew and removes the joint structure, the silhouette is 0.26 to 0.30 and the Davies-Bouldin index is even slightly better than for the real data. Two was also the smallest number tested. We read the clusters as a summary of a continuous range and not as two distinct types of children.
<!-- Numbers: results/cluster_metrics.csv, cluster_choice.csv, cluster_one_blob.csv -->

**With two clusters, S0 differs more than the handling of missing values.** With k-means, S1, S2 and S3 give almost the same clusters: ARI is 0.95 to 0.98, and 0.5% to 1.3% of the children change cluster (Fig. 10). S0 agrees less with them, at 0.73 to 0.77, and 5.7% to 6.8% of the children change. The other algorithms show the same order. S1, S2 and S3 agree at 0.97 to 0.98 for approximate Ward and 0.86 to 0.92 for GMM. S0 agrees with them at 0.64 to 0.65 and 0.40 to 0.47.
<!-- Numbers: results/cluster_stability.csv -->

S0 and S1 differ in the encoding together with the scaling that belongs to it: S0 gives every feature the same variance, and one-hot columns are not scaled. When we give the features of S1 equal variance as well, the ARI between S0 and S1 rises from 0.77 to 0.93 for k-means and from 0.47 to 0.85 for GMM. For approximate Ward it changes little (0.65 to 0.67). For k-means and GMM, most of the difference therefore comes from the weight of the features and not from the numeric codes themselves.
<!-- Numbers: results/cluster_equal_weights.csv -->

**With three clusters, the strategy decides which groups appear.** With k-means, S1 and S2 reach an ARI of only 0.34, and 43.5% of the children change cluster. The random start is not the reason, because other seeds give at least 0.98 within each strategy. Two different groupings fit almost equally well. When k-means under S1, S2 or S3 starts from the other grouping, it stays there, and its within-cluster sum of squares is only 0.2% to 0.5% higher. We therefore use k = 2 as the main result and k = 3 as additional detail.
<!-- Numbers: results/cluster_stability.csv, cluster_seed_stability.csv, kmeans_borrowed_solutions.csv -->

The other two algorithms are less stable themselves. A different sample lowers the ARI of approximate Ward within one strategy to as little as 0.58 for k = 2 and 0.39 for k = 3. GMM with k = 3 falls to 0.48 with other seeds. Low agreement between strategies cannot be attributed to the strategy alone in these cases.
<!-- Numbers: results/cluster_seed_stability.csv -->

**GMM differs from k-means more than any strategy does.** With k = 2 and the same strategy, k-means and approximate Ward agree at 0.84 to 0.90, but k-means and GMM agree at only 0.17 to 0.30. The lowest agreement of k-means between two strategies is 0.73.
<!-- Numbers: results/algorithm_agreement.csv, cluster_stability.csv -->

**The two clusters follow special health care needs.** Table 8 and Fig. 9 describe the k-means clusters of S2, the representation that E3 also uses. This solution has a silhouette of 0.293, a Davies-Bouldin index of 1.593 and a Calinski-Harabasz index of 11,581. In the smaller cluster (9,738 children, 29.6%), 91.1% have special health care needs, against 5.7% in the larger one (23,196 children, 70.4%). Difficulties with friends (54.1% against 15.5%) and current depression (21.5% against 0.6%) are also more common. The target was not used, yet the flourishing rates differ clearly: **28.0% in the smaller cluster and 70.1% in the larger one**, compared with 57.7% for all children. Part of this difference may come from how the data set was made: its authors chose the 150 candidate features by their relation to the target [Arcos2026], so clusters of these features can be expected to differ in the target.
<!-- Numbers: results/cluster_profile_table.csv, cluster_metrics.csv -->

**Three clusters add one of two details.** S2 divides the children with special needs by burden: 48.1% flourish in the lower-burden cluster and 13.1% in the high-burden cluster. S1 divides the children with few health needs by family resources. The family always draws on its strengths when it faces problems for 88.7% of one cluster and 18.6% of the other, and the flourishing rates are 79.7% and 55.2%. This second pattern is in line with the higher share of flourishing children in more resilient families reported by Bethell et al. [Bethell2019].
<!-- Numbers: results/cluster_profile_table.csv -->

**Other algorithms.** All twelve solutions with k = 2 contain one cluster with a clearly lower flourishing rate. For k-means and approximate Ward the rates are 19% to 31% and 68% to 70%. GMM draws the boundary elsewhere and gives 38% to 44% and 74% to 77%.
<!-- Numbers: results/cluster_profiles.csv -->

**Reading the profiles.** Many of the 131 features describe health needs, so this topic has much weight in the distances, and the clusters partly restate the health care needs screener. The differences are associations. They do not show that health needs lower flourishing, and 28.0% of the smaller cluster do flourish. Cluster membership should not be used as a label for a single child.

**Answer to RQ2 for clustering.** For k-means and approximate Ward, the two-cluster result hardly depends on how missing values are filled or represented, and it depends moderately on the encoding together with the scaling that belongs to it. This answer does not extend to GMM, which draws different clusters from the same data. The three-cluster result depends on the strategy.
