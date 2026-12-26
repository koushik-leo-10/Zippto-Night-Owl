# Stage 1 study guide

## Run the exploration

From the workspace folder, run these commands in PowerShell.

```powershell
python stage1_extract.py
python stage1_profile.py
python stage1_checks.py
```

The first script extracts the ZIP into `stage1/original` and extracts text from the overview PDF. The second loads all six CSV files with Pandas and the JSON cost object as a one-row DataFrame. The third runs targeted checks. The scripts write reports and temporary in-memory views only. They do not save cleaned data or change the ZIP. Python needs pandas and pypdf.

## Files in the archive

The ZIP has no nested folders. Its nine files are extracted under `stage1/original`.

| File | What it represents |
| --- | --- |
| orders.csv | Main fact table. Each raw row records an order event or a negative refund. It contains repeated records. |
| customers.csv | Customer dimension with city and signup date. |
| stores.csv | Store dimension with city and night-service flag. |
| riders.csv | Rider dimension with city. |
| experiment_assignment.csv | Customer-level experiment assignment and assignment date. |
| cost_rider_by_hour.csv | Hourly rider cost lookup. |
| cost_sheet.json | Margin fraction, packaging cost, fixed night-store cost and calculation notes. |
| README.md | Dataset version and file descriptions. |
| questions.md | All 12 business questions and the definitions used for them. |

## How to read the reports

- `reports/profile.md` contains the first five rows of every data file, shapes, column definitions, missingness, category frequencies, numerical summaries and timestamp checks.
- `reports/data_dictionary.csv` gives inferred Pandas types, counts and meanings for every column. Dates are read as strings initially.
- `reports/inventory.csv`, `duplicates.csv`, `categories.csv`, `numeric_summary.csv`, `timestamps.csv`, `relationships.csv` and `quality_checks.csv` provide machine-readable results.
- `reports/additional_checks.md` checks statuses, duplicate IDs, time zones, store flags, experiment coverage and refund links.
- `problem_overview_text.txt` contains the extracted overview text. Its example results are guidance to verify, not inputs to the profiling calculations.

## Pandas concepts

```python
import pandas as pd

orders = pd.read_csv("stage1/original/orders.csv")
print(orders.head())                     # first five raw rows
print(orders.shape)                      # rows and columns
print(orders.dtypes)                     # inferred types
print(orders.isna().sum())               # missing count per column
print(orders.isna().mean().mul(100))     # missing percentage
print(orders.duplicated().sum())         # exact copies after first occurrence
print(orders["city"].value_counts(dropna=False))  # labels and frequencies
print(orders.describe())                # numerical summaries
```

`isna()` marks missing cells with True. Taking the mean of those marks gives the fraction missing. `duplicated()` marks rows identical to an earlier row. To inspect repeated IDs, use `orders[orders.duplicated("order_id", keep=False)]`. This includes all rows belonging to repeated IDs. A repeated ID alone does not explain which row is authoritative.

## Relationships

Join orders to customers, stores and riders using their corresponding IDs. These dimensions have unique, nonmissing keys. Join experiment assignments to customers by customer ID, then use a left join from orders if an assignment is needed. Test rows use a customer ID absent from the customer and assignment tables. Refund IDs ending in `-R` link to the original order ID without that suffix. The hourly cost joins on the IST hour derived from the placement timestamp. The JSON costs are constants, not a relational table.

The order ID is a candidate logical event key, but is not unique in the raw fact table. The 2,569 IDs still repeated after removing exact copies have equal non-city, non-time, non-source fields. Their timestamps and city labels agree after diagnostic alignment. Review source precedence before saving a cleaned table.

## Columns for the 12 questions

| Question | Relevant columns and inputs |
| --- | --- |
| 1 Delivered count | order_id, status, is_test, duplicate checks |
| 2 Net GMV by city | gmv, city, created_at, source_system, order_id for refund linkage |
| 3 Night share | created_at, source_system, status |
| 4 Night/day AOV | gmv, created_at, source_system, status |
| 5 On-time rate | delivered_minutes, promised_minutes, created_at, source_system, status |
| 6 Margin per order | gmv, discount, delivery_fee, created_at, source_system, store_id, night_enabled, hourly rider cost and JSON costs |
| 7 Lowest city night margin | Question 6 inputs plus standardized city |
| 8 Night repeat rate | customer_id, order_id, created_at, source_system, status |
| 9 Refund rate | order_id, gmv, status, original order timestamp and source |
| 10 Duplicate rows | All columns for exact copies, order_id for additional repeats |
| 11 UTC rows | created_at and source_system, particularly the Z suffix |
| 12 Experiment lift | customer_id, experiment_group, status, order_id, created_at, source_system; all assigned users in the denominator |

## Stage 2 cleaning plan

1. Preserve the raw files and log counts at every step. Remove exact copies in a working copy, then investigate the remaining repeated IDs using standardized city and time. The diagnostic checks found no disagreement in aligned city or time for these IDs.
2. Exclude the 917 test rows. Keep refunds separately linked to original orders. Exclude cancellations from delivered-order metrics.
3. Standardize the 13 raw city labels to the four store cities using a reviewed mapping. Validate against store city.
4. Parse Z timestamps as UTC and convert to IST. Interpret unzoned app timestamps as IST. Check the 28 September launch boundary and define night as hour 0 through 3.
5. Investigate missing promo codes as likely no-promotion values. Delivery duration is absent on all cancelled and refund rows and present on all delivered rows. Preserve that distinction.
6. Validate joins and numeric ranges. Negative GMV occurs on refund rows and must retain its sign for net GMV.
7. Use the actual 16 night-enabled stores for fixed-cost planning, four per city. Include enabled store-nights with zero orders. The overview's example using all 28 stores differs from the flags and cost-sheet guidance. Confirm the end-date convention before calculating total nights.
8. Retain all 42,000 experiment assignments, including users with no orders, when calculating orders per assigned user.

Stop here until Stage 2 is approved.
