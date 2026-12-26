## Accuracy by prediction confidence (LogReg with S1)

| Confidence | Children in band | CA in band | Children at or above lower limit | CA at or above lower limit |
| --- | ---: | ---: | ---: | ---: |
| 0.50-0.60 | 4,620 (14.0%) | 0.546 | 32,934 (100.0%) | 0.781 |
| 0.60-0.70 | 5,046 (15.3%) | 0.647 | 28,314 (86.0%) | 0.819 |
| 0.70-0.80 | 6,102 (18.5%) | 0.738 | 23,268 (70.7%) | 0.856 |
| 0.80-0.90 | 8,674 (26.3%) | 0.845 | 17,166 (52.1%) | 0.898 |
| 0.90-1.00 | 8,492 (25.8%) | 0.953 | 8,492 (25.8%) | 0.953 |

Confidence is the larger of the two predicted class probabilities, from the pooled out-of-fold predictions. The CA of the model for all 32,934 children is 0.781. The higher values apply only to the children in that row. They are not the accuracy of the model, and they leave out the children whose outcome is hardest to predict. Each band includes its lower limit.
