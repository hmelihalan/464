# NSCH child flourishing: literature and official-source review

Compiled 2026-12-17. Internet sources only; no repository file was read or changed.

## How to read the verification tags

- **VERIFIED-DIRECT**: I downloaded the PDF, extracted the text with `pdftotext`, and read the passage myself. Quotes are copied from that text.
- **VERIFIED-FETCH**: the page was opened by the fetch tool and the quote/number was returned from the page content. The fetch reader truncates quotes to about 125 characters, so wording should be rechecked against the page before it is cited in the report.
- **TABLE-RECONSTRUCTED**: number read from a PDF table whose columns were scrambled by text extraction; I rebuilt the row order and cross-checked against numbers stated in the running text where possible.
- **NOT VERIFIED**: seen only in a search-result snippet, or the page returned 403/404/captcha. Do not cite without opening the source.

Sources that could NOT be opened: healthaffairs.org (403), pubmed.ncbi.nlm.nih.gov (cookie wall), most pmc.ncbi.nlm.nih.gov pages (captcha), mchb.hrsa.gov (403), preprints.org (bot wall), ebsco.com (403), core.ac.uk (403), Europe PMC REST (timeout).

---

## 0. Finding that was not asked for but matters most: the dataset has a published source paper

The file name `nsch_2023_ml_ready_strict.csv` is the released dataset of a 2026 paper.

- Arcos-Argudo M, Bojorque R, Pesántez F, Nieto-Andrade K. "NSCH-Flourishing-ML: A Curated Dataset and Reproducible Pipeline for Machine Learning Analysis of Child Flourishing." *Data* (MDPI) 2026;11(5):103. DOI 10.3390/data11050103. Preprint DOI 10.20944/preprints202603.1867.v1 (posted 2026-03-24; journal version published 2026-05-03). (https://www.mdpi.com/2306-5729/11/5/103 ; VERIFIED-FETCH)
- Repository: https://github.com/miguelarcosa/NSCH-CuratedDataSet . Root holds `NSCH-flourishing.zip`, `README.md`, `environment.yml`. README lists `dataset/nsch_2023_ml_ready_strict.csv` as the "final benchmark dataset, 32,934 rows and 155 columns" = 150 selected predictors + `child_id`, `flourishing_all4`, `FWC`, `STRATUM`, `FIPSST`. Also `codebook/codebook_ml_dataset.csv`, `results/mutual_information_scores.csv`, `results/analysis_split_assignments.csv` (70/30 split, seed 42), scripts `00_setup_paths.py` to `06_export_paper_tables.py`. (VERIFIED-FETCH) No file named `nsch_2023_ml_ready_full.csv` is mentioned on the repo page or in the paper.
- **I did not open the local file**, so whether the course copy has 32,934 x 155 must be checked locally.
- Target definition: "The indicator takes the value 1 when the child is reported as responding "Always" or "Usually" to all four items"; items "K6Q71_R, K7Q84_R, K7Q85_R, and K7Q82_R"; "only response codes 1–4 were considered valid for the four flourishing items". Paraphrased item meanings given in the paper's Table 1: K6Q71_R "Interest and curiosity in learning new things"; K7Q84_R "Works to finish tasks that are started"; K7Q85_R "Stays calm and in control when faced with challenges"; K7Q82_R "Cares about doing well in school". (VERIFIED-FETCH)
  - So `flourishing_all4` = the standard 3-item Child Flourishing Index (6-17) **plus one school-engagement item**. It is not the official DRC 3-item indicator. `K7Q83_R` ("does all required homework", the other school-engagement item) is not in the target but is excluded as target-proximal.
- Sample flow: "Starting from 55,162 observations in the raw NSCH 2023 file"; "retained 33,638 age-eligible observations for children aged 6–17 years"; 32,934 after requiring valid codes on all four items. Class balance 18,990 flourishing (0.5766) vs 13,944 (0.4234). (VERIFIED-FETCH)
- Source file: `NSCH_2023e_Topical_CAHMI_DRC.csv` from the CAHMI Data Resource Center. (VERIFIED-FETCH)
- Excluded as target-proximal (19 names): K6Q71_R, K7Q84_R, K7Q85_R, K7Q82_R, flourishing_all4, flrsh6to17ct, flourish6mto17_23, flrish6to17_23, nomFlrish6to17_23, resil6to17_23, curious6to17_23, finishes_23, cares_23, SchlEngage_23, homework_23, K7Q83_R, flrsh0to5ct, flrish0to5_23, nomFlrish6mto5_23. (VERIFIED-FETCH)
- Missing/special codes: paper says "blank strings and nonsubstantive response codes were recoded as missing during preprocessing" and "remaining missing values were imputed with −1", called "a convenient out-of-range marker". README: during training, blank strings and codes **90, 95, 97, 98, 99** become missing and are imputed with -1; "The released CSV keeps the original survey-coded values." No one-hot encoding; predictors kept as numeric survey codes. Variables "dominated by logical skip patterns, nonresponse categories" were dropped, threshold not stated. (VERIFIED-FETCH)
- Feature selection: mutual information on the training partition only; subset size chosen by 5-fold stratified CV with logistic regression, smallest set within 0.002 ROC-AUC of the best; result 150 predictors. Candidate-pool size not stated. (VERIFIED-FETCH)
- Top 15 by mutual information (paper Table 5): K8Q31 0.0933, DiffCare_23 0.0933, K8Q32 0.0830, bother_23 0.0827, MedRiskct_23 0.0823, MEDB10ScrQ5_23 0.0807, CondCnt_23 0.0773, MedRisk2more_23 0.0744, mhneeds_23 0.0729, RiskCombo_23 0.0727, CSHCNComplexExp_23 0.0698, SC_K2Q22 0.0693, qualnum4_23 0.0686, CSHCNtype_23 0.0671, MakeFriend_23 0.0671. The paper gives no labels for these. (VERIFIED-FETCH)
- Baselines, held-out 30% test set (accuracy / F1 / ROC-AUC): logistic regression unweighted 0.7727 / 0.8147 / 0.8470; LR weighted 0.7686 / 0.8098 / 0.8394; random forest (500 trees) unweighted 0.7742 / 0.8131 / 0.8447; RF weighted 0.7757 / 0.8152 / 0.8440. Mean 5-fold CV ROC-AUC: LR 0.8443, RF 0.8451. "weighting did not improve discrimination as measured by ROC-AUC for either logistic regression or random forest". (VERIFIED-FETCH)
- Limitations the authors state: eligible school-age subset only; baseline models only; no causal reading. They do **not** discuss parent-report or same-respondent bias, and say only that related variables show "moderate associations" that do "not suggest pervasive redundancy". The paper is internally inconsistent on whether survey-design variables are excluded (FWC and STRATUM are in the released file). (VERIFIED-FETCH)
- A search snippet described the preprint version as reporting only "moderate" performance; I could not open preprints.org, so any difference between preprint and journal version is NOT VERIFIED.

Reading note (my inference, not from a source): K8Q31/K8Q32 and `DiffCare_23`/`bother_23` look like the parental-aggravation items and their DRC recodes ("much harder to care for", "bothered a lot by behavior"); `MedRiskct_23`, `MedRisk2more_23`, `RiskCombo_23` look like Whole Child Risk Index variables (section 5). Variable-to-label mapping must be confirmed in the DRC 2023 codebook.

---

## Part A. Flourishing measure and prevalence

### 1. Definition and prevalence

**Bethell CD, Gombojav N, Whitaker RC. Health Aff (Millwood) 2019;38(5):729-737. DOI 10.1377/hlthaff.2018.05425.** Full text plus appendix read from the CAHMI copy: https://www.cahmi.org/docs/default-source/resources/bethell-2019-family-resilience-and-connection-promote-flourishing.pdf?sfvrsn=8cecef06_0 (VERIFIED-DIRECT for everything in this block unless tagged otherwise)

- Items: "The NSCH flourishing items for children ages 6–17 asked parents how well each of three items describes their child: “shows interest and curiosity in learning new things,” “works to finish tasks he or she starts,” and “stays calm and in control when faced with a challenge.”"
- Scoring in 2016-17: "The CFI assigns one point for each parent response of “definitely true” (versus “somewhat or not true”) to each item, with the score ranging from 0 to 3. Children with a score of 3 were classified as flourishing." So the 2016-17 scoring was "definitely true", not "always/usually".
- Sample: "the 2016–17 NSCH data included 71,811 completed questionnaires, of which 51,156 were completed for children ages 6–17."
- Prevalence: "The prevalence of flourishing among US children ages 6–17 was 40.3 percent (exhibit 2). This ranged from 29.9 percent to 45.0 percent across states."
- Item-level "definitely true" (Exhibit 2, all children): curiosity 83.1%, finishes tasks 64.4%, stays calm 50.3%. (TABLE-RECONSTRUCTED)
- School engagement is a **separate** measure in this paper, used to validate the index: "Children were classified as meeting criteria for school engagement if their parents reported “definitely true” for both of the following items: their child “cares about doing well in school” and “does all required homework.”"
- The two constructs are tightly linked: "There was a 56.2-percentage-point difference in school engagement between children meeting zero or one versus meeting all three CFI criteria (33.2 percent versus 89.4 percent)"; "the adjusted odds of school engagement were 14.19 times greater for children meeting all three criteria and 4.97 times greater for children meeting two criteria." Exhibit 2: flourishing 13.1% among children not engaged in school vs 54.2% among engaged, AOR 6.64 (TABLE-RECONSTRUCTED).
- Psychometrics (Appendix A3): "Internal consistency (Cronbach’s alpha) of the 3item flourishing index was .67."
- History: "Studies using data from the 2011–12 NSCH found that fewer than 50 percent of US children ages 6–17 were flourishing."

**Response-scale change 2017 to 2018.** Bethell et al. 2022 (ICRI paper, section 5): "Due to changes in the NSCH for CFI items between 2017 and 2018, only data from 2016 and 2017 was used in regression analyses using the CFI as the dependent variable." and the companion paper: "“definitely true” (2016–2017 NSCH) or “usually/always”" for later years. (VERIFIED-DIRECT) Consequence: the roughly 40% figure (2016-17, "definitely true") and the roughly 61% figure (2023-24, "always/usually") are not comparable.

**More recent prevalence**

- CDC, "Data and Statistics on Children's Mental Health", NSCH 2023-2024: "3 out of 5 children ages 6 to 17 (61%) exhibit all of 3 indicators of flourishing"; "84% usually or always show interest and curiosity in learning new things."; "72% usually or always stay calm and in control when faced with a challenge."; "81% usually or always work to finish tasks they start." Ages 6 months-5 years: "Nearly 4 out of 5 children ages 6 months to 5 years (79%) exhibit all of 4 indicators of flourishing". (https://www.cdc.gov/children-mental-health/data-research/index.html ; VERIFIED-FETCH)
- Arcos-Argudo 2026 (section 0): 57.66% for the 4-item `flourishing_all4`, unweighted, 2023, ages 6-17 with valid items. (VERIFIED-FETCH)
- Kandasamy V, Hirai AH, Ghandour RM, Kogan MD. J Dev Behav Pediatr 2018;39(6):497-507, DOI 10.1097/DBP.0000000000000559, 2011-2012 NSCH, n = 59,362: "Overall, 48.4% of school-aged children were perceived by parents to be flourishing."; "Flourishing was defined as curiosity about learning, resilience, and self-regulation." (Semantic Scholar abstract; VERIFIED-FETCH)
- CAHMI 2023 content map lists "2.3 Flourishing for young children, 6 months-5 years" and "2.4 Flourishing for children and adolescents, 6-17 years" as separate DRC measures, and "5.2 School engagement, 6-17 years" as another. (https://childhealthdata.org/docs/default-source/nsch-docs/2023-nsch-content-map_child-and-family-health-measures_cahmi.pdf ; VERIFIED-DIRECT)
- HRSA NSCH data brief, 2018-2019: "two-thirds (66.5%) of children ages 6-17 years met all three flourishing items" - search snippet only, page returned 403. NOT VERIFIED.
- Single-year 2023 national estimate for the official 3-item 6-17 indicator from the DRC query: NOT VERIFIED (query page is JavaScript-only).

### 2. Flourishing among CSHCN, autism, ADHD, anxiety/depression

- Bethell 2019, Exhibit 2 (2016-17, "definitely true" scoring): flourishing 12.8% for "more complex" special health care needs, 40.7% for "less complex", 46.0% for no special needs; AOR (ref more complex) 4.04 [3.36, 4.85] and 4.64 [4.03, 5.34]. Text confirms the spread: "Prevalence varied most (by 33.2 percentage points) across subgroups of children with special health care needs". Item level for more complex CSHCN: curiosity 65.4%, finishes tasks 35.1%, stays calm 19.1%. (VERIFIED-DIRECT for the text; TABLE-RECONSTRUCTED for cell values)
- America's Health Rankings, NSCH 2023-2024, combined 0-17 flourishing measure: children with special health care needs 43.2%; without 75.7%. (https://www.americashealthrankings.org/explore/measures/flourish_0to17_overall/flourish_0to17_cwshcn and .../flourish_0to17_cwoshcn ; VERIFIED-FETCH)
- **Autism.** Zhang W, Reszka S. "Linking System of Care Services to Flourishing in School-Aged Children with Autism." Disabilities 2025;5(2):57. DOI 10.3390/disabilities5020057. NSCH 2021-2022, ages 6-17 with parent-reported autism, analytic n = 2,253. Same 3 items, "A response of "Always" or "Usually" indicates that the child meets the criteria for flourishing." Result: 15.5% (n = 329) flourishing. Adjusted ORs: family as partner 2.280; adequate insurance 1.768; transition services 2.075; excellent/very good health vs fair/poor 6.334; two or more ACEs 0.417; female vs male 1.581; **moderate/severe autism vs mild 0.381**. Limitation quoted: "all the information was provided by the children's caregivers, which could introduce bias." (https://www.mdpi.com/2673-7272/5/2/57 ; VERIFIED-FETCH)
- **Measurement validity for autistic children.** The Transmitter (March 2023) reports that Hilton et al. 2019 (Autism Research, DOI 10.1002/aur.2097; 2016 NSCH, 812 autistic children vs 34,171 controls, 10 flourishing-linked items) found lower social-competence and behavioural-control scores, and that a re-analysis led by Samantha Ross (Autism Research, 2023) found caregivers of autistic children answer these items in a different pattern at the same overall score; after adjustment the gaps narrowed and the remainder "should be interpreted with caution." (https://www.thetransmitter.org/spectrum/flourishing-measure-may-not-hold-up-for-autistic-children ; VERIFIED-FETCH, secondary news source; the two primary papers were not opened)
- Bethell 2019 itself flags this: "Additional research is needed—especially to determine measures of flourishing among children with disabilities, for whom the three items in the CFI might not be as meaningfully applied." (VERIFIED-DIRECT)
- **Emotional/developmental/behavioural conditions.** Foster M, Emick J, Griffith NM. Children 2023;10(9):1531, DOI 10.3390/children10091531. NSCH 2018-2019, ages 6-17, N = 31,435; "Always/usually response to all 3 items". Odds of **not** flourishing vs typical peers: chronic pain 2.33 (95% CI 2.05-2.63); chronic pain plus emotional/developmental/behavioural comorbidity 12.99 (11.24-14.93). Adding pain status raised classification accuracy only from 75.4% to 77.8%. (https://www.mdpi.com/2227-9067/10/9/1531 ; VERIFIED-FETCH)
- Bethell et al. 2022 (CAPC, section 5), self-regulation item only: "children ... with MEB were nearly half as likely as those without MEB to consistently demonstrate good self-regulation skills (38.1% vs 73.9%, P<.001". MEB includes depression, anxiety, conduct disorder, ADHD, learning disability, autism, developmental delay, intellectual disability, Tourette, speech disorder. (VERIFIED-DIRECT)
- ADHD-specific flourishing: a 2026 Journal of Attention Disorders paper ("Predicting flourishing in ADHD youth: positive childhood experiences and mood disturbances in context of adversity", 2022 NSCH) appeared in search; page 403. NOT VERIFIED.
- HRSA statement "Children 6-17 years old with a special health care need flourish at half the rate of children without (34.4% to 69.1%)": search snippet only. NOT VERIFIED.

---

## Part B. Predictors and correlates (ages 6-17)

### 3. Effects reported

All Bethell 2019 numbers: VERIFIED-DIRECT for text, TABLE-RECONSTRUCTED for Exhibit 2/3 cells. AORs "controlled for age, sex, race/ethnicity, income, adverse childhood experiences (ACEs), and special health care needs status."

**Family Resilience and Connection Index (FRCI).** Items: "“When your family faces problems, how often are you likely to”: “talk together about what to do,” “work together to solve our problems,” “know we have strengths to draw on,” and “stay hopeful even in difficult times.”" plus "how well they “can share ideas or talk about things that really matter” with their child (parent-child connection) and how well they think they are “handling the day-to-day demands of raising children” (parent coping)." Scoring: one point per "all of the time" (4 items) and per "very well" (2 items), range 0-6.

| Predictor | Level | % flourishing | AOR |
| --- | --- | --- | --- |
| FRCI score | 0-1 / 2-3 / 4-6 | 21.5 / 38.1 / 51.5 | Ref / 2.11 [1.87, 2.39] / 3.71 [3.31, 4.15] |
| Family resilience index (4 items) | 0-1 / 2-3 / 4 | 30.4 / 40.7 / 53.1 | Ref / 1.55 [1.36, 1.75] / 2.55 [2.30, 2.83] |
| Parent-child connection | not very well or not at all / somewhat well / very well | 5.3 / 23.4 / 49.9 | Ref / 3.90 [2.56, 5.92] / 12.55 [8.32, 18.93] |
| Parent coping | not very well or not at all / somewhat well / very well | 16.4 / 24.5 / 48.7 | Ref / 1.32 [0.72, 2.43] / 3.56 [1.94, 6.53] |
| ACEs | 4+ / 2-3 / 1 / 0 | 20.6 / 30.6 / 37.8 / 47.9 | Ref / 1.32 / 1.62 / 2.10 |
| Special health care needs | more complex / less complex / none | 12.8 / 40.7 / 46.0 | Ref / 4.04 / 4.64 |
| Household income (FPL) | 0-99 / 100-199 / 200-399 / 400+ | 35.2 / 37.2 / 39.6 / 46.9 | 0.71 / 0.73 / 0.77 / Ref |
| Age | 6-11 / 12-14 / 15-17 | 38.7 / 40.4 / 43.6 | Ref / 1.26 / 1.51 |
| Sex | male / female | 37.4 / 43.4 | 0.81 / Ref |
| School engagement | no / yes | 13.1 / 54.2 | Ref / 6.64 |

- Text confirmations: "those with scores of 2 or 3 and 4–6 had 2.11 times and 3.71 times greater odds of flourishing"; "The adjusted odds of flourishing were 12.55 times greater for children whose parents reported “very well” (versus “not very well or not at all) to the item “how well can you and this child share ideas or talk about things that really matter.”"; "After other factors were adjusted for, race and ethnicity were not significantly associated with flourishing."
- Robust across adversity: "the adjusted odds of flourishing for children with a score of 4–6 versus a score of 0 or 1 within the categories of ACEs ranged from 3.15 to 3.88. For children’s household income level, this range was 3.67–3.86." and for more complex CSHCN 3.69.
- Population shares (Exhibit 2): 68.5% of parents report "very well" on parent-child connection, 4.4% "not very well or not at all"; 1.4% report coping "not very well or not at all". These predictors are highly skewed.

**Parental aggravation, parent mental health, coping/support (relational health risks).** See section 5 for definitions. Bethell et al. 2022 ICRI: flourishing (CFI) 61.8% with no risk domain vs 21.2% with all three; "aOR: 4.81, 95% CI 3.98-5.81". (VERIFIED-DIRECT)

- Suh B, Luthar SS. Child Abuse Negl 2020;101:104330. 2016 NSCH, 35,718 caregivers of children 6-17. "Parental aggravation consistently had larger effects on children's maladjustment and adjustment than ACEs" (1.47-1.82 times among males; 1.31-1.83 times among females, with one exception, internalizing problems). Outcomes included perseverance and emotional regulation, i.e. two of the flourishing items. (https://ifp.nyu.edu/?p=1456784 ; VERIFIED-FETCH, abstract only)

**Self-regulation item and school outcomes** (Bethell et al. 2022, CAPC, children with MEB; VERIFIED-DIRECT): school engagement "74.7% vs 39.1%" with vs without good self-regulation, "aOR, 0.23; 95% CI, 0.20–0.26" for poorer self-regulation; missed 2+ weeks of school "11.1% vs 7.2%"; bullying victimization and/or perpetration "61.5% vs 53%", "1.37 times greater odds (95% CI, 1.21–1.54)". Parent-child connection: "the aORs that a child would more consistently demonstrate good self-regulation skills were 3.44 to 10.04 times greater for children with stronger parent-child connection".

**Other correlates named in abstracts.** Kandasamy 2018 (2011-12 NSCH): "After adjustment, sex, race/ethnicity, parent education, child's age, physical activity, special health care needs status..." were significantly associated; conclusion names "physical activity, adequate sleep, and school/neighborhood safety"; "Disparities by poverty level and household structure were no longer significant." (VERIFIED-FETCH, abstract; effect sizes not available)

**Parent health (ages 0-5).** Brown University news page on Gjelsvik and Polnaszek, JAMA Network Open 2024, 2021 NSCH, >30,000 children 6 months-5 years: about 81% flourishing; children of mothers in poor health 32% less likely to flourish, fathers 41%; association weaker after adjusting for income, education and coping. (https://sph.brown.edu/news/2024-11-20/parents-health-children-flourishing ; VERIFIED-FETCH, news summary)

**Screen time (ages 3-5 only).** Kwon S et al. JAMA Netw Open 2024;7(3):e2354488, DOI 10.1001/jamanetworkopen.2023.54488; NSCH 2018-2021, n = 48,775. Flourishing AOR vs 1 h/day: 0.66 (<1 h), 0.81 (2 h), 0.68 (3 h), 0.53 (4+ h). (https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2815689 ; VERIFIED-FETCH)

**NOT VERIFIED (search snippets only):**
- Ruest S et al., J Pediatr 2018;197:268-274 (2011-12 NSCH, N = 64,464): inverse dose-dependent relation between weekday digital media exposure and flourishing markers; quoted lower odds of 22% (2-4 h), 46% (4-6 h), 57% (>6 h) for individual markers.
- Tsao HS et al., sleep and flourishing (2016-17 NSCH, n = 49,050): insufficient sleep aOR 1.35 (1.17-1.56) for not showing the combined flourishing measure at ages 13-17; 1.15 (1.00-1.33) at ages 6-12.
- Bedtime regularity, school grades, difficulty making friends, and bullying as predictors of the composite flourishing index: no opened source with effect sizes. The 2023 content map confirms these exist as DRC measures (2.1 Bullied others, 2.2 Bullied, 2.6 Making and keeping friends, 5.3 Repeated grade(s), 5.4 Missed school days, 6.10 screen time, 6.24 same bedtime, 6.25 adequate sleep; VERIFIED-DIRECT), nothing more.

### 4. Machine-learning studies on NSCH

| Study | Outcome / data | Models and performance | Missing and skip handling |
| --- | --- | --- | --- |
| Arcos-Argudo et al. 2026, Data 11(5):103 (section 0) | 4-item flourishing, 2023, n = 32,934 | LR ROC-AUC 0.847, RF 0.845; accuracy about 0.77; F1 about 0.81 | Codes 90/95/97/98/99 and blanks to missing, then -1; no one-hot; MI feature selection to 150 |
| Tawiah NA, Appiah EA, White F. Behav Sci 2025;15(9):1216, DOI 10.3390/bs15091216 | ACE exposure, 3 classes, NSCH 2018-2020 | 10 algorithms, 5-fold stratified CV. Random forest accuracy 0.82, macro F1 0.69, macro ROC-AUC 0.88; DT/SVM/XGBoost 0.74; LightGBM 0.73; LR/GB/CatBoost 0.72; LDA 0.71; KNN 0.70 | Values 90, 95, 96, 99 "transformed to NaN and subsequently dropped"; listwise deletion cut 132,173 to 63,239 (47.8%); school items "only administered to children aged 6–17 years" |
| Maniruzzaman M, Shin J, Hasan MAM. Appl Sci 2022;12(5):2737, DOI 10.3390/app12052737 | Parent-reported ADHD, NSCH 2018-2019, n = 45,779 (11.4% ADHD) | RF accuracy 85.5%, AUC 0.94; DT 0.90; KNN 0.92; MLP 0.88; XGBoost 0.86; SVM 0.80; NB 0.78 | "missing and unusual observations" excluded; no skip-code description. Feature selection and resampling were done before the split-level evaluation (my reading), so figures are likely optimistic |

(All VERIFIED-FETCH: https://www.mdpi.com/2076-328X/15/9/1216 , https://www.mdpi.com/2076-3417/12/5/2737)

- Tawiah top random-forest features: child sex, school absenteeism, food insufficiency, community volunteering, parent-child communication quality, bullying victimization, school event participation, neighbourhood amenities, school engagement, family meals. Authors' own caveats: selection bias from listwise deletion ("our 82% research accuracy may substantially overestimate real-world clinical performance") and "methodological circularity" because some predictors reflect the outcome.
- No peer-reviewed ML study of NSCH flourishing other than Arcos-Argudo 2026 was found. A non-ML benchmark: Foster 2023 logistic model classification accuracy 75.4% to 77.8%.

---

## Part C. Whole Child Risk Index / Integrated Child Risk Index

### 5. Items, cutoffs, prevalence

**Bethell C, Blackwell CK, Gombojav N, Davis MB, Bruner C, Garner AS. "Toward Measurement for a Whole Child Health Policy: Validity and National and State Prevalence of the Integrated Child Risk Index." Acad Pediatr 2022;22(6):952-964. DOI 10.1016/j.acap.2021.12.001.** (https://www.cahmi.org/docs/default-source/default-document-library/bethell_toward-measurement-for-a-whole-child-health-policy_validity-and-national-and-state-prevalence-of-the-icri.pdf ; VERIFIED-DIRECT). Technical appendix: https://www.cahmi.org/docs/default-source/default-document-library/_academic-peds-icri-technical-appendix_2-4-22.pdf?sfvrsn=771a1714_0 (VERIFIED-DIRECT).

Naming: the paper calls it ICRI; its Figure 1 legend uses "WCCI=Whole Child Complexity Index"; reference 47 is "Overview of the Whole Child Risk Index (WCRI)" (working paper, April 2019); the CAHMI 2023 content map lists "Whole Child Risk Index - domain count" and "Whole Child Risk Index - domain combinations" as DRC measures. Same construct, three names.

Data: 2016-2018 NSCH (n = 102,341) for development, 2019 (n = 29,344) for replication. 12 dichotomous measures, 4 per domain.

- **Medical Health Risk (MHR):** "1) a more complex special health care need based on responses to the validated CSHCN Screener; 2) two or more of the chronic or life-long diagnosed conditions asked about in the NSCH; 3) one or more of 11 frequent, chronic and/or serious functional difficulties ...; and 4) fair or poor overall health status."
- **Social Health Risk (SHR):** caregivers reported that they "1) sometimes or often could not afford enough food to eat; 2) somewhat often or very often found it hard to cover the costs of basics needs, including housing; 3) lived in an unsafe neighborhood or where the child was a victim of or witnessed violence; and 4) witnessed their child being treated or judged unfairly due to his or her race or ethnic group."
- **Relational Health Risk (RHR):** children who "1) experienced 2 or more of 6 household level adverse childhood experiences (ACEs) ...; 2) had 1 or 2 caregivers with fair/poor mental health; 3) had a caregiver report frequent aggravation with their child; and 4) had a caregiver who lacked emotional support or was not coping well."
- Appendix A3 cutoffs:
  - Aggravation: caregivers who "“usually or always felt their child was much harder to care for than other children,” or were “usually or always bothered a lot by their child’s behavior,” or “usually or always felt angry with their children.”" (any one of three, past month).
  - Coping/support: "“not very well” or “not very well at all” to item: “how are you coping with day-to-day demands of raising children” or ... “no” to item: “do you have someone to turn to for day- to-day emotional support with parenting or raising children.”"
  - Caregiver mental health: "“fair or poor” to the item: “what is the status of mother’s/father’s mental and emotional health, in general?”"
  - ACEs counted (6 household-level): divorce/separation, parent death, parent jail, domestic violence witnessed, lived with someone mentally ill/suicidal/severely depressed, lived with someone with alcohol/drug problem.
  - Food: "sometimes we could not afford enough to eat" or "often we could not afford enough to eat". Neighbourhood: "somewhat or definitely disagree" to safe neighbourhood, or ever "victim of violence or witnessed violence in neighborhood."
  - More complex CSHCN: qualifies "on one or more of the four screening criteria addressing elevated need or use of specialized services, therapies, or functional limitations"; "less complex" = managed primarily through prescription medication.
- Cutoff philosophy: "We used dichotomous high/low cutoff scores for each measure"; "a conservative approach that erred on the side of positive predictive value".
- Three scoring options: domain count (0-3), eight mutually exclusive domain combinations, cumulative count of the 12 risks (0 to 5+).
- **Prevalence by number of domains (all children 0-17, 2016-2018):** 0 domains 36.3%, 1 domain 34.9%, 2 domains 20.0%, 3 domains 8.8% (TABLE-RECONSTRUCTED; consistent with the text: "28.8% of all children and 46% of publicly insured children experienced risks on 2 or more ICRI domains, and 8.8% of all US children had risks on all 3 domains" and "Experienced 1+ ICRI criteria 63.7%"). Publicly insured, all three domains: 16.2% (state range 9.0%-25.7%).
- Any risk within each domain: MHR 33.6%, SHR 28.2%, RHR 39.5% (TABLE-RECONSTRUCTED, medium confidence: the three value pairs appear in domain order but the row labels are displaced in the extracted text).
- Flourishing by domain count (CFI, 2016-2017 data, ages 6 months-17): 0 domains 61.8% (aOR 4.81, 3.98-5.81), 1 domain 48.5% (3.08), 2 domains 34.9% (1.84), 3 domains 21.2% (ref). First and last confirmed in text ("61.8% vs 21.2%; aOR: 4.81, 95% CI 3.98-5.81"); middle rows TABLE-RECONSTRUCTED. All US children meeting CFI criteria: 47.8%.
- School engagement/readiness: "80.6% vs 43.8%; aOR 4.87, 95% CI 4.11-5.78" (no risks vs all three domains).
- Not deterministic: "38.2% of children with no ICRI risks did not meet flourishing criteria"; "21.2% of these children still met flourishing criteria."
- The abstract says "Nearly two-thirds of children (64.3%) with MHR also experienced SHR and/or RHR"; the discussion says "63.4%". The paper is inconsistent with itself.

**Bethell CD, Garner AS, Gombojav N, Blackwell C, Heller L, Mendelson T. "Social and Relational Health Risks and Common Mental Health Problems Among US Children." Child Adolesc Psychiatr Clin N Am 2022;31(1):45-70. DOI 10.1016/j.chc.2021.08.001.** (https://cahmi.org/docs/default-source/resources/1-s2-0-s1056499321000791-main.pdf ; VERIFIED-DIRECT for quotes; author list and volume/pages are from memory of the citation and NOT VERIFIED - the PDF text I read shows only "Bethell et al").

- Data: "combined 2016 to 2019 National Survey of Children’s Health (NSCH; n = 131,774)", ages 3-17.
- Same four SHR and four RHR measures as above. Scoring: "count variables indicating whether a child experienced 0, 1, or 2 to 4 of the SHR and RHR" and a 4-level combination (both / SHR only / RHR only / neither).
- "The prevalence of MEB among US children ages 3 to 17 years was 21.8% and varied 4-fold (15.1%–60.4%, P<.001)"; "Nearly 70% (67.6%) of US children ages 3 to 17 years with MEB experienced RHR and/or SHR versus 49.3% for children without MEB."; "RHR were more common than SHR among children with MEB (56% vs 42.5%, P<.001)."; "Serious economic hardship was the most prevalent SHR (31.7%) and having 2 or more household level ACEs was the most prevalent RHR (28.5%)".

**Note on a URL supplied with the task.** https://pmc.ncbi.nlm.nih.gov/articles/PMC9992899 is not a Bethell paper. It is Brochier A et al., "A cross-sectional study of relationships between social risks and prevalence and severity of pediatric chronic conditions", BMC Pediatr 2023;23:115 (seven social risk factors, no flourishing outcome). (VERIFIED-FETCH)

---

## Part D. Methodology guidance

### 6. Item nonresponse, legitimate skips, redundancy

**U.S. Census Bureau, 2023 National Survey of Children's Health Methodology Report (dated 2025-01-31).** https://www2.census.gov/programs-surveys/nsch/technical-documentation/methodology/2023-NSCH-Methodology-Report.pdf (VERIFIED-DIRECT)

- Four official missing types: "(.L) Legitimate Skip – The item is not applicable to the respondent, as determined by a previous answer to a root question."; "(.M) Missing in Error – The value is missing due to respondent or system errors, or the respondent did not provide a valid answer."; "(.N) Not in Universe – The item was not included on the respondent’s age-appropriate version of the topical questionnaire."; "(.D) Suppressed for Confidentiality – The value is suppressed in order to protect respondent confidentiality."
- Edit rules: "The value for an item that is not in universe is set to ‘.N’." (the instrument is one of "T1, T2, or T3"); "The value for an item that is in universe but not on path is set to ‘.L’."; "If an item is in universe (does not equal .N), is on path (does not equal .L), but does not hold a valid value, that item is missing in error, identified as ‘.M’."
- Item nonresponse is low: "Across all survey items, more than 98% of response opportunities produced a valid response. Items that require a write-in response, that require respondents to follow a skip pattern, and are near the end of the survey tend to have higher nonresponse." Lowest item response rates (Table 7) include HEMOPHILIA 81.0%, SICKLECELL 83.1%, THALASSEMIA 84.8%, then K2Q35A_1_YEARS, BLOOD_OTHER, SPCSERVMO, K4Q37, BMICLASS, Adult 2 items, birth-weight items, ACE6/ACE8/ACE10 at roughly 92-96% (TABLE-RECONSTRUCTED for the exact pairing of variable and rate).
- Imputation: "Tenure, sex, race, and Hispanic origin were imputed using hot-deck imputation. Adult 1 education, household size, and poverty ratio were imputed using sequential regression imputation methods."
- FPL: "Using sequential regression imputation methods, FPL is multiply imputed and contains six versions or implicates. The public use file includes all six imputed values for FPL [FPL_I1-FPL_I6]. The primary motivation for the multiple imputation is to allow interested researchers to appropriately account for uncertainty in estimates using FPL that is hidden when using a single implicate." and "19.2% of respondents do not provide sufficient information to deduce the poverty status from survey responses alone. These cases are identified with FPL_IF."

**NSCH Comprehensive Analytic Guide (HRSA MCHB; current edition headed "2025 National Survey of Children’s Health", dated 2026-10-01).** https://www2.census.gov/programs-surveys/nsch/technical-documentation/methodology/NSCH-Analytic-Guide.pdf (VERIFIED-DIRECT)

- "For other variables not used in weighting, item missingness is generally less than 5% but can compound in multivariable analysis including construction of multi-item indices. There are several options for handling missing data, such as imputation discussed above (see IVEware), complete case analysis, or use of a missing indicator. The latter is least desirable because distributions are incorrect and often bias effect estimates for non-missing categories".
- "Complete case analysis is superior to missing indicators but is still prone to bias when missingness varies by observed characteristics."
- "A “complete-case” analysis ... assumes that data are missing completely at random ... and will reduce sample size and often bias estimates when there is a substantive amount of missing data (typically considered as more than 5%)."
- "approximately 20% of the annual NSCH sample is missing one or more components of FPL"; "Using only a single imputation, particularly with a large amount of missing data, incorrectly assumes certainty in the imputation ... and will produce standard errors that are too low".
- Multi-item indices: "another option involves only excluding cases when all items are missing by using available data to impute an index value. This is the approach that is implemented for Title V National Performance and Outcome Measures."
- Age-restricted items are to be analysed as a subpopulation ("variables only available for a certain population"), not imputed. The guide's "missing indicator" warning concerns true nonresponse; it gives no advice on turning legitimate skips into model features.

**Practice in the literature.** Bethell 2022 (both papers): "Missing value rates were less than 3% for any individual item used in the study, which is well under the suggested 5%-10%." (VERIFIED-DIRECT) Ghandour et al., Acad Pediatr 2021, DOI 10.1016/j.acap.2021.02.019: "Missing data ranged from 0%-2.5% across outcomes."; "multiply imputed missing data on household income-to-poverty ratio (18.6%)"; "This level of missingness is generally considered inconsequential." (https://pmc.ncbi.nlm.nih.gov/articles/PMC10947794 ; VERIFIED-FETCH) Kwon 2024: "For other sociodemographic variables with >0.5% missing data, we created a missing category." (VERIFIED-FETCH)

**Numeric codes 90/95/96/99 in the DRC CSV.** No opened official document maps the numeric codes to .N/.L/.D/.M. The only opened statements are from secondary users: Arcos-Argudo treat 90, 95, 97, 98, 99 as nonsubstantive; Tawiah treat 90, 95, 96, 99 as missing. The DRC codebook page (https://www.nschdata.org/learn-about-the-nsch/nsch-codebooks) offers 2023 SPSS/SAS/Stata codebooks behind JavaScript buttons and says nothing about codes. Mapping of 90 = not in universe, 95 = legitimate skip, 96 = suppressed, 99 = missing in error: NOT VERIFIED from an official source (plausible by one-to-one correspondence with the four Census types).

**Redundancy of derived indicators with source items.** No official guidance that states this as a modelling warning was found (NOT VERIFIED as a documented recommendation). What is documented:
- The CAHMI content map says derived measures are built from survey items ("The definition of all measures can be found in the 2023 NSCH codebook"). (VERIFIED-DIRECT)
- ICRI authors screened for redundancy among their 12 measures: "The 12 ICRI measures were not statistically redundant. ... one correlation was large (r = 0.596; “more complex CSHCN” and “2+ chronic conditions”)"; latent SHR-RHR correlation r = 0.88, RHR-MHR r = 0.78. (VERIFIED-DIRECT)
- Arcos-Argudo's top 15 list contains item/recode pairs and nested indices together (K8Q31 with DiffCare_23, K8Q32 with bother_23, MedRiskct_23 with MedRisk2more_23 and RiskCombo_23, CSHCNComplexExp_23 with CSHCNtype_23), with near-identical MI scores for the first pair (0.093315 vs 0.093271). The pairing is my inference from names and scores, not a statement in the paper.

### 7. Common-method (same-respondent) bias

- The NSCH is single-informant by design: "self-administered (on paper or online) by the parent or guardian of a randomly selected child" (Bethell 2019; VERIFIED-DIRECT). Outcome and predictors therefore come from the same respondent at the same time.
- Bethell 2019 limitations: "the flourishing measure used in this study was not meant to be definitive and may have overestimated flourishing, since reporting bias among parents tends to be positive"; "the CFI and FRCI have not yet been evaluated for clinical applications, nor are child self-report versions available."; "this study was cross-sectional and could not establish causal relationships". (VERIFIED-DIRECT)
- Bethell 2022 ICRI: "positive caregiver reporting bias may lower prevalence of risks." Appendix: "Due to the high positivity bias in parent response to this question". (VERIFIED-DIRECT)
- Ghandour 2021: "All NSCH data are parent-reported and may be subject to both recall and/or reporting bias." (VERIFIED-FETCH)
- Kwon 2024: "proxy-reported measures for screen time and psychological well-being could have caused measurement error." (VERIFIED-FETCH)
- Zhang & Reszka 2025: "all the information was provided by the children's caregivers, which could introduce bias." (VERIFIED-FETCH)
- Tawiah 2025 names "methodological circularity" between predictors and outcome. (VERIFIED-FETCH)
- No opened NSCH flourishing paper uses the terms "common method variance" or "shared method variance" or tests for it. Two targeted searches returned nothing. The explicit term is NOT VERIFIED in this literature; what is documented is positive parent-reporting bias and single-informant design.
- Differential item functioning for autistic children (Ross et al. 2023 via The Transmitter, section 2) is a related respondent-side measurement problem. (VERIFIED-FETCH, secondary)

---

## Implications for the project (my inferences, clearly not source statements)

1. The new dataset is the Arcos-Argudo benchmark. Their published ROC-AUC of about 0.85 and accuracy of about 0.77 with LR/RF and -1 imputation is the reference point to reproduce or beat; the earlier 0.63-0.66 AUC on the old 1,978-row file belongs to a different sample.
2. `flourishing_all4` mixes the 3-item CFI with one school-engagement item. `K7Q83_R` (homework) is the other half of the school-engagement measure and is excluded for that reason. Check that no other school-engagement or flourishing recode survived in the 150 predictors.
3. The strongest published predictors are parent-side relational variables (aggravation, parent-child connection, coping) and medical complexity. These are the same-respondent variables most exposed to reporting bias, so "important predictor" should not be worded as "cause" in the report.
4. The top-ranked features include source items together with their DRC recodes and nested risk indices. Feature-importance tables will split credit across duplicates unless they are grouped.
5. Official guidance calls missing-indicator coding the least desirable option for true nonresponse and recommends treating age-restricted items as subpopulations. The benchmark's single -1 marker merges not-in-universe, legitimate skip and nonresponse; that is a defensible contrast for an RQ2-style preprocessing comparison.
6. Because the sample is ages 6-17 only, T1-form (0-5) not-in-universe coding should be largely absent; this needs a local check.
