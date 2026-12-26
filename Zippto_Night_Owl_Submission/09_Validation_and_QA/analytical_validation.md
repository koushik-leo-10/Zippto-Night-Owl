# Final analytical validation

The SQL in stage3/queries.sql was executed against stage3/zippto.sqlite in read-only mode. All 12 results matched the saved q01–q12 exports using relative tolerance 1e-10 and absolute tolerance 1e-7. Executed result files and checks are in validation/. Independent pandas/SQLite checks were rerun on an isolated copy. DAX and rendered dashboard values remain unexecuted.

All launch metrics use delivered orders placed from 28 September 2026 00:00 IST. Night includes 00:00 and excludes 04:00. Day covers all remaining hours. Q1 uses all 16 weeks. Refunds belong to the original delivered order's city, date and period.

| Q | Definition and actual result | Calculation and evidence | Dashboard representation and limitations |
| --- | --- | --- | --- |
| 1 | Count cleaned delivered orders across all weeks, 316,981 | stage3/individual_queries/q01.sql, validation/q01_executed.csv | Executive all-weeks measure available in model, launch cards have narrower scope |
| 2 | Gross GMV less original-order refunds, ranked by city. Bengaluru ₹32,123,771.74, Mumbai ₹29,164,027.49, Gurugram ₹17,017,372.66, Hyderabad ₹16,815,852.52 | q02.sql, q02_executed.csv | Executive and Demand city views, runtime pending |
| 3 | Night / all launch delivered orders, 29,343 / 173,726 = 16.890391% | q03.sql, q03_executed.csv | Executive and Demand period views |
| 4 | Gross GMV / orders, Night ₹475.075972, Day ₹575.300771 | q04.sql, q04_executed.csv | Demand and period comparison |
| 5 | Delivered minutes ≤ promised minutes / delivered orders, Night 80.312170%, Day 66.584016% | q05.sql, q05_executed.csv | Delivery Operations |
| 6 | Revenue less rider, packaging and allocated fixed costs / orders, Night −₹21.521775, Day ₹97.174278 | q06.sql, q06_executed.csv; Stage 4 waterfall | Unit Economics, ₹2,060,800 fixed cost covers all 896 eligible store-nights |
| 7 | Lowest city night margin / night orders, Hyderabad −₹52.143089 | q07.sql, q07_executed.csv | Unit Economics city chart |
| 8 | Customers with ≥2 night orders / customers with ≥1, 7,687 / 8,968 = 85.715879% | q08.sql, q08_executed.csv | Customer Behaviour, observed repeat only |
| 9 | Refunded GMV / gross GMV, Night 2.718752%, Day 1.810398% | q09.sql, q09_executed.csv | Delivery Operations, value-weighted rate |
| 10 | Exact plus equivalent-ID duplicates removed, 1,133 + 2,569 = 3,702 | q10.sql, q10_executed.csv; Stage 2 dispositions | Audit measure in model, no dedicated main-page card confirmed |
| 11 | Raw UTC timestamps, 102,224 | q11.sql, q11_executed.csv; raw source audit | Audit measure in model, no dedicated main-page card confirmed |
| 12 | Night orders / all assigned users, free delivery 0.746706 (21,098 users), control 0.650129 (20,902); lift 14.854998% | q12.sql, q12_executed.csv; Stage 5 group and statistics exports | Experiment and Growth; runtime and filter behavior pending |

Question-level SQL paths are under stage3/individual_queries/. Displayed percentages and per-order values are rounded. Exact fractions are in stage3/final_metrics.csv. Dashboard references describe authored definitions only.

## Business-rule checks

Source tests cover 03:59:59, 04:00:00, the launch boundary, unique cleaned IDs, original-order refund attributes, city and week slices, assignment retention and the fixed-cost allocation rule. There are 4,420 assigned users with no launch orders. The calendar has 896 eligible store-nights and zero observed empty nights. The empty-night branch was tested with an isolated synthetic unit fixture, not an observed store-night or a Power Query execution.

The current store flag is used for all 56 launch dates because historical opening and closure dates are absent. Stage 4 base revenue excludes refund revenue reversals. Its separate sensitivity is not the base case.
