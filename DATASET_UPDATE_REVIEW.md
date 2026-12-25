# Review of the candidate strict dataset

> **Resolved, 25 December 2026.** The strict file was adopted as the final dataset, and its source and target rule are verified; see [README.md](README.md). The column and code audit requested at the end is in `data/strict_2023/` and `contract/`.

Compared local `nsch_2023_ml_ready_strict (1).csv` (SHA-256 `36bf8bfc0fc020435106f2d718cb7e5262c26fba12827854fd6228042adc4eab`) with the repository's `data/raw/nsch_2023_ml_ready_full.csv`. Both were read as text so response codes were not silently converted.

| Check | Repository extract | Candidate strict extract |
| --- | ---: | ---: |
| Rows | 1,978 | 32,934 |
| Columns | 811 | 155 |
| `flourishing_all4 = 0` | 1,064 | 13,944 |
| `flourishing_all4 = 1` | 914 | 18,990 |
| Literal blank cells | 0 | 0 |

All 155 candidate columns also occur in the repository extract, but in a different order. The candidate omits `SC_AGE_YEARS`, `FORMTYPE`, and the four school-age target question fields `K7Q82_R`, `K7Q83_R`, `K7Q84_R`, `K7Q85_R`. Thus its age range and target construction cannot be independently verified from this CSV alone.

The two `child_id` columns both begin at zero and identify rows **within their own extract**. They do not identify the same child across extracts. Matching all 153 non-ID, non-target columns found **1,415 identical feature rows**; these feature combinations were unique within each extract. Among those matches, the target stayed 0 for 683 rows and stayed 1 for 99, but changed **0 → 1 for 95** and **1 → 0 for 538**. Therefore **633 of the 1,415 matched rows have a changed label**. This is a substantial target revision, not just a larger row sample.

The matched rows in the repository extract all have `SC_AGE_YEARS` from 6 to 17. No 0–5-year row matched. This suggests an age restriction, but the candidate lacks age and form fields, so it does not prove the age of every candidate row.

The candidate still contains survey codes: `95` occurs in 40,760 non-ID cells, `96` in 31,242, and `99` in 44,231. These are literal counts, not verified missing-value counts. It also contains **18 exact duplicate feature columns** on the full candidate extract. Earlier deduplication, code-meaning tables, and preprocessing outputs were computed on the repository extract and must not be presented as audits of the candidate.

## Decision before modeling

Confirm the candidate's source and target definition with the course material or instructor. If adopted, store it under a versioned filename, generate a fresh column and code audit, revisit feature exclusions, and rerun every experiment from the new source. Preserve the old extract and results for traceability.
