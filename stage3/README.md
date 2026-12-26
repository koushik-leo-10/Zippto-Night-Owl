# Stage 3 — SQL analysis

## Reproduce

From the workspace root, run

```powershell
python stage3_run.py
python stage3_report.py
```

Python, Pandas and Python's built-in SQLite module are required. SQLite handles this dataset locally and requires no database server. The runner builds `zippto.sqlite` from Stage 2 files, loads raw timestamps and the Stage 2 disposition ledger for audit questions, executes all 12 queries, and checks the results independently with Pandas. It replaces the generated database and result files on a successful run. The report script creates the answer table, exact metrics and query guide.

## Deliverables

- `schema.sql` defines the database tables and keys.
- `views.sql` defines the launch cohort, economics and service calendar.
- `queries.sql` contains all 12 executable queries. `individual_queries` contains one file per question.
- `answers.md` contains the requested five-column answer table with full SQL.
- `query_guide.md` explains each query line, its business meaning, tables and joins.
- `final_metrics.csv` contains exact fractions and decimal displays. The fraction is the exact value, including for ratios that do not terminate in decimal.
- `query_results.csv` combines the SQL outputs. Individual `q01.csv` through `q12.csv` retain the original query results.
- `validation.csv` records the independent Pandas checks.
- `zippto.sqlite` is the ready-to-query database.

## Metric decisions

### Time and cohort

`since_orders` uses the Stage 2 IST launch flag. Night is 00:00 through 03:59:59 IST. The 04:00 boundary is Day. Questions 7 and 8 use the since-launch cohort, following questions.md. Question 1 uses all delivered orders across the full dataset.

`since_refunds` filters on the original order's launch flag. Refunds are attributed to the original purchase's city and period even when the refund row has a different timestamp. This gives a purchase-cohort view of net GMV and refund rate. Refunds observed in the dataset are included for eligible purchases.

### Money and margins

Gross GMV is delivered merchandise value before discounts and refunds. Net GMV is gross GMV plus signed refund GMV. AOV uses gross GMV divided by delivered orders. Discounts and delivery fees are not part of GMV.

The cost sheet defines revenue as 22% of (GMV minus discount) plus delivery fee. Questions 6 and 7 use this formula on delivered orders. They subtract hourly rider cost, packaging cost and the fixed cost for every enabled store-night. The formula does not subtract refund GMV from revenue. Refunds are reported separately in Questions 2 and 9. A refund-adjusted margin would require a stated revenue and fee reversal policy.

The service calendar covers 28 September through 22 November 2026 inclusive, giving 56 nights. There are 16 enabled stores and 896 store-nights, costing ₹2,060,800. The calendar includes nights with no orders. Each city has four enabled stores and 224 store-nights. Fixed costs are charged to Night only. City margins use the city's own fixed costs and night-order count.

Money is stored in integer paise. The economics view uses integer units of ₹0.0001 for the 22% revenue calculation. SQL divides to display rupees or ratios. Exact ratios are retained as fractions in the metrics export.

### Rates and audit questions

On-time means delivered minutes less than or equal to promised minutes. All delivered orders have both values. Night repeat rate is customers with at least two night orders divided by customers with at least one night order. Refund rate is absolute refunded GMV divided by gross delivered GMV for the same original-order period.

Question 10 counts all removed duplicate rows before test and status exclusions. It includes 1,133 exact copies and 2,569 additional equivalent-ID rows. Question 11 counts raw Z-suffixed timestamps, before any removal. All 102,224 are from legacy_pos.

Question 12 uses all assigned users, including users with zero orders. Each arm's night orders are divided by its assigned-user count. Lift is 100 × (free-delivery rate / control rate − 1). This is a descriptive lift, with no significance claim.

### Views

`since_orders` and `since_refunds` select the launch cohort. `order_economics` joins each eligible order to the hourly cost using its local clock hour and applies the cost constants. `service_dates` generates the inclusive calendar. `store_nights` crosses that calendar with enabled stores. SQLite's timestamp functions can convert offsets to UTC, so the views extract the already standardized local hour and date from the saved IST text.
