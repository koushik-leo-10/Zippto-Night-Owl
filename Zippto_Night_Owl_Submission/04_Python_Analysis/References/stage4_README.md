# Stage 4 — Unit economics

## Conclusion

Night operations lose ₹631,513.4296 after fixed night-store costs over the launch cohort. They generate ₹1,429,286.5704 before those costs. Day operations contribute ₹14,030,313.7592. The cost-sheet base case supports a focused pilot to improve night-store utilization before expanding the footprint.

## Inputs and scope

The analysis uses delivered orders placed from 28 September through 22 November 2026 IST. Night runs from 00:00 to before 04:00. Day covers all other hours. The Stage 3 SQLite mirror is attached read-only and checked against the Stage 2 CSV and JSON inputs.

The cost sheet specifies 22% of GMV less discounts, plus delivery fees, as platform revenue. Packaging costs ₹7 per order. Night-store cost is ₹2,300 per enabled store per night. The hourly rider file charges ₹58 at 00–03, ₹42 at 04–05 and 22–23, and ₹34 at 06–21. No other operating costs are specified. Corporate overhead, tax, payment costs and other unlisted expenses cannot be determined from these files.

## Revenue waterfall

| INR | Day | Night | All |
| --- | ---: | ---: | ---: |
| Delivered orders | 144,383 | 29,343 | 173,726 |
| Gross GMV | 83,063,651.18 | 13,940,154.26 | 97,003,805.44 |
| Refunds, signed | −1,503,782.75 | −378,998.28 | −1,882,781.03 |
| Net GMV | 81,559,868.43 | 13,561,155.98 | 95,121,024.41 |
| Discounts | 1,693,106.82 | 318,078.94 | 2,011,185.76 |
| Sales after discounts, before refunds | 81,370,544.36 | 13,622,075.32 | 94,992,619.68 |
| Platform revenue, 22% | 17,901,519.7592 | 2,996,856.5704 | 20,898,376.3296 |
| Delivery fee revenue | 2,165,745 | 339,725 | 2,505,470 |
| Total platform revenue | 20,067,264.7592 | 3,336,581.5704 | 23,403,846.3296 |
| Rider cost | 5,026,270 | 1,701,894 | 6,728,164 |
| Packaging cost | 1,010,681 | 205,401 | 1,216,082 |
| Fixed night-store cost | 0 | 2,060,800 | 2,060,800 |
| Contribution margin | 14,030,313.7592 | −631,513.4296 | 13,398,800.3296 |

GMV is merchandise value. Platform revenue is only the stated share of discounted sales plus delivery fees. Net GMV is shown separately and is not added to revenue.

The cost-sheet formula does not specify refund reversals. Base contribution uses that formula on delivered orders. The separate sensitivity assumes a 22% reversal of gross refunded GMV, no delivery-fee reversal and no recovery of rider or packaging costs. It does not adjust for any discount allocation on refunded orders. Under this assumption, night contribution becomes −₹714,893.0512. Actual refund-adjusted revenue requires the finance policy for discounts and fee reversals.

## Store-night calendar

The store file has a `night_enabled` flag but no opening dates, closing dates or opening-status history. The cost sheet applies the charge to enabled stores every night since launch. The calendar therefore treats the 16 enabled stores as eligible for all 56 dates from 28 September to 22 November. This gives 896 store-nights and ₹2,060,800 in fixed costs. All night orders match an enabled store. There are zero observed zero-order store-nights.

The calendar is built before joining order counts. An enabled store-night with zero orders would still incur its full fixed cost. For occupied nights, the cost is divided equally across that store's night orders. For hourly reporting only, any zero-order night cost is spread equally across 00, 01, 02 and 03. No synthetic row counts as an order. City and overall totals include the full calendar cost.

## Profitability

| Metric | Day | Night |
| --- | ---: | ---: |
| Revenue per order | ₹138.986340 | ₹113.709627 |
| Cost per order, including fixed | ₹41.812062 | ₹135.231401 |
| Contribution per order | ₹97.174278 | −₹21.521775 |

| City | Night orders | Night contribution | Per night order |
| --- | ---: | ---: | ---: |
| Hyderabad | 5,061 | −₹263,896.1744 | −₹52.143089 |
| Gurugram | 5,239 | −₹265,379.9518 | −₹50.654696 |
| Mumbai | 8,973 | −₹84,421.5806 | −₹9.408401 |
| Bengaluru | 10,070 | −₹17,815.7228 | −₹1.769188 |

Hyderabad has the lowest contribution per night order. Gurugram has the largest absolute city night loss. Each city incurs ₹515,200 in fixed cost over 224 enabled store-nights.

The 16–19 band has the largest total contribution at ₹4,284,814.4676. The 12–15 band has the highest contribution per order at ₹98.878646. These bands use IST. The 04 and 05 hours have no delivered orders in the launch cohort, so per-order values are undefined.

Fixed night-store cost is the largest night cost at ₹2,060,800, followed by rider cost of ₹1,701,894 and packaging of ₹205,401. Total night operating costs are ₹3,968,095. Fixed costs exceed the positive contribution before fixed costs.

## Break-even

The cost-sheet variable contribution is ₹1,429,286.5704 / 29,343 orders, or ₹48.7096265004 per order. Divide ₹2,060,800 by that unrounded amount and round up to a whole order. The result is **42,308 night orders**, or **12,965 additional orders** across the same 56-night footprint.

This assumes the observed order mix, discounts, fees, hourly rider costs and packaging cost remain constant. It also assumes no extra stores, nights or capacity costs. It is an aggregate target and does not guarantee every store breaks even. Under the refund sensitivity, the target is 44,929 orders, or 15,586 additional orders. The SQL and Python calculations agree.

## Operational actions

- Test concentrating demand in fewer enabled stores or nights. Measure service time and lost demand before changing coverage.
- Prioritize Hyderabad and Gurugram for utilization experiments. Bengaluru is closest to night break-even per order.
- Test delivery fees or targeted discounts against conversion and contribution. Higher fees can reduce demand.
- Evaluate rider batching and shift scheduling against the ₹58 night rider rate while protecting delivery promises.
- Confirm refund accounting and any omitted costs with finance before committing to expansion.

## Reproduce

```powershell
python stage4_run.py
python stage4_make_notebook.py
```

The Stage 3 database must exist. Rebuild it with `python stage3_run.py` if needed. Python and Pandas are required. The notebook uses the same pipeline and can also be opened in Jupyter.

The SQL files `views.sql`, `analysis.sql` and `break_even.sql` run on the SQLite connection created by `open_analysis()`. `reports.sql` is the grouped query template used by the Python runner. Monetary columns ending in `_u` are units of ₹0.0001.

Outputs include `revenue_waterfall.csv`, `profitability_*.csv`, `store_night_calendar.csv`, `break_even.csv`, `refund_sensitivity.csv` and `validation.csv`. Fixed-cost allocations may be fractional and are rounded to four decimal places in the CSVs. Per-order displays use six decimals. The break-even calculation uses integer monetary units and rounds the target up.
