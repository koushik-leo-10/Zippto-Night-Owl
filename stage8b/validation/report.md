# Stage 8B validation report

## Executed locally

The Python source audit passed 84 checks. See [python_checks.csv](python_checks.csv) for expected and actual values and [source_hashes.json](source_hashes.json) for input fingerprints. It checked key uniqueness, foreign keys, critical nulls, status, currency bounds, source timestamp parsing against the raw disposition ledger, launch and period flags, refund attribution, the assignment population, calendar coverage and costs, and Stage 4 financial totals.

All 24 proposed relationship keys passed independent uniqueness, null and orphan checks. The city-hour fixed-cost allocation also matched the Stage 4 reference. See [relationship_checks.csv](relationship_checks.csv). These checks are not a Power BI relationship test.

The row-flow audit and delimiter checks are in [transformation_counts.csv](transformation_counts.csv) and [m_structure_checks.csv](m_structure_checks.csv). These checks do not execute Power Query.

| Check | Observed |
|---|---|
| Delivered orders, all weeks | 316,981 |
| Delivered orders, since launch | 173,726 |
| Refund rows | 10,005 |
| Assigned users | 42,000 |
| Assigned users with zero launch orders | 4,420 |
| Eligible store-nights | 896 |
| Zero-order store-nights | 0 |
| Fixed night cost | ₹2,060,800 |
| Launch net GMV | ₹95,121,024.41 |
| Launch contribution | ₹13,398,800.3296 |

The generated calendar matched the Stage 4 reference on keys, order counts, city and cost. The independent allocation reconciled to the full fixed cost. The Stage 3 experiment lift also matched the reference within 1e-9 percentage points.

## Pending in Power BI Desktop

M scripts have not been executed in a Power Query engine. Delimiter checks cannot establish M language correctness. Load the queries and run ValidationChecks, inspect any conversion errors, create the relationships, and test filter propagation. No Power BI values, visual results or DAX reconciliation are claimed yet. Reconcile all 12 questions in Stage 8C and test refresh and interactions in Stage 8F.

## Known issues and limitations

- The store source lacks historical activation and closure dates. Eligibility follows the Stage 4 current-flag assumption.
- Stage 4 base revenue excludes refund revenue reversals. The separate sensitivity is not the base case.
- Stage 4 and Stage 5 fixed-cost allocations differ by design.
- The Stage 5 statistical outputs describe the full experiment. Their intervals cannot be assumed valid for arbitrary filtered subgroups.
- Date and hour filters do not change the assigned population. City uses home city for assignment, which matches order city in this snapshot.
- Snapshot counts and the Stage 4 calendar are tied to the current source version. New data needs a fresh reconciliation.
- No PBIX or PBIP was produced. Desktop execution and relationship validation remain outstanding.

