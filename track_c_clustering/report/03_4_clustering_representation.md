## Representation and cluster tendency (part of section 3.4)

Clustering used the same 131 features as classification. The target was not used. For each strategy we fitted the preprocessor and a principal component analysis (PCA) on all 32,934 children and kept 20 components.

| Strategy | Encoded columns | Variance kept by 20 components | First component | Hopkins, children | Hopkins, one Gaussian group |
| --- | ---: | ---: | ---: | ---: | ---: |
| S0 | 131 | 72.2% | 26.7% | 0.847 | 0.729 |
| S1 | 392 | 63.0% | 21.7% | 0.813 | 0.728 |
| S2 | 497 | 60.7% | 20.6% | 0.809 | 0.728 |
| S3 | 392 | 59.2% | 20.1% | 0.807 | 0.728 |

The Hopkins statistic compares 1,000 sampled children with 1,000 uniform random points. Uniform data give about 0.5. Simulated data with the same component variances but only one Gaussian group already reach 0.73, so a value above 0.5 does not show that separate groups exist. The children score 0.08 to 0.12 higher than this reference. They are therefore more unevenly spread than one Gaussian group, but the statistic does not show how many groups there are. It uses plain distances; with distances raised to the power of the dimension (20), both data sets reach 1.000 and the statistic no longer separates them.

In all four strategies the first component mainly carries health conditions, medical risks and special health care needs. The second carries family resilience items in S0, and mainly adverse childhood experiences and relational risks in S1 to S3. The first two components show one dense region with a wide tail and no visible gap (`figures/appendix_c1_representation.png`).

The variance shares describe different encoded spaces, so a higher share in S0 does not mean that S0 is the better strategy.
