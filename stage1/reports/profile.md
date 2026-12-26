# Stage 1 raw-data profile

All statistics below are calculated on the extracted originals. No source values were changed.

JSON is displayed as one record with one column per property. CSV types are Pandas inference.

## cost_rider_by_hour.csv

24 rows × 2 columns

First five rows

| hour | rider_cost_per_order |
| --- | --- |
| 0 | 58.0 |
| 1 | 58.0 |
| 2 | 58.0 |
| 3 | 58.0 |
| 4 | 42.0 |

## customers.csv

42,000 rows × 3 columns

First five rows

| customer_id | city | signup_date |
| --- | --- | --- |
| C000000 | Bengaluru | 2026-04-28 |
| C000001 | Mumbai | 2026-02-14 |
| C000002 | Mumbai | 2026-07-30 |
| C000003 | Mumbai | 2026-06-20 |
| C000004 | Mumbai | 2025-09-30 |

## experiment_assignment.csv

42,000 rows × 3 columns

First five rows

| customer_id | experiment_group | assigned_at |
| --- | --- | --- |
| C000000 | control | 2026-09-28 |
| C000001 | free_delivery | 2026-09-28 |
| C000002 | free_delivery | 2026-09-28 |
| C000003 | free_delivery | 2026-09-28 |
| C000004 | control | 2026-09-28 |

## orders.csv

340,249 rows × 15 columns

First five rows

| order_id | customer_id | store_id | rider_id | city | created_at | source_system | status | gmv | discount | delivery_fee | promo_code | promised_minutes | delivered_minutes | is_test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| O0070731 | C035633 | SGUR06 | RGUR039 | Gurugram | 2026-08-24T13:17:47Z | legacy_pos | DELIVERED | 675.72 | 0.0 | 15.0 |  | 10 | 13.0 | False |
| O0281663 | C000552 | SMUM04 | RMUM037 | mumbai | 2026-11-10 18:02:19 | app | DELIVERED | 491.49 | 0.0 | 15.0 |  | 10 | 9.0 | False |
| O0129039 | C001505 | SBEN04 | RBEN045 | Bengaluru | 2026-09-22 07:25:16 | app | DELIVERED | 953.03 | 0.0 | 15.0 |  | 10 | 10.0 | False |
| O0012332 | C028320 | SBEN02 | RBEN015 | bengaluru  | 2026-08-04 12:01:43 | app | DELIVERED | 881.92 | 0.0 | 15.0 |  | 10 | 9.0 | False |
| O0007271 | C016718 | SBEN04 | RBEN038 | Bengaluru | 2026-08-09 14:55:58 | app | DELIVERED | 668.43 | 0.0 | 15.0 |  | 10 | 7.0 | False |

## riders.csv

240 rows × 2 columns

First five rows

| rider_id | city |
| --- | --- |
| RBEN000 | Bengaluru |
| RBEN001 | Bengaluru |
| RBEN002 | Bengaluru |
| RBEN003 | Bengaluru |
| RBEN004 | Bengaluru |

## stores.csv

28 rows × 3 columns

First five rows

| store_id | city | night_enabled |
| --- | --- | --- |
| SBEN00 | Bengaluru | True |
| SBEN01 | Bengaluru | True |
| SBEN02 | Bengaluru | True |
| SBEN03 | Bengaluru | True |
| SBEN04 | Bengaluru | False |

## cost_sheet.json

1 rows × 4 columns

First five rows

| gross_margin_on_goods | packaging_cost_per_order | night_store_cost_per_store_per_night_inr | notes |
| --- | --- | --- | --- |
| 0.22 | 7.0 | 2300.0 | Net revenue = 22% of (GMV - discount) + delivery fee. Night store cost applies to night-enabled stores for every night (00:00-04:00 IST) since launch, spread over that store-night's orders. |

## Inventory

| file | rows | columns |
| --- | --- | --- |
| cost_rider_by_hour.csv | 24 | 2 |
| customers.csv | 42000 | 3 |
| experiment_assignment.csv | 42000 | 3 |
| orders.csv | 340249 | 15 |
| riders.csv | 240 | 2 |
| stores.csv | 28 | 3 |
| cost_sheet.json | 1 | 4 |

## Data Dictionary

| file | column | dtype | meaning | missing | missing_pct | distinct_nonnull |
| --- | --- | --- | --- | --- | --- | --- |
| cost_rider_by_hour.csv | hour | int64 | Hour of day for rider cost lookup | 0 | 0.0 | 24 |
| cost_rider_by_hour.csv | rider_cost_per_order | float64 | Rider cost in INR per order | 0 | 0.0 | 3 |
| customers.csv | customer_id | object | Customer identifier | 0 | 0.0 | 42000 |
| customers.csv | city | object | Customer city | 0 | 0.0 | 4 |
| customers.csv | signup_date | object | Customer signup date | 0 | 0.0 | 400 |
| experiment_assignment.csv | customer_id | object | Assigned customer | 0 | 0.0 | 42000 |
| experiment_assignment.csv | experiment_group | object | Assigned experiment arm | 0 | 0.0 | 2 |
| experiment_assignment.csv | assigned_at | object | Assignment date | 0 | 0.0 | 1 |
| orders.csv | order_id | object | Order identifier; refunds may append -R | 0 | 0.0 | 336547 |
| orders.csv | customer_id | object | Customer identifier | 0 | 0.0 | 40403 |
| orders.csv | store_id | object | Fulfilment store | 0 | 0.0 | 28 |
| orders.csv | rider_id | object | Delivery rider | 0 | 0.0 | 240 |
| orders.csv | city | object | Raw city label | 0 | 0.0 | 13 |
| orders.csv | created_at | object | Order placement timestamp | 0 | 0.0 | 333070 |
| orders.csv | source_system | object | Origin of order record | 0 | 0.0 | 2 |
| orders.csv | status | object | Order or refund status | 0 | 0.0 | 3 |
| orders.csv | gmv | float64 | Gross merchandise value in INR; refunds are negative | 0 | 0.0 | 105242 |
| orders.csv | discount | float64 | Discount in INR | 0 | 0.0 | 5120 |
| orders.csv | delivery_fee | float64 | Delivery fee in INR | 0 | 0.0 | 3 |
| orders.csv | promo_code | object | Promotion identifier | 280899 | 82.5569 | 2 |
| orders.csv | promised_minutes | int64 | Promised delivery duration | 0 | 0.0 | 2 |
| orders.csv | delivered_minutes | float64 | Actual delivery duration | 18921 | 5.5609 | 24 |
| orders.csv | is_test | bool | Test-record flag | 0 | 0.0 | 2 |
| riders.csv | rider_id | object | Rider identifier | 0 | 0.0 | 240 |
| riders.csv | city | object | Rider city | 0 | 0.0 | 4 |
| stores.csv | store_id | object | Store identifier | 0 | 0.0 | 28 |
| stores.csv | city | object | Store city | 0 | 0.0 | 4 |
| stores.csv | night_enabled | bool | Whether store offers night service | 0 | 0.0 | 2 |
| cost_sheet.json | gross_margin_on_goods | float64 | Gross margin fraction | 0 | 0.0 | 1 |
| cost_sheet.json | packaging_cost_per_order | float64 | Packaging cost in INR per order | 0 | 0.0 | 1 |
| cost_sheet.json | night_store_cost_per_store_per_night_inr | float64 | Fixed INR per enabled store-night | 0 | 0.0 | 1 |
| cost_sheet.json | notes | object | Cost calculation guidance | 0 | 0.0 | 1 |

## Duplicates

| file | full_row_duplicates | rows_in_duplicate_sets | candidate_key | duplicate_key_rows | null_key_rows |
| --- | --- | --- | --- | --- | --- |
| cost_rider_by_hour.csv | 0 | 0 | hour | 0.0 | 0.0 |
| customers.csv | 0 | 0 | customer_id | 0.0 | 0.0 |
| experiment_assignment.csv | 0 | 0 | customer_id | 0.0 | 0.0 |
| orders.csv | 1133 | 2266 | order_id | 3702.0 | 0.0 |
| riders.csv | 0 | 0 | rider_id | 0.0 | 0.0 |
| stores.csv | 0 | 0 | store_id | 0.0 | 0.0 |
| cost_sheet.json | 0 | 0 | — |  |  |

## Categories

| file | column | distinct | values_and_counts |
| --- | --- | --- | --- |
| customers.csv | city | 4 | {"Bengaluru": 14374, "Mumbai": 12641, "Gurugram": 7527, "Hyderabad": 7458} |
| experiment_assignment.csv | experiment_group | 2 | {"free_delivery": 21098, "control": 20902} |
| orders.csv | city | 13 | {"Bengaluru": 80300, "Mumbai": 72839, "Gurugram": 42640, "Hyderabad": 42111, "Bombay": 15687, "mumbai": 15577, "bengaluru ": 11624, "Bangalore": 11578, "BLR": 11501, "Gurgaon": 9228, "gurugram": 9088, "hyderabad ": 9041, "Hyd": 9035} |
| orders.csv | source_system | 2 | {"app": 238025, "legacy_pos": 102224} |
| orders.csv | status | 3 | {"DELIVERED": 321328, "REFUNDED": 10128, "CANCELLED": 8793} |
| orders.csv | promo_code | 2 | {"nan": 280899, "SAVE15": 53726, "NIGHT15": 5624} |
| orders.csv | is_test | 2 | {"False": 339332, "True": 917} |
| riders.csv | city | 4 | {"Bengaluru": 60, "Mumbai": 60, "Gurugram": 60, "Hyderabad": 60} |
| stores.csv | city | 4 | {"Bengaluru": 7, "Mumbai": 7, "Gurugram": 7, "Hyderabad": 7} |
| stores.csv | night_enabled | 2 | {"True": 16, "False": 12} |

## Numeric Summary

| file | column | count | mean | std | min | 1% | 25% | 50% | 75% | 99% | max | negative | zero |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cost_rider_by_hour.csv | hour | 24.0 | 11.5 | 7.0710678118654755 | 0.0 | 0.23 | 5.75 | 11.5 | 17.25 | 22.77 | 23.0 | 0 | 1 |
| cost_rider_by_hour.csv | rider_cost_per_order | 24.0 | 39.333333333333336 | 9.034555241172479 | 34.0 | 34.0 | 34.0 | 34.0 | 42.0 | 58.0 | 58.0 | 0 | 0 |
| orders.csv | gmv | 340249.0 | 538.1031223016086 | 311.45569195883513 | -3166.67 | -373.6308 | 362.63 | 501.25 | 685.78 | 1464.2616000000014 | 4088.4 | 10128 | 0 |
| orders.csv | discount | 340249.0 | 11.347059917883668 | 25.33755218932056 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 75.0 | 75.0 | 0 | 280899 |
| orders.csv | delivery_fee | 340249.0 | 14.239733254175619 | 4.622033587946881 | 0.0 | 0.0 | 15.0 | 15.0 | 15.0 | 25.0 | 25.0 | 0 | 26806 |
| orders.csv | promised_minutes | 340249.0 | 10.476048423360538 | 1.4675238822514272 | 10.0 | 10.0 | 10.0 | 10.0 | 10.0 | 15.0 | 15.0 | 0 | 0 |
| orders.csv | delivered_minutes | 321328.0 | 9.436034208036649 | 3.446912065084962 | 4.0 | 4.0 | 7.0 | 9.0 | 12.0 | 18.0 | 27.0 | 0 | 0 |
| cost_sheet.json | gross_margin_on_goods | 1.0 | 0.22 |  | 0.22 | 0.22 | 0.22 | 0.22 | 0.22 | 0.22 | 0.22 | 0 | 0 |
| cost_sheet.json | packaging_cost_per_order | 1.0 | 7.0 |  | 7.0 | 7.0 | 7.0 | 7.0 | 7.0 | 7.0 | 7.0 | 0 | 0 |
| cost_sheet.json | night_store_cost_per_store_per_night_inr | 1.0 | 2300.0 |  | 2300.0 | 2300.0 | 2300.0 | 2300.0 | 2300.0 | 2300.0 | 2300.0 | 0 | 0 |

## Timestamps

| file | column | nonmissing | parse_failures | min_parsed | max_parsed | ends_Z | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| customers.csv | signup_date | 42000 | 0 | 2025-06-30 00:00:00+00:00 | 2026-08-03 00:00:00+00:00 | 0 | UTC parser treats naive values as UTC here; ranges are diagnostic only, not IST conversion |
| experiment_assignment.csv | assigned_at | 42000 | 0 | 2026-09-28 00:00:00+00:00 | 2026-09-28 00:00:00+00:00 | 0 | UTC parser treats naive values as UTC here; ranges are diagnostic only, not IST conversion |
| orders.csv | created_at | 340249 | 0 | 2026-08-03 00:30:34+00:00 | 2026-11-23 04:33:26+00:00 | 102224 | UTC parser treats naive values as UTC here; ranges are diagnostic only, not IST conversion |

## Reference checks

| relationship | missing_child | unmatched_rows | unmatched_distinct |
| --- | --- | --- | --- |
| orders.csv.customer_id → customers.csv.customer_id | 0 | 917 | 1 |
| orders.csv.store_id → stores.csv.store_id | 0 | 0 | 0 |
| orders.csv.rider_id → riders.csv.rider_id | 0 | 0 | 0 |
| experiment_assignment.csv.customer_id → customers.csv.customer_id | 0 | 0 | 0 |
| refund order_id minus -R → orders.order_id | 0 | 0 | 0 |

## Targeted quality checks

| check | count |
| --- | --- |
| raw_rows | 340249 |
| full_row_duplicates | 1133 |
| test_rows | 917 |
| refund_suffix_rows | 10128 |
| negative_gmv_rows | 10128 |
| negative_gmv_without_refund_suffix | 0 |
| utc_Z_rows | 102224 |
| legacy_pos_rows | 102224 |
| legacy_without_Z | 0 |
| nonlegacy_with_Z | 0 |
| unmapped_nonmissing_city_rows | 0 |
| city_differs_from_store_after_diagnostic_mapping | 0 |
| delivered_missing_actual_minutes | 0 |
| enabled_stores | 16 |
| total_stores | 28 |

## Files outside the CSV tables

README.md and questions.md are documentation. Read them directly in stage1/original. The JSON cost sheet is profiled above.

The problem overview PDF text is saved in stage1/problem_overview_text.txt. Its example results are not used as raw-data statistics.