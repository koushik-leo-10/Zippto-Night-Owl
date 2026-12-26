# Power BI Desktop implementation

1. Complete Stage 8B setup first. Create the listed relationships and verify its Power Query checks in Desktop. Use Import mode.
2. In Power Query, enable load for CostConfig, Stage2RowFlow, Stage3MetricReference, Stage5Statistics and Stage5WeeklyContrasts. These were optional or staging queries in Stage 8B. Keep them disconnected. Stage5Weekly is useful for the weekly reference data.
3. Add a blank query named Stage5Novelty using stage8c/Stage5Novelty.pq. It references the Stage 8B pRoot query. Enable load and keep it disconnected.
4. In Modeling, choose New table and paste FrequencyBands.dax. Do not create relationships for it.
5. Open DAX Query View and paste measures.dax. Run it. Review errors, then use Update model with changes to persist the new measures. The definitions target FactOrders as their home table. If that option is unavailable, create the measures individually from measures/ in dependency order using measure_catalog.md. Set the formats listed in the catalog.
6. Paste queries/reconcile.dax into a new DAX query tab and run it. It defines temporary measures and returns references, calculated values, differences and pass/fail. Review every FAIL and any query errors. Export the complete result as a CSV with invariant decimal numbers.
7. From the workspace root run `python -B stage8c/merge_dax_results.py <export.csv>`. It checks metric coverage and writes validation/reconciliation_completed.csv. A failure exits with a nonzero status. Preserve the original pending report and the exported evidence.
8. Test the dimension filters listed in the reconciliation query. Use dimension fields for slicers and hide fact keys and duplicate filter columns from report authors. Do not add bidirectional relationships.

The DAX query definitions are query-scoped until saved to the model. The query can also be run before persisting the measures, once all referenced tables exist. No report pages are needed for these checks.

## Formatting and scope

Set percentage measures to Percentage and INR measures to a suitable currency or custom format. Keep underlying values unrounded. Rates are fractions, while the novelty change measures explicitly use percentage points. Give the audit-only measures a clear label because they read saved source references.

## Desktop reference

[Microsoft DAX Query View](https://learn.microsoft.com/en-us/power-bi/transform-model/dax-query-view) describes query-scoped definitions and updating the model. [NORM.S.DIST](https://learn.microsoft.com/en-us/dax/norm-s-dist-function-dax) supplies the normal cumulative distribution used by the conversion test.

