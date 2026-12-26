# Stage 8C — DAX measures and reconciliation

The package contains 91 reusable measures, a calculated frequency-band table, a DAX query for reconciliation, and independently executed Python/SQLite checks.

**Power BI execution is pending.** No PBIX/PBIP was present in the workspace and no Power BI engine was available to this session. The local checks do not establish that the DAX compiles or produces the expected values in Desktop. The reconciliation CSV leaves DAX values blank and marks them NOT RUN.

## Files

| File | Purpose |
|---|---|
| measures.dax | DAX Query View definitions for all measures |
| measures/ | Individual New measure expressions |
| measure_catalog.md | Formula, description and format for each measure |
| FrequencyBands.dax | Disconnected calculated table for frequency segments |
| Stage5Novelty.pq | Import the saved Stage 5 novelty statistics |
| experiment_analysis.md | Statistical methods and interpretation |
| implementation.md | Desktop setup and reconciliation instructions |
| validation/reconciliation.csv | Reference and local Python results, with DAX pending |
| validation/report.md | Test results and limitations |
| queries/reconcile.dax | Query that returns actual DAX values and pass/fail |
| merge_dax_results.py | Incorporate a real exported DAX result |
| definitions/ | Editable measure definitions used by the generator |

## Reproduce the local checks

Run from the workspace root with Python and pandas installed.

```powershell
python -B stage8c/build_library.py
python -B stage8c/lint_library.py
python -B stage8c/validate_metrics.py
```

The build writes generated files inside stage8c. Validation reads the existing sources and SQLite database read-only. It recreates the pending reconciliation CSV and the DAX query. Run it before merging a new Power BI export.

The editable definitions contain the DAX expression, display format and explanation. The builder expands reserved single-letter variables to descriptive names. Do not treat delimiter checks as a DAX parser.

