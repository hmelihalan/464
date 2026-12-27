## 3.4 Clustering setup

**Input.** Clustering uses the same 131 features and four strategies as classification. Neither the target nor any identifier or survey weight is part of the input. There is no held-out set, because no prediction is made: for each strategy, the preprocessing is fitted on all 32,934 children. A principal component analysis (PCA) then reduces the encoded table to 20 components. They keep 72.2% of the variance under S0, 63.0% under S1, 60.7% under S2 and 59.2% under S3. These shares describe different encoded tables, so they do not rank the strategies.
<!-- Numbers: results/representation.csv -->

**Cluster tendency.** We use the Hopkins statistic with 1,000 sampled children and 1,000 uniform random points. Its definition raises the distances to the power of the number of dimensions, and plain distances are a common departure from it [Wright2022]. In 20 dimensions the defined version is 1.000 both for our data and for simulated data with a single Gaussian group, so it cannot separate the two. We therefore report the version with plain distances, next to its value for the simulated single group, and use it only as a description.
<!-- Numbers: results/representation.csv -->

**Algorithms.** We compare three algorithms from scikit-learn 1.9.1 [Pedregosa2011]:

- *k-means* with ten starts.
- *Ward's method*, a hierarchical grouping that merges, at each step, the pair of groups with the best value of a chosen criterion [Ward1963]. The scikit-learn version merges the pair that increases the within-group sum of squares the least. A full distance matrix would need about 8.7 GB of memory. We therefore fit it on a fixed random sample of 8,000 children and give every other child the label of the nearest cluster centre. We call this *approximate Ward*.
- *Gaussian mixture model (GMM)* with full covariance matrices and three starts.

All random seeds are 464. Three algorithms, four strategies and k = 2 to 6 give 60 solutions.

**Number of clusters.** Three internal metrics each vote for one k: silhouette [Rousseeuw1987], Davies-Bouldin [Davies1979] and Calinski-Harabasz [Calinski1974]. Silhouette is computed on a fixed sample of 5,000 children. We take the k with at least two votes. A solution is not eligible if its smallest cluster holds less than 5% of the children. The metrics favour compact, convex clusters, and they cannot test whether there are any clusters at all. As a reference, we also run k-means with k = 2 on two data sets without groups: the simulated single group, and our own components after each one is shuffled separately.

**Effect of the strategy (RQ2).** Each strategy has its own encoded space, so its internal metrics cannot be compared with those of another strategy. We compare the labels of the same children instead, with the adjusted Rand index (ARI), computed with scikit-learn, which corrects the Rand index for chance. It is 1 for identical groupings and about 0 for unrelated ones. Three algorithms, k = 2, 3 and 4, and six pairs of strategies give 54 comparisons. To see how much of a difference comes from the algorithm itself, we repeat every solution with three other seeds. For approximate Ward, the seed changes the sample. We also compare the algorithms with each other under the same strategy. S0 and S1 differ in the encoding and in the weight of the features, so we repeat S1 with k = 2 after giving every feature the same variance, as in S0.

**Profiles.** The target is read only after the clusters are final. We rank the features by Cramér's V with the cluster and keep the strongest feature of each block of related features. The profiles use the original answers, not the encoded values. All percentages are unweighted and count children without an answer in the denominator.
