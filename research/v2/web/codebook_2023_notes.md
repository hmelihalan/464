# 2023 NSCH derived indicators: official definitions and value labels

Research date: 2026-12-17. Everything below was read in the cited documents (downloaded and text-extracted locally with `pdftotext`; variable sections were located by searching for the variable names). Nothing is filled in from memory. Status tags: VERIFIED = read in the 2023 source; NEAREST-YEAR = read in another year's document; NOT FOUND.

All 101 requested variables were found in the 2023 single-year DRC codebook, so no NEAREST-YEAR fallbacks were needed.

## Sources

| Key | Document | URL | How obtained |
| --- | --- | --- | --- |
| S1 | CAHMI/DRC, "2023 National Survey of Children's Health. SPSS Codebook for Data Users: Child and Family Health Measures and Demographics, National Performance and Outcome Measures", file `CAHMI DRC 2023 NSCH SPSS Codebook_v1.1.pdf` (cover: "Version 1.1: September 2026"), 11.6 MB | https://www.nschdata.org/learn-about-the-nsch/nsch-codebooks (row "2023 National Survey of Children's Health (NSCH) Topical" -> "SPSS Codebook") | The page has no direct PDF link; the button is an ASP.NET form postback (`__EVENTTARGET = ctl00$ctl00$PageContent$PageContent$C002$repList$ctl02$btnSPSSCodebook`). Numeric codes 90/95/96/99 appear only in this SPSS edition. |
| S2 | Same codebook, SAS edition, `CAHMI DRC 2023 NSCH SAS Codebook_v1.1.pdf`, 10.8 MB | same page, "SAS Codebook" (`...ctl02$btnSASCodebook`) | Uses `.L .M .N .D` instead of numbers. |
| S3 | Same codebook, Stata edition, `CAHMI DRC 2023 NSCH STATA  Codebook_v1.1.pdf` | same page, "STATA Codebook" | Uses `.l .m .n .d`. |
| S4 | US Census Bureau, "2023 National Survey of Children's Health Methodology Report" | https://www2.census.gov/programs-surveys/nsch/technical-documentation/methodology/2023-NSCH-Methodology-Report.pdf | direct |
| S5 | US Census Bureau, "2023 NSCH Topical Frequencies" (dated October 6, 2025) | https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/NSCH_2023_Topical_Frequencies.pdf | direct |
| S6 | US Census Bureau, "2023 NSCH Topical Variable List" (74 pages; same document as `references/` in the repo) | https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Topical-Variable-List.pdf | direct |
| S7 | US Census Bureau, "2023 NSCH FAQs" | https://www2.census.gov/programs-surveys/nsch/technical-documentation/methodology/2023-NSCH-FAQs.pdf | direct |
| S8 | CAHMI, "Child and Family Health Measures Content Map, 2023 National Survey of Children's Health" | https://childhealthdata.org/docs/default-source/nsch-docs/2023-nsch-content-map_child-and-family-health-measures_cahmi.pdf | direct (loads, 1 page: list of indicator numbers and titles only) |
| S9 | CAHMI, "The Impact of Missing Values on Population Count Estimates in the NSCH" | https://childhealthdata.org/docs/default-source/nsch-docs/nsch_impact-of-missing-cases.pdf | direct (loads; about weighted counts, does not define 90/95/96/99) |

Other Census files seen in the directory listing but not needed: `methodology/NSCH-Analytic-Guide.pdf`, `codebook/2023-NSCH-Screener-Variable-List.pdf`, `source-and-accuracy/2023-NSCH-Source-and-Accuracy-Statement.pdf`.

Local copies and a per-variable verbatim extract (syntax + value labels) are in the same scratchpad folder: `<scratchpad>/digest.txt` (extract), `...\scratchpad\dl\cb2023_spss_clean.txt` (full SPSS codebook text), `...\scratchpad\dl2\` (Census documents).

---

## Question 1. Missing-value code convention (VERIFIED)

### 1a. General convention: 90 / 95 / 96 / 99 and SAS `.N / .L / .D / .M`

S1, section "Treatment of unknown/missing values", "Table 1. SPSS special missing value codes":

| SPSS numeric code (S1) | SAS code (S2, same table, same rows) | Category | Description (identical wording in S1 and S2) |
| --- | --- | --- | --- |
| 95 | `.L` | Legitimate skip | "The item is not applicable to the respondent, as determined by a previous answer to a root question." Second bullet: "Some questions were asked about children in the survey and then later excluded (set to 95) due to the indicator/measure denominator definition. ... the NSCH asked the question about current depression among all children 0-17 years; however, the denominator of the DRC measure is limited to children age 3-17. Children <3 years of age were set to 95." |
| 99 | `.M` | Missing in error | "The value is missing due to respondent or system errors, or the respondent did not provide a valid answer." |
| 90 | `.N` | Not in universe | "The item was not included on the respondent's age-specific topical questionnaire." |
| 96 | `.D` | Suppressed for confidentiality | "The value is suppressed in order to protect the privacy of the respondent/child." |

The correspondence 95=.L, 99=.M, 90=.N, 96=.D is not stated in a single sentence; it follows from the two editions of the same Table 1 (S1 numeric, S2 SAS letters, S3 Stata `.l .m .n .d`) having the same categories and descriptions. The introductory sentence in S1: "The 2023 NSCH SPSS data file includes special missing value codes for analysts who may wish to differentiate between different types of missing values as shown in Table 1."

Census confirmation of the letter codes (S4, "Edits" section): "The value for an item that is not in universe is set to `.N'." / "The value for an item that is in universe but not on path is set to `.L'." / "If an item is in universe (does not equal .N), is on path (does not equal .L), but does not hold a valid value, that item is missing in error, identified as `.M'." / "Suppressed values are identified as .D on the public-use data files." S4 also: "An item is not in universe if it is not included in the instrument the respondent received ... version of the topical instrument, T1, T2, or T3." S7 repeats the four definitions (calls `.D` "Cannot Disclose").

Geography (S4, Table 16): "To protect respondent confidentiality, CBSAFP_YN, METRO_YN, and MPC_YN are not reported in some states. If a variable or intersection of variables could be used to identify a geographic area within a state with a population under 250,000, reported values for that variable were replaced with ".D", indicating "Suppressed for Confidentiality"." S4 Table 15 also lists `SESPLANMO` "Suppressed if SESPLANYR > 2" and the breastfeeding/formula/solids day and week components as suppressed above a threshold. This supports the earlier project finding that 96 in those raw columns is disclosure suppression, not non-response.

### 1b. Important caveat: DRC derived variables do not always follow Table 1 literally

Read in the per-variable SPSS syntax (S1); the value label printed next to the code is what the code means for that variable:

- **Code 90 is also assigned by DRC by age**, not only inherited from the form: e.g. `IF SC_AGE_YEARS < 6 bullied_23 = 90.` with label `90 "Children age 0-5 years"`. `MedEmotion_23` uses `90 "Children age 0-2 years"` although the source items are on all forms (S2 codes the same cases `.L`).
- **Code 95 is used for denominator exclusions**: `95 "Children age 0-2 years"` (conditions, autism, ADHD), `95 "Children under 1 year old"` (`SpEducPln_23`), `95 "Children age less than year old or Children with no teeth"` (`TeethCond_23`), `95 "No mother reported in the household as a primary caregiver of the child"` (`MotherMH_23`), `95 "Did not have a health care visit"` (`RaiseConc_23`).
- **Code 96 on `ASDDrType_23` is not confidentiality suppression.** See 1c.
- **Code 0 is a real "not applicable" category** on several variables and is declared as user-missing in SPSS (`MISSING VALUES ...(0,...)`): `DailyAct_23`, `SpEdAge_23`, `SpSerAge_23`, `RaiseConc_23`, `BestChoice_23`, `DiscussOpt_23`, `DrCommR_23`, `CareCoorR_23`, `npmCareCoorR_23`, `qualnum4_23`. On `CSHCNtype_23`, `Diff2more_23`, `CareCoor_23`, `WCRIdomains_23`, the `*Riskct` counts, `ACEct_23`, `ACE6ctHH_23` code 0 is a valid (non-missing) category.

### 1c. Specific variables asked about

| Variable | Code | Official label (S1 VALUE LABELS) | Rule in syntax (S1) | SAS equivalent (S2) | Status |
| --- | --- | --- | --- | --- | --- |
| `ASDDrType_23` | 96 | "Never told that child has ASD" | `IF K2Q35A = 2 ASDDrType_23 = 96.` | `if K2Q35A = 2 then ASDDrType_23 = .L;` with label `.L = "Never told that child has autism/ASD or Children age 0-2 year"` | VERIFIED |
| `ASDDrType_23` | 95 | "Children age 0-2 year" | `IF SC_AGE_YEARS < 3 ASDDrType_23 = 95.` | `.L` | VERIFIED |
| `ASDDrType_23` | 99 | "Don't Know/Missing" | `RECODE K2Q35D ... (7=99)`; `IF K2Q35D=99 ASDDrType_23 = 99.`; `IF K2Q35D = 7 ASDDrType_23 = 99.` (raw K2Q35D 7 = "Don't Know", S6) | `if K2Q35D in (7,.M) then ASDDrType_23 = .M;` | VERIFIED |
| `MotherMH_23`, `MotherHSt_23` | 95 | "No mother reported in the household as a primary caregiver of the child" | `COMPUTE MotherMH_23 = 95.` then overwritten only if Adult 1 or Adult 2 is a biological/adoptive/step/foster mother (`A#_RELATION` in 1,2,4 and `A#_SEX` = 2). `IF MothPhyH_23 = 95 or MotherMH_23 = 95 MotherHSt_23 = 95.` | `.L` | VERIFIED |
| `FatherMH_23`, `FatherHSt_23` | 95 | "No father reported in the household as a primary caregiver of the child" | same logic with `A#_SEX` = 1 | `.L` | VERIFIED |
| `RaiseConc_23`, `BestChoice_23`, `DiscussOpt_23` | 95 | "Did not have a health care visit" | `IF S4Q01 = 2 RaiseConc_23 = 95.` (S4Q01 = saw a doctor/nurse/health professional in past 12 months; 2 = No) | `.L` (from raw item `.L`) | VERIFIED |
| same three | 0 | "No decisions needed" | `IF DECISIONS_R = 2 RaiseConc_23 = 0.` | 0 | VERIFIED |

S1 unweighted frequencies for `ASDDrType_23` (full 55,162 file): valid 1,977; "95 Children age 0-2 year" 9,469; "96 Never told that child has ASD" 43,415; "99 Don't Know/Missing" 301.

---

## Question 2. Variable table (all rows: 2023 SPSS codebook S1; status VERIFIED unless noted)

Reading notes:
- "Codes" lists every value label printed in the S1 `VALUE LABELS` block for that variable. Counts without labels are stated as such.
- "URL" gives the source key and the codebook section; the codebook has no per-section URL (see Sources, S1).
- Raw item response options in the "Derivation" column come from S1 syntax and, where quoted, S6.
- Age range is the indicator denominator stated in S1.

### 2.1 Parenting stress and coping

| Variable | Title (S1 variable label) | Derivation | Codes | Status | URL |
| --- | --- | --- | --- | --- | --- |
| `DiffCare_23` | "Parent felt child is much harder to care for than most children during the past month" | `RECODE K8Q31 (1=1)(2=2)(3=3)(4 thru 5=4)(99=99)`. K8Q31 raw: 1 Never, 2 Rarely, 3 Sometimes, 4 Usually, 5 Always (S6). Age 0-17. | 1 Never; 2 Rarely; 3 Sometimes; 4 Usually or always; 99 Missing | VERIFIED | S1 Ind. 6.14 |
| `bother_23` | "Parent felt that their child does things that bother them during the past month" | same recode of K8Q32. Age 0-17. | 1 Never; 2 Rarely; 3 Sometimes; 4 Usually or always; 99 Missing | VERIFIED | S1 Ind. 6.14 |
| `angry_23` | "Parent felt angry with child during the past month" | same recode of K8Q34. Age 0-17. | 1 Never; 2 Rarely; 3 Sometimes; 4 Usually or always; 99 Missing | VERIFIED | S1 Ind. 6.14 |
| `ParAggrav_23` | "Indicator 6.14: Children whose parents who felt stress from parenting during the past month" (section title: Parental aggravation) | `ParAgg_ct` = number of the three items above equal to 4 (usually/always). `>=1` -> 1; `0` -> 2; all three items 99 -> 99. Age 0-17. | 1 Parent usually/always feels aggravation from parenting; 2 Parent seldom feels aggravation from parenting; 99 Missing to all 3 items | VERIFIED | S1 Ind. 6.14 |
| `ParCoping_23` | "Indicator 6.16: Coping with day-to-day demands of raising children" | `RECODE K8Q30 (1=1)(2=2)(3 thru 4=3)(99=99)`. K8Q30 raw: 1 Very well, 2 Somewhat well, 3 Not very well, 4 Not well at all (S6). Age 0-17. | 1 Very well; 2 Somewhat well; 3 Not very well or Not very well at all; 99 Missing | VERIFIED | S1 Ind. 6.16 |

### 2.2 Whole Child Risk Index (WCRI)

S1: "This composite measure was developed from 12 health risk measures which were grouped into three domains of risks ... Over 60 survey items are used to construct this measure." "Individual domains were set to missing if the child had 3 or more missing health risk measures for that domain. Children with any missing domains were coded as missing." Denominator: children age 0-17. S1 notes it "was validated and presented in the previous publications as the 'Integrated Child Risk Index'" (Bethell et al., Acad Pediatr 2022;22(6):952-964).

| Variable | Title (S1 variable label) | Derivation | Codes | Status | URL |
| --- | --- | --- | --- | --- | --- |
| `MedRiskct_23` | "Count of medical health risks - 4 components, age 0-17 years" | `COUNT MedRiskct_23 = CSHCNComplex_23 Cond2moreExp_23 Diff1more_23 ChHlthStR_23 (1)`, i.e. number of: CSHCN with more complex needs; 2+ current/lifelong conditions; 1+ functional difficulties; fair/poor health. `IF missmedrisk>2 MedRiskct_23 = 99`. | 0 No risk; 1 Met 1 risk criteria; 2 Met 2 risk criteria; 3 Met 3 risk criteria; 4 Met 4 risk criteria; 99 Missing to more than 2 items | VERIFIED | S1 WCRI domain count |
| `MedRisk1more_23` | "Children who met 1 or more medical health risks from 4 risk components" | from `MedRiskct_23`: 0 -> 2; >0 -> 1; 99 -> 99 | 1 Met 1-4 risk criteria; 2 No risk; 99 Missing to more than 2 items | VERIFIED | S1 WCRI |
| `MedRisk2more_23` | "Children who met 2 or more medical health risks from 4 risk components" | from `MedRiskct_23`: 0 -> 1; 1 -> 2; >1 -> 3; 99 -> 99 | 1 No risk; 2 Met 1 risk; 3 Met 2-4 risk criteria; 99 Missing to more than 2 items | VERIFIED | S1 WCRI |
| `SocRiskct_23` | "Count of social health risks - 4 components, - at least 2 valid responses from 4 items" | `COUNT = FoodSit3R_23 ACEIncomeMissRentMort_23 NbhdViolSafe_23 ACE1more2Discrim_23 (1)`: sometimes/often could not afford enough to eat (FOODSIT 3-4); hard to cover basics somewhat/very often (ACE1 3-4) or missed rent/mortgage (MISSMORTGAGE=1); victim/witness of neighborhood violence (ACE7) or unsafe neighborhood; treated unfairly for race/ethnicity (ACE10) or health condition/disability (ACE11). `IF misssocrisk>2 ... = 99`. | 0 No risk; 1 Met 1 risk criteria; 2 Met 2 risk criteria; 3 Met 3 risk criteria; 4 Met 4 risk criteria; 99 Missing to more than 2 items | VERIFIED | S1 WCRI |
| `SocRisk1more_23` | "Children who experience 1 or more social health risks from 4 risk components, among children who have at least 2 valid responses from 4 items" | `RECODE SocRiskct_23 (1 thru 4=1)(0=2)(99=99)` | 1 1-4 risks; 2 No risks; 99 Missing to more than 2 items | VERIFIED | S1 WCRI |
| `SocRisk2more_23` | "Children who experience 2 or more social health risks from 4 risk components, ..." | `RECODE SocRiskct_23 (2 thru 4=3)(1=2)(0=1)(99=99)` | 1 No risks; 2 1 risk; 3 2-4 risks; 99 Missing to more than 2 items | VERIFIED | S1 WCRI |
| `RelHlthRiskct_23` | "Number of relational health risks- among children who have at least 2 valid responses from 4 items" | `COUNT = ACE2more6HHR_23 PrimCareMH1R_23 ParAggrav_23 ParCoping_EmSupp_23 (1)`: 2+ of six household ACEs; any caregiver in fair/poor mental health; parent usually/always aggravated; parent coping not well or no emotional support. `IF missrelrisk>2 ... = 99`. | 0 No risk; 1 1 risk; 2 2 risks; 3 3 risks; 4 4 risks; 99 Missing to more than 2 items | VERIFIED | S1 WCRI |
| `RelHlthRisk1more_23` | "Children who experience 1 or more relational health risks from 4 risk components, ..." | `RECODE RelHlthRiskct_23 (1 thru 4=1)(0=2)(99=99)` | 1 1-4 risks; 2 No risks; 99 Missing to more than 2 items | VERIFIED | S1 WCRI |
| `RelHlthRisk2more_23` | "Children who experience 2 or more relational health risks from 4 risk components, ..." | `RECODE RelHlthRiskct_23 (2 thru 4=3)(1=2)(0=1)(99=99)` | 1 No risks; 2 1 risks; 3 2-4 risks; 99 Missing to more than 2 items | VERIFIED | S1 WCRI |
| `WCRIdomains_23` | "Whole Child Risk Index: number of risk domains - 3 domains: medical, social health and relational health risks" | `COUNT = MedRisk1more_23 SocRisk1more_23 RelHlthRisk1more_23 (1)`; 99 if any of the three is 99 | 0 Not qualifying on any domains; 1 1 domain; 2 2 domains; 3 3 domains; 99 Missing to any domain | VERIFIED | S1 WCRI domain count |
| `RiskCombo_23` | "Combination of Whole Child Risk Index domains - medical, social and relational health risks" | mutually exclusive combinations of `MedRiskct_23>0`, `SocRiskct_23>0`, `RelHlthRiskct_23>0`; 99 if any count is 99 | 1 Not qualifying for all 3 risk domains (= no domain); 2 Medical Health Risk (MHR) domain only; 3 Social Health Risk (SHR) domain only; 4 Relational Health Risk (RHR) domain only; 5 MHR and SHR, not RHR; 6 MHR and RHR, not SHR; 7 SHR and RHR, not MHR; 8 All 3 risk domains; 99 Missing to any domain | VERIFIED | S1 WCRI domain combinations |

### 2.3 Conditions, functional difficulties, CSHCN

| Variable | Title (S1 variable label) | Derivation | Codes | Status | URL |
| --- | --- | --- | --- | --- | --- |
| `MEDB10ScrQ5_23` | "Indicator 2.10: Children with mental, emotional, developmental or behavioral problems, age 3-17 years" | 1 if `mhneeds_23 = 1` or `anyMEDB10 > 0` (any of 10 current conditions: Tourette, anxiety, depression, behavioral/conduct, developmental delay, intellectual disability, speech/language, learning disability, autism/ASD, ADD/ADHD); 2 otherwise; `IF SC_AGE_YEARS<3 ... = 95`. Denominator age 3-17. | 1 Child has 1 or more MEDB problems, and/or qualifies on CSHCN Screener emotional, behavioral or developmental criteria; 2 Child does not currently have mental, emotional, developmental, or behavioral problems; 95 Children age 0-2 years; 99 Missing to all | VERIFIED | S1 Ind. 2.10 |
| `CondCnt_23` | "Number of current health conditions reported from a list of 24" | `COUNT` of 22 condition variables equal to 3 ("Currently has condition"): allergies, autoimmune, asthma, blood, palsy, CystFib, Type2diabetes, DownSynd, FASD, seizure, heart, headache, tourette, anxiety, depress, behavior, DevDelay, intdisab, speech, learning, autism, ADHD; plus 1 if `hearing_23 = 1`, plus 1 if `vision_23 = 1`. 99 only if every component is missing/not applicable. Age 0-17. | integer count 0-24 (no value labels printed); 99 = missing to all (from syntax) | VERIFIED | S1 Ind. 1.9 |
| `Cond2more_23` | "Indicator 1.9: Number of current or lifelong health conditions reported from a list of 24 health conditions" | from `CondCnt_23`: 0 -> 1; 1 -> 2; >=2 -> 3; 99 -> 99 | 1 None; 2 1 health condition; 3 2 or more health conditions; 99 Missing to all | VERIFIED | S1 Ind. 1.9 |
| `cntdiff` | "Number of functional difficulties reported from list of 12 different difficulties asked in the survey" | `COUNT cntdiff = DiffBreath_23 DiffSwall_23 DiffDigest_23 DiffPain_23 DiffHands_23 DiffCoor_23 DiffMem_23 DiffWalk_23 DiffDress_23 DiffErrand_23 hearing_23 vision_23 (1)`; 99 only if all are missing/not asked. Items differ by age form (hands/coordination 0-5; memory/walking/dressing 6-17; errands 12-17). | integer count 0-12 (no value labels printed); 99 = missing to all (from syntax) | VERIFIED | S1 Ind. 1.10 |
| `Diff2more_23` | "Indicator 1.10: Number of functional difficulties reported from a list of 12 difficulties" | from `cntdiff`: 0 -> 0; 1 -> 1; >1 -> 2; 99 -> 99. Age 0-17. | 0 Does not have any difficulties; 1 One functional difficulty; 2 Two or more functional difficulties; 99 Missing to all | VERIFIED | S1 Ind. 1.10 |
| `DiffMem_23` | "Children who have serious difficulty concentrating, remembering, or making decisions because of a physical, mental, or emotional condition, age 6-17 years" | `COMPUTE DiffMem_23 = MEMORYCOND.` `IF SC_AGE_YEARS < 6 DiffMem_23 = 90.` | 1 Yes; 2 No; 99 Missing; 90 Children age 0-5 years | VERIFIED | S1 Ind. 1.10 |
| `rxmeds_23` | "Children qualifying on the CSHCN Screener prescription medication criteria" | default 2; 1 if `SC_K2Q10 = 1 and SC_K2Q11 = 1 and SC_K2Q12 = 1` | 1 Yes; 2 No | VERIFIED | S1 Ind. 1.11 |
| `serve_23` | "Children qualifying on the CSHCN Screener for elevated use of services criteria" | default 2; 1 if `SC_K2Q13 = 1 and SC_K2Q14 = 1 and SC_K2Q15 = 1` | 1 Yes; 2 No | VERIFIED | S1 Ind. 1.11 |
| `func_23` | "Children qualifying on the CSHCN Screener functional limitations criteria" | default 2; printed syntax: `IF ((SC_K2Q16 = 1) and (SC_K2Q18 = 1) and (SC_K2Q18 = 1)) func_23 = 1.` (SC_K2Q18 appears twice and SC_K2Q17 does not appear, as printed) | 1 Yes; 2 No | VERIFIED | S1 Ind. 1.11 |
| `therapy_23` | "Children qualifying on the CSHCN Screener specialized therapy criteria" | default 2; 1 if `SC_K2Q19 = 1 and SC_K2Q20 = 1 and SC_K2Q21 = 1` | 1 Yes; 2 No | VERIFIED | S1 Ind. 1.11 |
| `mhealth_23` | "Children qualifying on the CSHCN Screener ongoing emotional, developmental or behavioral criteria for which treatment or counseling is needed" | default 2; 1 if `SC_K2Q22 = 1 and SC_K2Q23 = 1` | 1 Yes; 2 No | VERIFIED | S1 Ind. 1.11 |
| `CSHCN_23` | "Indicator 1.11: Children with special health care needs" | `qualnum_23` = number of the five screener criteria above equal to 1; 0 -> 2; >0 -> 1. Age 0-17. | 1 Children with special health care needs (CSHCN); 2 Non-CSHCN | VERIFIED | S1 Ind. 1.11 |
| `qualnum4_23` | "Number of CSHCN Screener criteria CSHCN met" | `RECODE qualnum_23 (4 thru 5=4)(else=copy)` | 1 1 criteria; 2 2 criteria; 3 3 criteria; 4 4 or 5 criteria; 0 Non-CSHCN (declared missing: `MISSING VALUES qualnum4_23(0)`) | VERIFIED | S1 Ind. 1.11 |
| `mhneeds_23` | "Children with special health care needs who have ongoing emotional, behavioral or developmental issues for which treatment or counseling is needed" | `CSHCN_23 = 2` -> 3; CSHCN and `mhealth_23 = 2` -> 2; CSHCN and `mhealth_23 = 1` -> 1 | 1 Yes; 2 No; 3 Non-CSHCN | VERIFIED | S1 Ind. 1.11 |
| `CSHCNtype_23` | "Children with specific types of special health care needs based on CSHCN screening criteria" | from `func_23`, `rxmeds_23`, `serve_23`, `therapy_23`, `mhealth_23`; default 0 | 0 Non-CSHCN (no qualifying health needs on CSHCN Screener); 1 CSHCN - Functional limitations (alone or in combination with other qualifying needs); 2 CSHCN - Prescription medication only (no other qualifying needs on CSHCN Screener); 3 CSHCN - Above-routine use of services or use of specialized services (no other qualifying needs on CSHCN Screener); 4 CSHCN - Prescription medication AND above-routine use of services | VERIFIED | S1 Ind. 1.11 |
| `CSHCNComplex_23` | "Complexity of health care needs" | `RECODE CSHCNtype_23 (0=3)(1=1)(2=2)(3=1)(4=1)` | 1 CSHCN with more complex health needs; 2 CSHCN with less complex health needs; 3 Non-CSHCN | VERIFIED | S1 Ind. 1.11 |
| `CSHCNExpanded_23` | "Children who meet the expanded criteria for special health care needs" (Indicator 1.11a) | default 2; 1 if `SC_CSHCN=1` or (1+ conditions AND 1+ functional difficulties). S1: "In 2025, MCHB slightly broadened the definition of CSHCN". Age 0-17. | 1 Meets expanded CSHCN criteria; 2 Does not meet expanded CSHCN criteria | VERIFIED | S1 Ind. 1.11a |
| `CSHCNComplexExp_23` | "Complexity of special health care needs (expanded CSHCN criteria)" | default 4; 1 if any screener criterion met; 2 if prescription medication only; 3 if `SC_CSHCN=2` and 1+ conditions and 1+ difficulties | 1 CSHCN with more complex needs based on the CSHCN Screener; 2 CSHCN with less complex needs based on the CSHCN Screener; 3 Does not meet CSHCN Screener criteria but has 1 or more conditions AND 1 or more functional difficulties; 4 Does not meet either CSHCN Screener or expanded CSHCN criteria | VERIFIED | S1 Ind. 1.11a |
| `DailyAct_23` | "Indicator 1.12: Children whose health conditions consistently and often greatly affect their daily activities during the past 12 months among children who have any condition" | from HCABILITY (1 = "This child does not have any health conditions", 2 Never, 3 Sometimes, 4 Usually, 5 Always; S6) and HCEXTENT (1 Very little, 2 Somewhat, 3 A great deal): HCABILITY=1 -> 0; =2 -> 1; =3 or HCEXTENT in (1,2) -> 2; HCABILITY in (4,5) or HCEXTENT=3 -> 3; both 99 -> 99. Denominator: age 0-17 with any condition. | 0 Do not have any health conditions (declared missing); 1 Daily activities never affected; 2 Daily activities moderately affected some of time; 3 Daily activities consistently affected, often a great deal; 99 Missing to both items | VERIFIED | S1 Ind. 1.12 |

### 2.4 Individual conditions and severity (all: denominator age 3-17; children under 3 coded 95)

Pattern for a condition `X_23` with raw items `A` (ever told), `B` (currently): `A = 2` -> 1; `A = 1 and B = 2` -> 2; `A = 1 and B = 1` -> 3; `A = 99 or B = 99` -> 99; `SC_AGE_YEARS < 3` -> 95.
Pattern for severity with raw item `C` (1 Mild, 2 Moderate, 3 Severe; S6): `C = 1` -> 2; `C in (2,3)` -> 3; condition variable in (1,2) -> 1; any of A/B/C = 99 -> 99; `SC_AGE_YEARS < 3` -> 95. Code 1 therefore covers both "never told" and "ever told, not current".

| Variable | Title (S1 variable label) | Derivation | Codes | Status | URL |
| --- | --- | --- | --- | --- | --- |
| `behavior_23` | "Children who currently have behavioral or conduct problems, age 3-17 years" | K2Q34A, K2Q34B | 1 Does not have condition; 2 Ever told, but does not currently have condition; 3 Currently has condition; 99 Missing; 95 Children age 0-2 years | VERIFIED | S1 Ind. 1.9 |
| `BehavSev_23` | "Parent-rated severity of child's current behavioral or conduct problems, age 3-17 years" | K2Q34C + `behavior_23` | 1 Does not currently have condition; 2 Current condition, rated mild; 3 Current condition, rated moderate/severe; 99 Missing; 95 Children age 0-2 years | VERIFIED | S1 "Severity of current or lifelong conditions" |
| `ADHD_23` | "Children who currently have Attention Deficit Disorder (ADD) or Attention-Deficit Hyperactivity Disorder (ADHD), age 3-17 years" | K2Q31A, K2Q31B | same 1/2/3/99/95 as `behavior_23` | VERIFIED | S1 Ind. 1.9 |
| `ADHDind_23` | "Indicator 2.7: Children who currently have Attention Deficit Disorder (ADD) or Attention-Deficit Hyperactivity Disorder (ADHD), age 3-17 years" | identical rule to `ADHD_23` (K2Q31A, K2Q31B) | 1 Does not currently have condition; 2 Ever told, but does not currently have condition; 3 Currently has condition; 99 Missing; 95 Children age 0-2 years | VERIFIED | S1 Ind. 2.7 |
| `ADHDSev_23` | "Parent-rated severity of child's current ADD/ADHD, age 3-17 years" | K2Q31C + `ADHD_23` | 1 Does not currently have condition; 2 Current condition, rated mild; 3 Current condition, rated moderate/severe; 99 Missing; 95 Children age 0-2 years | VERIFIED | S1 Severity section |
| `ADHDSevInd_23` | "Indicator 2.7a: Parent-rated severity of current ADD/ADHD, age 3-17 years" | identical rule to `ADHDSev_23` | 1 Does not currently have condition; 2 Current condition, rated mild; 3 Current condition, rated moderate or severe; 99 Missing; 95 Children age 0-2 years | VERIFIED | S1 Ind. 2.7a |
| `ADHDMed_23` | "Indicator 2.7b: Children currently taking medication for ADD/ADHD, age 3-17 years" | K2Q31D=1 -> 1; =2 -> 2; any of K2Q31A/B/D = 99 -> 99; `K2Q31A = 2 or (K2Q31A = 1 and K2Q31B = 2)` -> 3; age<3 -> 95 | 1 Currently has condition and taking medication; 2 Currently has condition but not taking medication; 3 Does not currently have condition; 99 Missing; 95 Children age 0-2 year | VERIFIED | S1 Ind. 2.7b |
| `ADHDBehTreat_23` | "Indicator 2.7c: Received behavioral treatment for ADD/ADHD, age 3-17 years" (past 12 months) | same pattern with ADDTREAT | 1 Currently has condition and received behavioral treatment; 2 Currently has condition but did not receive behavioral treatment; 3 Does not currently have condition; 99 Missing; 95 Children age 0-2 year | VERIFIED | S1 Ind. 2.7c |
| `anxiety_23` | "Children who currently have anxiety problems, age 3-17 years" | K2Q33A, K2Q33B | 1/2/3/99/95 as `behavior_23` | VERIFIED | S1 Ind. 1.9 |
| `AnxietSev_23` | "Parent-rated severity of child's current anxiety, age 3-17 years" | K2Q33C + `anxiety_23` | 1/2/3/99/95 as `BehavSev_23` | VERIFIED | S1 Severity section |
| `depress_23` | "Children who currently have depression, age 3-17 years" | K2Q32A, K2Q32B | 1/2/3/99/95 as `behavior_23` | VERIFIED | S1 Ind. 1.9 |
| `DepresSev_23` | "Parent-rated severity of child's current depression, age 3-17 years" | K2Q32C + `depress_23` | 1/2/3/99/95 as `BehavSev_23` | VERIFIED | S1 Severity section |
| `learning_23` | "Children who currently have a learning disability, age 3-17 years" | K2Q30A, K2Q30B | 1/2/3/99/95 as `behavior_23` | VERIFIED | S1 Ind. 1.9 |
| `LearnSev_23` | "Parent-rated severity of child's current learning disability, age 3-17 years" | K2Q30C + `learning_23` | 1/2/3/99/95 as `BehavSev_23` | VERIFIED | S1 Severity section |
| `DevDelay_23` | "Children who currently have developmental delay, age 3-17 years" | K2Q36A, K2Q36B | 1/2/3/99/95 as `behavior_23` | VERIFIED | S1 Ind. 1.9 |
| `DevDelSev_23` | "Parent-rated severity of child's developmental delay, age 3-17 years" | K2Q36C + `devdelay_23` | 1/2/3/99/95 as `BehavSev_23` | VERIFIED | S1 Severity section |
| `autism_23` | "Children who currently have autism or autism spectrum disorder including Asperger's Disorder, pervasive developmental disorder, age 3-17 years" | K2Q35A (ever told: 1 Yes, 2 No), K2Q35B (currently: 1 Yes, 2 No) | 1 Does not have condition; 2 Ever told, but does not currently have condition; 3 Currently has condition; 99 Missing; 95 Children age 0-2 years | VERIFIED | S1 Ind. 1.9 |
| `AutismInd_23` | "Indicator 2.8: Children who currently have autism or autism spectrum disorder including Asperger's Disorder, pervasive developmental disorder, age 3-17 years" | identical rule to `autism_23` | same as `autism_23` | VERIFIED | S1 Ind. 2.8 |
| `AutismSev_23` | "Parent-rated severity of child's current Autism/ASD, age 3-17 years" | `K2Q35C = 1` -> 2; `K2Q35C in (2,3)` -> 3; `autism_23 in (1,2)` -> 1; any of K2Q35A/B/C = 99 -> 99; age<3 -> 95 | 1 Does not currently have condition; 2 Current condition, rated mild; 3 Current condition, rated moderate/severe; 99 Missing; 95 Children age 0-2 years | VERIFIED | S1 Severity section |
| `ASDSevInd_23` | "Indicator 2.8a: Parent-rated severity of current autism or autism spectrum disorder, age 3-17 years" | identical rule to `AutismSev_23` | 1 Does not currently have condition; 2 Current condition, rated mild; 3 Current condition, rated moderate or severe; 99 Missing; 95 Children age 0-2 years | VERIFIED | S1 Ind. 2.8a |
| `ASDMed_23` | "Indicator 2.8b: Children currently taking medication for autism, ASD, Asperger's Disorder or PDD, age 3-17 years" | AUTISMMED=1 -> 1; =2 -> 2; any of K2Q35A/B/AUTISMMED = 99 -> 99; `K2Q35A = 2 or (K2Q35A = 1 and K2Q35B = 2)` -> 3; age<3 -> 95 | 1 Currently has condition and taking medication; 2 Currently has condition but not taking medication; 3 Does not currently have condition; 99 Missing; 95 Children age 0-2 year | VERIFIED | S1 Ind. 2.8b |
| `ASDBehTreat_23` | "Indicator 2.8c: Received behavioral treatment for autism, ASD, Asperger's Disorder or PDD, age 3-17 years" (past 12 months) | same pattern with AUTISMTREAT | 1 Currently has condition and received behavioral treatment; 2 Currently has condition but did not receive behavioral treatment; 3 Does not currently have condition; 99 Missing; 95 Children age 0-2 years | VERIFIED | S1 Ind. 2.8c |
| `ASDDrType_23` | "Indicator 2.8e: Type of doctor or other health care provider who was the first to tell that this child had autism, ASD, Asperger's Disorder or PDD, age 3-17 years" | `RECODE K2Q35D (1=1)(2=2)(3 thru 4=3)(5=4)(6=5)(7=99)`; K2Q35D raw (S6): 1 Primary Care Provider, 2 Specialist, 3 School Psychologist/Counselor, 4 Other Psychologist (Non-School), 5 Psychiatrist, 6 Other, 7 Don't Know; "Skip if K2Q35A=2". `IF K2Q35A = 2 ... = 96`; `IF SC_AGE_YEARS < 3 ... = 95`. Denominator: "Children age 3-17 years who have been diagnosed with autism/ASD". Note: it depends on ever told (K2Q35A), not on current status. | 1 Primary Care Provider; 2 Specialist; 3 Psychologist/Counselor (school or non-school); 4 Psychiatrist; 5 Other health care provider; 96 Never told that child has ASD; 99 Don't Know/Missing; 95 Children age 0-2 year | VERIFIED | S1 Ind. 2.8e |
| `MedEmotion_23` | "Indicator 2.9: Children who are taking medication for ADD/ADHD, ASD, difficulties with emotions, concentration, or behavior, age 3-17 years" | K4Q23 (medication for emotions/concentration/behavior, past 12 months) 99/2/1 copied, then `K2Q31D = 1` -> 1, `AUTISMMED = 1` -> 1; `IF SC_AGE_YEARS < 3 ... = 90` | 1 Yes; 2 No; 99 Missing; 90 Children age 0-2 years | VERIFIED | S1 Ind. 2.9 |
| `MentHCare_23` | "Indicator 4.4: Children who received needed treatment or counseling from a mental health professional during the past 12 months, age 3-17 years" | `COMPUTE MentHCare_23 = K4Q22_R.` `IF SC_AGE_YEARS < 3 ... = 95.` | 1 Yes, received mental health care; 2 No, but needed to see a mental health professional; 3 No, and did not need to see a mental health professional; 99 Missing; 95 Children age 0-2 years | VERIFIED | S1 Ind. 4.4 |

### 2.5 Family resilience, parent health, ACEs

| Variable | Title (S1 variable label) | Derivation | Codes | Status | URL |
| --- | --- | --- | --- | --- | --- |
| `TalkAbout_23` | "Family members talk together about what to do when the family faces problems" | `RECODE TALKABOUT (1=1)(2=2)(3 thru 4=3)(99=99)`; raw: 1 All of the time, 2 Most of the time, 3 Some of the time, 4 None of the time (S6). Age 0-17. | 1 All of the time; 2 Most of the time; 3 Some/None of the time; 99 Missing | VERIFIED | S1 Ind. 6.12 |
| `WrkToSolve_23` | "Family members work together to solve the problem when the family faces problems" | same recode of WKTOSOLVE | same | VERIFIED | S1 Ind. 6.12 |
| `strengths_23` | "Family members know we have strengths to draw on when the family faces problems" | same recode of STRENGTHS | same | VERIFIED | S1 Ind. 6.12 |
| `hopeful_23` | "Family members stay hopeful even in difficult times when the family faces problems" | same recode of HOPEFUL | same | VERIFIED | S1 Ind. 6.12 |
| `CtFamRes_23` | "Count of all of time and most of time responses" | `COUNT CtFamRes_23 = TalkAbout_23 WrkToSolve_23 strengths_23 hopeful_23 (1,2)`; all four 99 -> 99 | integer count 0-4 (no value labels printed); 99 = missing to all four | VERIFIED | S1 Ind. 6.12 |
| `FamResilience_23` | "Indicator 6.12: Family flourishing composite measure" (section title: Family resilience) | from `CtFamRes_23`: <=1 -> 1; 2-3 -> 2; 4 -> 3; 99 -> 99. Age 0-17. | 1 All or most of the time to 0-1 items; 2 All or most of the time to 2-3 items; 3 All or most of the time to all 4 items; 99 Missing to all 4 items | VERIFIED | S1 Ind. 6.12 |
| `MotherMH_23` | "Indicator 6.2: Mental health status of child's mother" | default 95; if Adult 1 is biological/adoptive/step/foster mother (`A1_RELATION` in 1,2,4 and `A1_SEX` = 2) use A1_MENTHEALTH, else if Adult 2 is, use A2_MENTHEALTH: 1-2 -> 1; 3 -> 2; 4-5 -> 3; 99 -> 99. Denominator: children 0-17 living with such a mother. | 1 Excellent or very good; 2 Good; 3 Fair or poor; 99 Missing; 95 No mother reported in the household as a primary caregiver of the child | VERIFIED | S1 Ind. 6.2 |
| `FatherMH_23` | "Indicator 6.2a: Mental health status of child's father" | same with `A#_SEX` = 1 | 1 Excellent or very good; 2 Good; 3 Fair or poor; 99 Missing; 95 No father reported in the household as a primary caregiver of the child | VERIFIED | S1 Ind. 6.2a |
| `MotherHSt_23` | "Indicator 6.3: Overall physical and mental health status of children's mothers" | `MothPhyH_23 = 1 and MotherMH_23 = 1` -> 1; any other valid combination -> 2; either 99 -> 99; either 95 -> 95 | 1 Physical & mental health BOTH excellent or very good; 2 One or both of physical & mental health are NOT excellent/very good; 99 Missing; 95 No mother reported in the household as a primary caregiver of the child | VERIFIED | S1 Ind. 6.3 |
| `FatherHSt_23` | "Indicator 6.3a: Overall physical and mental health status of children's fathers" | same with `FathPhyH_23`, `FatherMH_23` | 1 Physical & mental health BOTH excellent or very good; 2 One or both of physical & mental health are NOT excellent/very good; 99 Missing; 95 No father reported in the household as a primary caregiver of the child | VERIFIED | S1 Ind. 6.3a |
| `ACEincome_23` | "Adverse childhood experience: hard to cover the basics, like food or housing, on family's income" | `COMPUTE ACEincome_23 = ACE1.` | 1 Never hard to get by on family income; 2 Rarely hard to get by on family income; 3 Somewhat often hard to get by on family income; 4 Very often hard to get by on family income; 99 Missing | VERIFIED | S1 Ind. 6.13 |
| `ACEct_23` | "Number of adverse childhood experiences, of 10 asked about" | `COUNT ACEct_23 = ACEincome2_23 ACEdivorce_23 ACEdeath_23 ACEjail_23 ACEdomviol_23 ACEneighviol_23 ACEmhealth_23 ACEdrug_23 ACEdiscrim_23 ACEHealthDiscrim_23 (1)` (ACE1 somewhat/very often; ACE3-ACE11 = Yes); all ten 99 -> 99. Age 0-17. | integer count 0-10; labels printed: 0 No adverse childhood experiences; 99 Missing to all 10 items | VERIFIED | S1 Ind. 6.13 |
| `ACE2more_23` | "Indicator 6.13: Children experienced two or more adverse childhood experiences, of 10 items asked about" | `RECODE ACEct_23 (0=1)(1=2)(2 thru 10=3)(99=99)` | 1 No adverse childhood experiences; 2 Experienced 1 adverse childhood experience; 3 Experienced 2 or more adverse childhood experiences; 99 Missing to all 10 items | VERIFIED | S1 Ind. 6.13 |
| `nomACE2more_23` | "NOM: Percent of children, ages 0 through 17, who have experienced 2 or more Adverse Childhood Experiences" | `RECODE ACE2more_23 (3=1)(1 thru 2=2)(99=99)` | 1 Experienced 2 or more adverse childhood experiences; 2 Experienced 0-1 adverse childhood experience; 99 Missing to all 10 items | VERIFIED | S1 NOM: Adverse childhood experiences |
| `ACE6ctHH_23` | "Number of household-based adverse childhood experiences based on 6 household items" | `COUNT = ACEdivorce_23 ACEdeath_23 ACEjail_23 ACEdomviol_23 ACEmhealth_23 ACEdrug_23 (1)` (ACE3, ACE4, ACE5, ACE6, ACE8, ACE9); all six 99 -> 99 | integer count 0-6; labels printed: 0 No adverse childhood experiences; 99 Missing to all 6 items | VERIFIED | S1 Household-based ACEs |
| `ACE2more6HH_23` | "Children experienced one or more household-based adverse childhood experiences" | `RECODE ACE6ctHH_23 (0=1)(1=2)(2 thru 6=3)(99=99)` | 1 No household-based adverse childhood experiences; 2 Experienced 1 household-based ACE; 3 Experienced 2 or more household-based ACEs; 99 Missing to all 6 items | VERIFIED | S1 Household-based ACEs |

### 2.6 Services, school, daily life, care quality

| Variable | Title (S1 variable label) | Derivation | Codes | Status | URL |
| --- | --- | --- | --- | --- | --- |
| `frustrated_23` | "Indicator 4.20: Family often frustrated in efforts to get services for their children during the past 12 months" | `RECODE C4Q04 (3 thru 4=3)(else=copy)`; raw: 1 Never, 2 Sometimes, 3 Usually, 4 Always (S6). Age 0-17. | 1 Never frustrated; 2 Sometimes frustrated; 3 Always or usually frustrated; 99 Missing | VERIFIED | S1 Ind. 4.20 |
| `SpEducPln_23` | "Indicator 5.1: Children currently receive a special education or early intervention plan, age 1-17 years" | `COMPUTE = SESCURRSVC`; `K6Q15 = 2` (never had a plan) -> 2; `K6Q15 = 99` -> 99; age<1 -> 95 | 1 Yes; 2 No; 99 Missing; 95 Children under 1 year old | VERIFIED | S1 Ind. 5.1 |
| `SpEdAge_23` | "Indicator 5.1a: Age started special education or early intervention plan, age 1-17 years" | `RECODE SESPLANYR (0 thru 2=1)(3 thru 5=2)(6 thru 17=3)(99=99)`; `K6Q15 = 2` -> 0; `K6Q15 = 99` -> 99; age<1 -> 95. Denominator: children 1-17 who ever had a plan. | 0 Never received the services (declared missing); 1 At age less than 3 years old; 2 At age 3-5 years old; 3 At age 6-17 years old; 95 Children less than 1 year old; 99 Missing | VERIFIED | S1 Ind. 5.1a |
| `SpecServ_23` | "Indicator 4.11: Children currently receive special services to meet child's developmental needs such as speech, occupational or behavioral therapy" | `COMPUTE = K4Q38`; `K4Q36 = 2` (never received) -> 2; `K4Q36 = 99` -> 99. Age 0-17. | 1 Yes; 2 No; 99 Missing | VERIFIED | S1 Ind. 4.11 |
| `SpSerAge_23` | "Indicator 4.11a: Age start receiving special services to meet child's developmental needs such as speech, occupational or behavioral therapy" | `RECODE K4Q37 (0 thru 2=1)(3 thru 5=2)(6 thru 17=3)(99=99)`; `K4Q36 = 2` -> 0; `K4Q36 = 99` -> 99. Denominator: children 0-17 who ever received special services. | 0 Never received the services (declared missing); 1 At age less than 3 years old; 2 At age 3-5 years old; 3 At age 6-17 years old; 99 Missing | VERIFIED | S1 Ind. 4.11a |
| `bullied_23` | "Indicator 2.2: Children who are bullied, picked on, or excluded by other children during the past 12 months, age 6-17 years" | copy of BULLIED_R; age<6 -> 90 | 1 Never (in the past 12 months); 2 1-2 times (in the past 12 months); 3 1-2 times per month; 4 1-2 times per week; 5 Almost every day; 99 Missing; 90 Children age 0-5 years | VERIFIED | S1 Ind. 2.2 |
| `bully_23` | "Indicator 2.1: Children who bullied others, picked on them or excluded them during the past 12 months, age 6-17 years" | copy of BULLY; age<6 -> 90 | same seven codes as `bullied_23` | VERIFIED | S1 Ind. 2.1 |
| `argue_23` | "Indicator 2.5: Children who argue too much, age 6-17 years" | copy of K7Q70_R; age<6 -> 90 | 1 Always; 2 Usually; 3 Sometimes; 4 Never; 99 Missing; 90 Children age 0-5 years | VERIFIED | S1 Ind. 2.5 |
| `MakeFriend_23` | "Indicator 2.6: Difficulties making or keeping friends, age 6-17 years" | copy of MAKEFRIEND; age<6 -> 90 | 1 No difficulty; 2 A little difficulty; 3 A lot of difficulty; 99 Missing; 90 Children age 0-5 years | VERIFIED | S1 Ind. 2.6 |
| `ShareIdeas_23` | "Indicator 6.6: How well children share ideas or talk about things that really matter with their parents, age 6-17 years" | `RECODE K8Q21 (1=1)(2=2)(3 thru 4=3)(99=99)`; age<6 -> 90 | 1 Very well; 2 Somewhat well; 3 Not very well or Not very well at all; 99 Missing; 90 Children age 0-5 years | VERIFIED | S1 Ind. 6.6 |
| `PickyEat_23` | "Children who engaged in extremely picky eating in the past 12 months, age 6-17 years" | copy of ENGAGE_PICKY; age<6 -> 90 | 1 Yes; 2 No; 99 Missing; 90 Children age 0-5 years | VERIFIED | S1 "Eating- or body image-related behaviors, age 6-17 years" |
| `LowInterest_23` | "Children who had a low interest in food in the past 12 months, age 6-17 years" | copy of ENGAGE_INTEREST; age<6 -> 90 | 1 Yes; 2 No; 99 Missing; 90 Children age 0-5 years | VERIFIED | S1 same section |
| `ScreenTime_23` | "Indicator 6.10: Time spent in front of a TV, computer, cellphone or other electronic device watching programs, playing games, accessing the internet or using social media, not including schoolwork on most weekdays" | copy of SCREENTIME. Age 0-17. | 1 Less than 1 hour; 2 1 hour; 3 2 hours; 4 3 hours; 5 4 or more hours; 99 Missing | VERIFIED | S1 Ind. 6.10 |
| `BedTime_23` | "Indicator 6.24: Go to bed at the same time on weeknights" | `RECODE BEDTIME (4 thru 5=4)(else=copy)`; raw: 1 Always, 2 Usually, 3 Sometimes, 4 Rarely, 5 Never (S6). Age 0-17. | 1 Always; 2 Usually; 3 Sometimes; 4 Rarely or never; 99 Missing | VERIFIED | S1 Ind. 6.24 |
| `SchlMiss_23` | "Indicator 5.4: Missed school days, age 6-17 years" (illness or injury, past 12 months) | copy of K7Q02R_R; age<6 -> 90. S1: "The response category 'This child was not enrolled in school' was not included in the denominator." | 1 No missed school days; 2 1 - 3 days; 3 4 - 6 days; 4 7 - 10 days; 5 11 or more days; 6 This child was not enrolled in school (declared missing); 99 Missing; 90 Children age 0-5 years | VERIFIED | S1 Ind. 5.4 |
| `TeethCond_23` | "Indicator 1.2: Overall condition of children's teeth, age 1-17 years" | `RECODE K2Q01_D (1 thru 2=1)(3=2)(4 thru 5=3)(6=95)(99=99)`; raw 6 = "This child does not have any teeth [T1 only]" (S6); age<1 -> 95 | 1 Excellent or very good; 2 Good; 3 Fair or poor; 95 Children age less than year old or Children with no teeth; 99 Missing | VERIFIED | S1 Ind. 1.2 |
| `ChHlthSt_23` | "Indicator 1.1: Children's overall health status" | `RECODE K2Q01 (1 thru 2=1)(3=2)(4 thru 5=3)(99=99)` (excellent, very good, good, fair, poor). Age 0-17. | 1 Excellent or very good; 2 Good; 3 Fair or poor; 99 Missing | VERIFIED | S1 Ind. 1.1 |
| `nomChHlthSt_23` | "NOM: Percent of children, ages 0 through 17, in excellent or very good health" | `RECODE K2Q01 (1 thru 2=1)(3 thru 5=2)(99=99)` | 1 Excellent or very good; 2 Good, fair or poor; 99 Missing | VERIFIED | S1 NOM: Children's health status |
| `DrCommR_23` | "Satisfaction with communication among child's doctor and other health care providers" | K5Q30: 1 -> 1; 2 -> 2; 3-4 -> 3; 99 -> 99; `K5Q20_R = 3 or S4Q01 = 2` -> 0. K5Q30 raw: 1 Very satisfied, 2 Somewhat satisfied, 3 Somewhat dissatisfied, 4 Very dissatisfied (S6). | 0 Did not see more than one health care provider (declared missing); 1 Very satisfied; 2 Somewhat satisfied; 3 Somewhat dissatisfied or very dissatisfied; 99 Missing | VERIFIED | S1 Ind. 4.12e |
| `CareCoor_23` | "Indicator 4.12e: Medical Home Component: Effective care coordination, all children" | from three components: `CareHelp_23` (K5Q20_R, K5Q21, K5Q22), `DrComm_23` (K5Q30), `OthComm_23` (K5Q31_R, K5Q32). 2 if any component shows unmet need; 1 if all components are met/not needed/missing; 0 if no component needed; 99 only if all three are 99. "Children who did not see more than one health care provider (K5Q20_R=3 or S4Q01=2) were coded as not needing care coordination." Age 0-17. | 0 Did not need care coordination; 1 Received needed care coordination; 2 Did not receive needed care coordination; 99 Missing to all | VERIFIED | S1 Ind. 4.12e (syntax printed under Ind. 4.12) |
| `CareCoorR_23` | "Indicator 4.12e: Medical Home Component: Effective care coordination, among who needed" | same components, stricter missing rule: 99 if any component is 99 | 0 Did not need care coordination (declared missing); 1 Received all needed components of care coordination; 2 Did not receive needed care coordination; 99 Missing to any | VERIFIED | S1 "Effective care coordination, among children who needed it" |
| `npmCareCoorR_23` | "NPM: Percent of children, ages 0 through 17, who receive needed care coordination" | `COMPUTE npmCareCoorR_23 = CareCoor_23.` with `MISSING VALUES npmCareCoorR_23(0,95,99)`. Denominator: children 0-17 who needed care coordination. | 0 Did not need care coordination (declared missing); 1 Received needed care coordination; 2 Did not receive needed care coordination; 99 Missing to all | VERIFIED | S1 NPM: Care coordination |
| `DiscussOpt_23` | "Doctors discussed range of health care/treatment options" (component of Ind. 4.14 Shared decision-making) | `DECISIONS_R = 2` -> 0; DISCUSSOPT 1 -> 1; 2 -> 2; 3-4 -> 3; 99 -> 99; `S4Q01 = 2` -> 95. Raw scale: 1 Always, 2 Usually, 3 Sometimes, 4 Never (S6). Age 0-17. | 0 No decisions needed; 1 Always; 2 Usually; 3 Never/Sometimes; 99 Missing; 95 Did not have a health care visit | VERIFIED | S1 Ind. 4.14 |
| `RaiseConc_23` | "Doctors made it easy for parents to raise concerns or disagree with recommendations" | same pattern with RAISECONC | same six codes | VERIFIED | S1 Ind. 4.14 |
| `BestChoice_23` | "Doctors worked with parents to decide together health care/treatment options" | same pattern with BESTFORCHILD | same six codes | VERIFIED | S1 Ind. 4.14 |

S1 note on Ind. 4.14: the lead-in question DECISIONS_R was reworded in 2023 ("did you, another caregiver, or a health care provider need to make any decisions regarding this child's health care"), so "the prevalence estimates for children who needed decisions are not comparable with the 2022 NSCH".

---

## Question 3. Flourishing and school engagement (VERIFIED, S1 and S6)

### Indicator 2.4: Flourishing for children and adolescents, age 6-17 years (`flrish6to17_23`)

- Survey items (S1): "Survey instrument item numbers for children 6-11 years: G11a-c; for children 12-17 years: G11a-c. Variables in public use data file: K6Q71_R; K7Q84_R; K7Q85_R". Denominator: children age 6-17.
- S1: "For children age 6-17 years, three questions were asked that aimed to capture curiosity and discovery about learning, resilience, and self-regulation. The survey question asked, 'How often does this child: show interest and curiosity in learning new things (K6Q71_R), work to finish tasks they start (K7Q84_R), and (3) stay calm and in control when faced with a challenge (K7Q85_R)?' A response of 'Usually' or 'Always' to the question indicate the child meets the flourishing item criteria."
- Response options for all three raw items (S6): 1 = Always, 2 = Usually, 3 = Sometimes, 4 = Never. K7Q84_R and K7Q85_R are on T2 and T3 only ("If FORMTYPE in ("T2","T3")"); K6Q71_R is on T1, T2, T3.
- Component variables (S1): `curious6to17_23` = K6Q71_R, `finishes_23` = K7Q84_R, `resil6to17_23` = K7Q85_R, each with 1 Always, 2 Usually, 3 Sometimes, 4 Never, 90 "Children age 0-5 years", 99 Missing.
- Count: `COUNT flrsh6to17ct = finishes_23 resil6to17_23 curious6to17_23 (1,2).` Labels: 90 "Children age 0-5 years", 99 "Missing to all 3 items" (99 only if all three items are 99). Variable label: "Count of always/usually responses to flourishing Items, age 6-17 years". Values 0-3.
- Scoring: `RECODE flrsh6to17ct (0 thru 1 = 1) (2=2) (3=3) (else=copy) into flrish6to17_23.` Codes: 1 "Meets 0-1 flourishing items"; 2 "Meets 2 flourishing items"; 3 "Meets all 3 flourishing items"; 90 "Children age 0-5 years"; 99 "Missing to all 3 items".

### National Outcome Measure version (`nomFlrish6to17_23`, `nomFlrish6to17CSHCN_23`)

- Same three items. `COUNT nomFlrsh6to17ct = finishes_23 resil6to17_23 curious6to17_23 (1,2,99).` then 1 if the count is 3, else 2; 99 only if all three are 99; 90 if age<6. So a missing item counts as met.
- S1: "The composite measure is only considered missing if all components are missing. Therefore, children with a valid 'Usually' or 'Always' response to at least one item and the remainder of the items were missing are categorized as 'Met all flourishing items.'" and "Indicator 2.4 is scored differently than this NOM".
- Codes: 1 "Met all flourishing items"; 2 "Did not meet all flourishing items"; 90 "Children age 0-5 years"; 99 (printed label) "Missing to all 4 items". CSHCN version adds 95 "Non-CSHCN age 6-17 years" (`IF CSHCNExpanded_23 = 2 ... = 95`).
- S1 unweighted frequencies, `nomFlrish6to17_23`: met all 19,893 (59.7% of valid); did not meet 13,449 (40.3%); valid total 33,342; age 0-5 21,524; missing 296.

### Indicator 2.3: Flourishing for young children, age 6 months-5 years (`flrish0to5_23`)

- Items: K6Q70_R (affectionate and tender), K6Q73_R (bounces back quickly), K6Q71_R (interest and curiosity), K6Q72_R (smiles and laughs); components `tender_23`, `resil0to5_23`, `curious0to5_23`, `smile_23` with 1 Always, 2 Usually, 3 Sometimes, 4 Never, 90 "Children age 6-17 years", 95 "Children age <6 months", 99 Missing.
- `COUNT flrsh0to5ct = tender_23 resil0to5_23 curious0to5_23 smile_23 (1,2)`; `flrish0to5_23`: 1 "Meets 0-2 flourishing items"; 2 "Meets 3 flourishing items"; 3 "Meets all 4 flourishing items"; 90; 95; 99 "Missing to all 4 items".
- So `curious0to5_23` and `curious6to17_23` are both direct copies of K6Q71_R restricted to an age band. This confirms the project's observation that `curious0to5_23` equals the mandatory-exclusion item `K6Q71_R` for ages 0-5.

### Combined variable `flourish6mto17_23`

- Appears only in S1 Appendix A (unweighted frequency table), label "Child flourishing, age 6 months-17 years", categories "Meets 0-1 or 0-2 flourishing items", "Meets 2 or 3 flourishing items", "Meets all 3 or 4 flourishing items", 95 "Children age less than 6 months", 99 "Missing to all items". Its syntax is NOT FOUND in S1, S2 or S3.
- The project target name `flourishing_all4` does not occur in S1, S2 or S3 (searched for "all4" and "flourishing_all"): NOT FOUND. No DRC 6-17 flourishing measure uses four items; the 4-item measure is the 6 months-5 years one.

### Indicator 5.2: School engagement, age 6-17 years (`SchlEngage_23`)

- Items (S1): "Survey instrument item numbers for children 6-11 years: G11d-e; for children 12-17 years: G11d-e. Variables in public use data file: K7Q82_R; K7Q83_R". S6: K7Q82_R "Does this child care about doing well in school?"; K7Q83_R "Does this child do all required homework?"; both 1 Always, 2 Usually, 3 Sometimes, 4 Never; T2 and T3 only.
- Components: `cares_23` = K7Q82_R, `homework_23` = K7Q83_R (1 Always, 2 Usually, 3 Sometimes, 4 Never, 99 Missing, 90 "Children age 0-5 years").
- Scoring: `COMPUTE SchlEngage_23 = 2.` / `IF (K7Q82_R = 3 or K7Q82_R = 4) or (K7Q83_R = 3 or K7Q83_R = 4) SchlEngage_23 = 3.` / `IF K7Q82_R = 1 and K7Q83_R = 1 SchlEngage_23 = 1.` / `IF K7Q82_R = 99 and K7Q83_R = 99 SchlEngage_23 = 99.` / `IF SC_AGE_YEARS < 6 SchlEngage_23 = 90.`
- Codes: 1 "Always to both items"; 2 "Always or usually to one item or usually to both"; 3 "Sometimes or never to both or any item"; 99 Missing; 90 "Children age 0-5 years".
- School engagement is a separate indicator (section 5, Community and School Activities); it is not part of the DRC flourishing indicator.

---

## Question 4. 2023 NSCH sample size (VERIFIED)

- S4: "A total of 122,000 screener questionnaires were completed, and of those 70,187 were eligible for topical questionnaire follow-up. Of those topical-eligible households, 55,162 completed a topical interview." Table 5: "Screeners with Children 70,187; Completed Topicals 55,162". "The weighted Overall Response Rate for the 2023 NSCH was 35.8%." "Of the 70,187 screened households with children, 55,162 returned a complete or sufficient partial topical survey. In 2023, 88.0% of respondents completed the survey using the web instrument and 12.0% ... the paper instruments."
- S1: "The 2023 NSCH began June 2023 and continued until January 2024. A total of 55,162 surveys were completed nationally by parents/caregivers of children and youth (state range: 710 to 4,696)."
- By form type, unweighted (S5, variable FORMTYPE): T1 21,524 (39.0%); T2 15,241 (27.6%); T3 18,397 (33.4%). Forms are T1 = 0-5 years, T2 = 6-11, T3 = 12-17.
- Children aged 6-17: 15,241 + 18,397 = 33,638. The sum is my arithmetic; the same figure is printed in S1 Appendix B as "90 Children age 6-17 years 33638" (under `nomFlrish6mto5_23`), and "Children age 0-5 years 21524" appears under every 6-17 indicator.
- Other unweighted counts printed in S1: children age 0-2 years 9,469; `autism_23` = 3 "Currently has condition" 1,933; `autism_23` = 2 "Ever told, but does not currently have condition" 81.

---

## Notes for the project (interpretation, not quotation)

1. The project's CSV uses the SPSS numeric convention (90/95/96/99), so S1 is the matching codebook edition.
2. A fixed global rule "90 = form, 95 = skip, 96 = suppressed, 99 = non-response" is correct for raw Census items but not for every DRC `_23` variable; the per-variable label must be used (section 1b).
3. `autism_23` = 3 means "Currently has condition"; `autism_23` = 95 means the child is aged 0-2. This matches the project observation that the file is a sample of children with current autism plus under-3s.
4. In a sample restricted to children ever told they have autism, `ASDDrType_23` = 96 ("Never told that child has ASD") should not occur for children aged 3+; its presence or absence in the project file is worth checking.
5. Variables with a labelled code 0 that DRC treats as "not applicable" (section 1b) need the same structural-code handling as 90/95 in preprocessing.
6. `ADHD_23`/`ADHDind_23`, `ADHDSev_23`/`ADHDSevInd_23`, `autism_23`/`AutismInd_23`, `AutismSev_23`/`ASDSevInd_23` are built by identical rules (pairs differ only in label), so they are duplicates by construction.

## Not found / limits

- No direct, stable URL for the DRC codebook PDFs (form postback only).
- Syntax for `flourish6mto17_23`: NOT FOUND (frequency table only).
- `flourishing_all4`: NOT FOUND in any DRC or Census document read; it is not a DRC variable name.
- `CondCnt_23`, `cntdiff`, `CtFamRes_23`: no value labels printed (plain counts); `ACEct_23` and `ACE6ctHH_23` have labels only for 0 and 99.
- S1 Appendix A frequency tables were extracted with `pdftotext`; some tables came out with scrambled column order, so counts were quoted only where the row alignment was unambiguous.
- The 2022 and 2022-2023 codebooks were not needed and were not read.
