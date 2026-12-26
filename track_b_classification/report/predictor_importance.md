## Predictor importance for LogReg with S1

| Rank | Feature | Block | AUC drop |
| ---: | --- | --- | ---: |
| 1 | Grades Received in School (`GRADES`) | School grades | 0.0268 ± 0.0021 |
| 2 | Argues Too Much (`K7Q70_R`) | Parenting strain and arguing | 0.0061 ± 0.0006 |
| 3 | Difficulty Making or Keeping Friends (`MAKEFRIEND`) | Difficulty making friends | 0.0048 ± 0.0005 |
| 4 | How Much Time Spent with TV, Cellphone, Computer (`SCREENTIME`) | Screen time | 0.0031 ± 0.0004 |
| 5 | Indicator 6.6: How well children share ideas or talk about things that really matter with their parents, age 6-17 years (`ShareIdeas_23`) | Sharing ideas and parental coping | 0.0029 ± 0.0006 |
| 6 | Serious Difficulty Concentrating, Remembering, or Making Decisions (`MEMORYCOND`) | Health conditions and care needs | 0.0025 ± 0.0005 |
| 7 | Combination of Whole Child Risk Index domains - medical, social and relational health risks (`RiskCombo_23`) | Social and relational risks, ACEs | 0.0021 ± 0.0004 |
| 8 | Share Ideas or Talk About Things That Matter (`K8Q21`) | Sharing ideas and parental coping | 0.0021 ± 0.0005 |
| 9 | Count of medical health risks - 4 components, age 0-17 years (`MedRiskct_23`) | Health conditions and care needs | 0.0020 ± 0.0015 |
| 10 | Indicator 6.3: Overall physical and mental health status of children's mothers (`MotherHSt_23`) | Parents' health | 0.0015 ± 0.0003 |

| Rank | Block (features) | AUC drop |
| ---: | --- | ---: |
| 1 | Health conditions and care needs (40) | 0.0385 ± 0.0031 |
| 2 | Parenting strain and arguing (7) | 0.0382 ± 0.0022 |
| 3 | School grades (1) | 0.0268 ± 0.0021 |
| 4 | Sharing ideas and parental coping (4) | 0.0125 ± 0.0007 |
| 5 | Difficulty making friends (1) | 0.0048 ± 0.0005 |
| 6 | Parents' health (7) | 0.0048 ± 0.0004 |
| 7 | Screen time (1) | 0.0031 ± 0.0004 |
| 8 | Bullying (2) | 0.0027 ± 0.0005 |
| 9 | Family resilience (10) | 0.0026 ± 0.0004 |
| 10 | Social and relational risks, ACEs (14) | 0.0023 ± 0.0004 |

| Feature | Highest share of flourishing children | Lowest share |
| --- | --- | --- |
| Grades Received in School (`GRADES`) | Mostly A's: 75.5% (n = 11,471) | Mostly D's or lower: 6.6% (n = 407) |
| Argues Too Much (`K7Q70_R`) | Never: 75.3% (n = 8,448) | Always: 22.4% (n = 2,089) |
| Difficulty Making or Keeping Friends (`MAKEFRIEND`) | No difficulty: 68.1% (n = 23,944) | A lot of difficulty: 10.3% (n = 1,940) |
| How Much Time Spent with TV, Cellphone, Computer (`SCREENTIME`) | 1 hour: 68.8% (n = 4,554) | 4 or more hours: 43.2% (n = 8,670) |
| Indicator 6.6: How well children share ideas or talk about things that really matter with their parents, age 6-17 years (`ShareIdeas_23`) | Very well: 70.7% (n = 19,854) | Not very well or Not very well at all: 10.9% (n = 1,713) |
| Serious Difficulty Concentrating, Remembering, or Making Decisions (`MEMORYCOND`) | No: 64.4% (n = 28,500) | Yes: 12.6% (n = 4,250) |
| Combination of Whole Child Risk Index domains - medical, social and relational health risks (`RiskCombo_23`) | Not qualifying for all 3 risk domains: 75.5% (n = 11,258) | All 3 risk domains: 23.8% (n = 3,475) |
| Share Ideas or Talk About Things That Matter (`K8Q21`) | Very well: 70.7% (n = 19,854) | Not well at all: 5.9% (n = 376) |
| Count of medical health risks - 4 components, age 0-17 years (`MedRiskct_23`) | No risk: 71.7% (n = 19,168) | Met 4 risk criteria: 16.4% (n = 348) |
| Indicator 6.3: Overall physical and mental health status of children's mothers (`MotherHSt_23`) | Physical & mental health BOTH excellent or very good: 67.8% (n = 16,695) | One or both of physical & mental health are NOT excellent/very good: 44.3% (n = 12,174) |
| Parent felt that their child does things that bother them during the past month (`bother_23`) | Never: 77.0% (n = 13,411) | Usually or always: 8.7% (n = 997) |

The shares are counted in all 32,934 children without a model and leave out missing answers. `results/answer_rates.csv` has every answer. The last row is the feature that ranks first under S0.

| Strategies | Shared in top 10 features | Shared in top 5 blocks |
| --- | ---: | ---: |
| S0, S1 | 6 | 5 |
| S0, S2 | 6 | 4 |
| S0, S3 | 6 | 5 |
| S1, S2 | 8 | 4 |
| S1, S3 | 8 | 5 |
| S2, S3 | 10 | 4 |

6 features are in the top 10 of all four strategies: `GRADES`, `K7Q70_R`, `K8Q21`, `MAKEFRIEND`, `MEMORYCOND`, `SCREENTIME`.

The importance is the mean drop in held-out AUC over 10 shuffles, given as mean ± standard deviation over the five folds. Columns that carry nearly the same information share importance: when one is shuffled, the model still reads the others. A low value for a single feature therefore does not mean that its topic is unimportant. The block values shuffle all features of a block together. Blocks differ in size, and their values do not add up. The importance describes what this model uses for prediction. It does not show that a feature causes flourishing.
