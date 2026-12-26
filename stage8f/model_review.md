# DAX and model inspection

## Scope

The Stage 8F semantic model is byte-for-byte identical to Stage 8E. The review checked column and measure references, relationship endpoints, active filter paths and report usage. It did not compile DAX or execute Power Query.

The model has 23 tables, 162 columns, 125 measures and 24 relationships. The directed active relationship graph has no pair with multiple paths in the static inspection. This does not establish that every filter context behaves correctly in Desktop.

## Business rules

| Area | Static finding | Remaining verification |
| --- | --- | --- |
| Order scope | Delivered orders come from the cleaned Stage 2 file. Launch measures intersect the date dimension with IsSinceLaunch. Q1 all-weeks uses its separate measure. | Refresh and reconcile DAX to the saved reference. |
| Night and Day | DimTime uses hours 0–3 for Night. The source tests check 03:59:59 and 04:00:00. | Check loaded local timestamps and boundary results. |
| Refunds | FactRefunds uses original-order date, city and hour. Refund Amount reverses the negative GMV sign. Net GMV deducts that positive amount. | Check a filtered refund slice after refresh. |
| Revenue | Net Revenue follows Stage 4 platform margin on discounted merchandise plus delivery fees. The base calculation excludes refund revenue reversals. | Reconcile the waterfall and contribution. |
| Fixed cost | The store-night fact holds the full eligible footprint. The hourly allocation fact spreads the cost across hours by order share and retains an equal split for empty nights. The two facts must not be added together. | Test an empty-night fixture in a controlled Desktop copy. |
| Experiment | FactAssignment retains all assigned users. Date and time filter outcomes without filtering assignment rows. City uses assigned home city. Stage 5 allocates common fixed cost equally to assigned users. | Verify both groups, zero-order users and city/date selections. |

Stage 8B assumes every night-enabled store is eligible from launch through the last observed order date. The source has no historical activation or closure dates. The current snapshot has 896 store-nights and no empty store-nights. This assumption requires revisiting if an authoritative store calendar becomes available.

Operational margin is blank when customer, rider or experiment filters make its fixed-cost scope unsupported. Experiment margin uses its separate allocation and is blank under time-of-day filters. Saved statistical intervals and p-values are full-sample references and have scope guards. Night minus Day comparison cards remove the Period filter while retaining other filters.

## Performance and maintenance

The [source cardinality audit](validation/source_cardinality.csv) found 316,981 distinct order IDs and 309,970 distinct created-at strings among 316,981 cleaned delivered rows. These and derived timestamps are potential memory costs. The model also retains audit columns and disconnected reference tables for reconciliation.

The [measure usage audit](validation/measure_usage.csv) found 52 measures directly referenced by report definitions, 76 reachable through dependencies and 49 not referenced by the report. Some unreferenced measures support audit queries or future analysis. Keep them until their external use is reviewed.

Frequency and repeat measures iterate customer sets. Visuals can repeat those calculations across categories. The [partition inventory](validation/partition_complexity.csv) records inlined M expression sizes. Multiple import partitions contain source-reading logic, which can cause repeated CSV scans during refresh. Actual memory, query time and refresh duration remain unknown.

No model columns, measures, relationships or M queries were removed or rewritten. Use Desktop Performance Analyzer and a refresh trace before considering optimization.
