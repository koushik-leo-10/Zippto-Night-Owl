# Stage 8C validation report

## Execution status

The local Python/SQLite validation completed with **139 PASS** and **0 FAIL**. It compares source-derived calculations with Stage 3–5 outputs and read-only SQL slices. Some checks are isolated boundary fixtures or comparisons between saved reference exports. They do not execute the DAX measures.

The 91-measure library passed static reference and delimiter checks. These checks are not a DAX compiler. **Power BI DAX execution remains NOT RUN for all 139 rows.** The Reference value, DAX value, Difference and Pass/Fail columns in reconciliation.csv are ready for comparison. DAX value and Difference are empty until a real export is supplied.

## Coverage

| Area | Evidence |
|---|---|
| Q1–Q9 | Stage 3 answer values, city and period breakdowns, Stage 4 financial reference |
| Q10–Q11 | Stage 2 duplicate disposition and Stage 3 raw UTC audit; reference-only in DAX |
| Q12 | Stage 3 assigned-user lift, Stage 5 group results |
| Filters | City, launch week, night/day, individual hour and group slices checked against SQLite |
| Customer behavior | Unique and repeat night customers, frequency segment |
| Delivery | On-time counts, percentage and mean duration |
| Experiment | Assigned denominators, zero-order users, weekly outcomes and lift, conversion z test and interval |
| Boundaries | 03:59:59, 04:00:00 and the launch instant, isolated rule fixtures |
| Store nights | Calendar count, observed empty nights and an isolated empty-night allocation fixture |
| Duplicates | Cleaned order ID uniqueness and raw audit count |
| Novelty | Recomputed early/late point estimates compared with saved Stage 5 result |

The source has no zero-order store-nights. The empty-night fixture checks the allocation rule in isolation. It does not prove that Power Query generates an empty-night row. Verify that behavior with a controlled test copy of the model in Desktop.

## Issue found and corrected

The first local conversion-interval check failed by approximately 0.000000187 in each endpoint. Stage 5 used sample variance with ddof=1, while the initial formula used the population variance denominator. The DAX and Python calculation were changed to use n-1 for the unpooled Bernoulli variance. The subsequent local checks passed. This correction does not change the original Stage 5 output.

## Pending

Run queries/reconcile.dax in the configured Power BI model. Review query errors, export the result, and use merge_dax_results.py. Investigate every FAIL before approving Stage 8D. No PBIX, report page or visual was created.

The query's numeric tolerances are recorded in reconciliation.csv. Currency checks generally allow ₹0.01 where specified. Percentages are represented as fractions, and percentage-point novelty results retain their original units.

