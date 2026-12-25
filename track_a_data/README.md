# Track A: data and preprocessing

Tasks A1 to A7 of the [team plan](../docs/EKIP_CALISMA_PLANI.md): data dictionary, exclusions and leakage, data quality, the effect of single preprocessing decisions, the data workbook, report sections 3.1, 3.2, 4, 5.1 and 7.1, and slides 5 to 10 and 23.

## Run

From the repository root, after the setup in the [main README](../README.md):

```powershell
.venv\Scripts\python.exe -m track_a_data.code.run_all
.venv\Scripts\python.exe -m pytest track_a_data
.venv\Scripts\python.exe -m flourish.validate --track a
```

The first run trains 60 cross-validation runs and writes `Data.xlsx`. Later runs reuse both and take about half a minute; `--fresh` repeats everything. An interrupted run continues where it stopped.

`run_all` does not take the six screenshots of Appendix B (`figures/run_*.png`), because they need a Windows desktop and Excel. If the output of a step changes, take them again and then run `run_all`:

```powershell
powershell -ExecutionPolicy Bypass -File track_a_data\code\screenshots.ps1
```

## Results

| File in `results/` | Content |
| --- | --- |
| `data_dictionary.csv` | A1: label, role, type, codes, NA share and source page of all 155 columns |
| `exclusions.csv`, `feature_screening.csv` | A2: every excluded column with its reason; score of each feature when it is used alone |
| `data_quality.json`, `na_by_feature.csv`, `structural_na.csv`, `feature_blocks.csv` | A3: quality checks, missing cells by cause, feature blocks |
| `strategy_outputs.csv`, `fill_example.csv` | What S0 to S3 produce, and what they write for a child who never had special education |
| `strategy_effects.csv` | A4: difference between neighboring strategies per classifier and seed |
| `strategy_effects_summary.csv`, `classifier_gap.csv`, `strategy_effects_context.json`, `strategy_fold_metrics.csv` | A4: means over the seeds, LogReg against HistGB, and the fold scores behind them |
| `Data.xlsx` | A6: the workbook to hand in, about 25 MB. Not in Git; `data_xlsx_check.json` records its comparison with the source |
| `report_numbers.csv` | Every number that the report and the slides quote, with its file and field |
| `run_info.json` | Data checksum, contract version, commit, seed and library versions |

`inputs/feature_blocks.csv` is `05_feature_blocks.csv` from the research branch (`64dbdaf`). A test rebuilds the blocks from the data.

## Merging the report and the slides

- `report/report_sections.docx` uses the styles of the course template. Each main section has its own start number (3, 4, 5, 7), so the numbers stay right when other sections are inserted between them.
- Citations are keys such as `[Bethell2019]`. `report/references.csv` holds the entries and says what each source was checked for.
- Table A1 and Figs. A1 to A6 are in the appendix. The plan reserves no appendix numbers, so the other tracks should continue from Table A2 and Fig. A7.
- `report/slides_05_10.pptx` and `report/slide_23.pptx` use the plain Office theme. Paste them with "Use Destination Theme". Every slide has speaker notes with its sources.
- To change a sentence, edit `code/report_text.py` or `code/slides_text.py` and run `run_all`. Changes made in Word or PowerPoint are overwritten by the next run.
