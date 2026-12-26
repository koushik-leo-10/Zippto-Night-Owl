# Stage 2 — Cleaning and quality audit

## Run the pipeline

From the workspace folder, with Python and Pandas installed, run

```powershell
python stage2_clean.py
```

The script reads `stage1/original` and writes to `stage2/processed` and `stage2/audit`. It checks the source hashes before and after processing. Running it again replaces the Stage 2 outputs. The ZIP and extracted originals remain unchanged.

## Output files

| File in processed | Use |
| --- | --- |
| orders.csv | One row per delivered, non-test order after duplicate resolution |
| refunds.csv | One row per linked refund, with negative GMV and original-order attribution |
| customers.csv | Customer dimension with parsed signup dates |
| stores.csv | Store dimension with canonical cities and night-service flags |
| riders.csv | Rider dimension with canonical cities |
| experiment_assignment.csv | All assigned customers, including those with no orders |
| cost_rider_by_hour.csv | Hourly rider-cost lookup |
| cost_sheet.json | Cost constants and notes |
| city_mapping.csv | Actual raw city spellings and canonical names |

The audit folder contains `data_quality.csv` with issue-level counts and methods, `row_flow.csv` with exclusive step counts, `row_disposition.csv` with the outcome of every raw order row, and `duplicate_review.csv` with duplicate evidence. The `validation.md` and `validation.json` files record checks and raw-file hashes. Raw CSV line numbers start at 2 because line 1 is the header.

## Row reconciliation

| Step | Before | Removed or routed | After |
| --- | ---: | ---: | ---: |
| Exact duplicates | 340,249 | 1,133 | 339,116 |
| Equivalent order IDs | 339,116 | 2,569 | 336,547 |
| Test rows | 336,547 | 900 | 335,647 |
| Cancelled rows | 335,647 | 8,661 | 326,986 |
| Refunds routed separately | 326,986 | 10,005 | 316,981 |

Issue counts in `data_quality.csv` can overlap and mostly describe raw rows. Its Before and After values refer to the issue named in each row. The refund and missing-promo rows show the number retained in the corresponding output. The row-flow table gives the exclusive counts after each step. There were 917 raw test rows, of which 17 were already removed as duplicates. The raw cancellation and refund counts also include rows removed earlier.

## Cleaning decisions and business impact

### Duplicate records

Exact full-row copies are removed first, keeping the first occurrence. The remaining 2,569 repeated IDs have matching business fields after city and timestamp normalization. Only city labels, timestamp representations and source can differ. The script checks every other field and stops if a conflict remains. For equivalent records it prefers `app`, then the earliest raw line. This is a deterministic provenance choice. Counting both copies would inflate orders and GMV.

### Cities and references

City labels are stripped of surrounding whitespace, compared without case, and mapped to Bengaluru, Mumbai, Gurugram or Hyderabad. Every retained order and refund matches its store city. Dimension keys and references are checked. The unmatched raw customer ID belongs to test data and disappears after exclusion. Customer, store and rider dimensions retain all their rows.

### Timestamps and periods

All 102,224 raw `legacy_pos` timestamps end in Z and are parsed as UTC, then converted to `Asia/Kolkata`. All 238,025 raw `app` timestamps are unzoned local IST and are localized to that timezone. The parser rejects unexpected source formats and invalid dates. No invalid timestamps were found.

The standardized field is `created_at_ist`. Night means hour 0, 1, 2 or 3. Exactly 04:00 is Day. The launch flag is true from 2026-09-28 00:00 IST onward. The script tests the boundary timestamps explicitly and checks the classifications again after reopening the CSV. CSV timestamps include the +0530 offset. Read them with `pd.to_datetime(column, utc=True).dt.tz_convert("Asia/Kolkata")`.

### Refunds and cancellations

Only DELIVERED rows enter `orders.csv`. CANCELLED rows are excluded from business order counts. REFUNDED rows remain in `refunds.csv` with their negative GMV. The original ID is obtained by removing the `-R` suffix and is checked against the delivered orders. All retained refunds have a matching original order and matching customer and store.

For net GMV and refund rates, use the refund's `original_order_city`, `original_order_period` and `original_order_since_launch` to attribute it to the original purchase. The refund's own `created_at_ist`, `order_period` and `is_since_launch` describe the refund row and can differ. Add signed refund GMV to original gross GMV. Use its absolute value for the refund-rate numerator. Never count refund rows as new delivered orders.

### Missing values and types

Promo codes are left null when no code was recorded. The script does not invent a promotion. Raw delivery minutes are missing for cancelled and refunded records, and all delivered records have a value. No duration was imputed. Numeric fields are checked for finite values, and minute fields are converted to nullable integers. Customer signup and assignment dates are parsed and exported as dates. IDs remain text. Tests and cancellations are excluded after deduplication, with their dispositions retained in the audit.

### Store coverage and experiment assignments

The store table has 16 night-enabled stores out of 28. No delivered night orders since launch occur at disabled stores. Retain all stores and their flags for later fixed-cost calculations, including enabled store-nights with zero orders. Keep all experiment assignments for later per-assigned-user calculations, including users without orders.

## Validation

The pipeline asserts unique keys, valid references, city agreement, source formats, numeric constraints, refund links and time boundaries. It reopens the exported order and refund CSVs, checks classifications and GMV sums, and verifies unchanged raw hashes. See the audit reports for the results.

Stage 2 ends here. No business-question answers or recommendations have been calculated.
