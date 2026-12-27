## 5.3 Predictor importance, subgroup reliability and confidence

**Predictors.** We measure importance as the drop in held-out AUC after the values of a feature are shuffled, for LogReg with S1 (Fig. 7). School grades (`GRADES`) come first with a drop of 0.0268 ± 0.0021. Arguing too much (`K7Q70_R`, 0.0061), difficulty making friends (`MAKEFRIEND`, 0.0048), screen time (`SCREENTIME`, 0.0031) and sharing ideas with parents (`ShareIdeas_23`, 0.0029) follow at a distance.

The table below shows how the share of flourishing children differs between the answers to the ten most important features. The shares are simple counts in the data and leave out missing answers.

| Feature | Highest share of flourishing children | Lowest share |
| --- | --- | --- |
| School grades (`GRADES`) | Mostly A's: 75.5% | Mostly D's or lower: 6.6% |
| Argues too much (`K7Q70_R`) | Never: 75.3% | Always: 22.4% |
| Difficulty making friends (`MAKEFRIEND`) | No difficulty: 68.1% | A lot of difficulty: 10.3% |
| Screen time (`SCREENTIME`) | 1 hour: 68.8% | 4 or more hours: 43.2% |
| Shares ideas with parents (`ShareIdeas_23`) | Very well: 70.7% | Not very well or not well at all: 10.9% |
| Difficulty concentrating or remembering (`MEMORYCOND`) | No: 64.4% | Yes: 12.6% |
| Combination of risk domains (`RiskCombo_23`) | None: 75.5% | All three: 23.8% |
| Shares ideas with parents (`K8Q21`) | Very well: 70.7% | Not well at all: 5.9% |
| Number of medical risks (`MedRiskct_23`) | None: 71.7% | Four: 16.4% |
| Mother's health (`MotherHSt_23`) | Physical and mental health both excellent or very good: 67.8% | One or both not: 44.3% |

`ShareIdeas_23` and `K8Q21` come from the same survey question. The first only joins the two lowest answers of the second. When one of them is shuffled, the model still reads the other, so the value of each understates the topic. Other related features have the same problem.

We therefore also shuffle blocks of related features together. Health conditions and care needs (40 features) and parenting strain and arguing (7 features) have nearly the same drop, 0.0385 ± 0.0031 and 0.0382 ± 0.0022. School grades follow with 0.0268, and sharing ideas and parental coping (4 features) with 0.0125.

The ranking depends on the strategy. Under S1, S2 and S3, school grades come first. Under S0, the first feature is how often the child does things that bother the parent (`bother_23`, 0.0161), and school grades are second (0.0134). Flourishing is reported for 77.0% of the children whose parent answered "Never" to this question and for 8.7% of those with "Usually or always". Six features are in the top ten of all four strategies: `GRADES`, `K7Q70_R`, `K8Q21`, `MAKEFRIEND`, `MEMORYCOND` and `SCREENTIME`.

These values describe what the model uses. They do not show that a feature causes flourishing. The same parent also reported the features and the target.

**Subgroups.** Table 10 gives the metrics for groups defined by special health care needs, autism and the number of risk domains. The strict file has no age, sex, race or household income, so we cannot check these groups. Two results need care. Among children with current autism (n = 1,441), CA is 0.894, but always predicting "not flourishing" already gives 0.863. The model finds only 41.9% of the flourishing children in this group. Among children with no risk domain (n = 11,258), recall is 0.947 but specificity is 0.309, so most children in this group who are not flourishing are predicted as flourishing. The group with an earlier autism diagnosis has 62 children and does not support a conclusion. The appendix gives the 95% intervals.

**Confidence.** Accuracy rises with the confidence of the prediction (Table 11), from 0.546 for a confidence of 0.50 to 0.60 to 0.953 above 0.90. CA is 0.898 for the 52.1% of children with a confidence of at least 0.80. This value leaves out the children who are hardest to predict. It is not the accuracy of the model, which is 0.781.
