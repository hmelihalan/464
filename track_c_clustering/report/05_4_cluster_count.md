## Number of clusters (part of section 5.4)

We fitted k-means, Ward and a Gaussian mixture model (GMM) with k = 2 to 6 under each strategy, 60 solutions in total, without the target. Ward was fitted on a fixed random sample of 8,000 children. Every other child received the label of the nearest cluster centre, so we call it approximate Ward.

All three internal metrics chose k = 2 for every strategy and algorithm (Fig. 8). The four Ward solutions of S0 with k = 3 to 6 were not eligible, because their smallest cluster held less than 5% of the children.

| Algorithm, k = 2 | Measure | S0 | S1 | S2 | S3 |
| --- | --- | ---: | ---: | ---: | ---: |
| k-means | Smaller cluster | 22.8% | 28.5% | 29.6% | 28.7% |
| k-means | Silhouette | 0.398 | 0.302 | 0.293 | 0.297 |
| Approximate Ward | Smaller cluster | 21.9% | 30.5% | 30.9% | 30.8% |
| Approximate Ward | Silhouette | 0.385 | 0.274 | 0.274 | 0.271 |
| GMM | Smaller cluster | 45.5% | 42.3% | 42.0% | 44.2% |
| GMM | Silhouette | 0.205 | 0.123 | 0.121 | 0.132 |

Two is the best supported number among those tested, but the separation is modest. As a reference, k-means with k = 2 on simulated data with a single Gaussian group has a silhouette of 0.18 to 0.19. The metrics cannot test k = 1, and two was the smallest value tested. We therefore treat the clusters as a summary of a continuous range, not as proof of two distinct types of children.

At k = 2, 94.8% to 96.1% of the Ward sample is closest to the centre of its own cluster, which shows how well the nearest-centre step follows Ward. This falls to 80.4% to 83.0% at k = 6.

The metrics of different strategies come from different encoded spaces, so they must not be used to rank the strategies. The effect of the strategy is measured by the agreement of the cluster labels.
