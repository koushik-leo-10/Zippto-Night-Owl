# Data quality report
Counts can overlap. Before and After refer to the named issue, except refunds and missing promo codes, which show retained rows in their respective outputs.
| Issue | Rows affected | Cleaning method | Before | After |
| --- | ---: | --- | ---: | ---: |
| Exact duplicate rows | 1,133 | Keep first identical row | 1,133 | 0 |
| Equivalent repeated IDs after exact removal | 2,569 | Verify normalized fields; prefer app then earliest raw line | 2,569 | 0 |
| Conflicting IDs after alignment | 0 | Stop for review if business fields differ | 0 | 0 |
| Nonstandard city labels | 102,359 | Trim, case-fold and map to canonical city | 102,359 | 0 |
| UTC timestamps | 102,224 | Convert legacy_pos UTC to Asia/Kolkata; localize app IST | 102,224 | 0 |
| Invalid timestamps | 0 | Strict source-specific parsing | 0 | 0 |
| Test rows | 917 | Exclude after deduplication | 917 | 0 |
| Cancelled rows | 8,793 | Exclude from delivered and refund outputs | 8,793 | 0 |
| Refund rows | 10,128 | Route to refunds; link to delivered original | 10,128 | 10,005 |
| Missing promo codes | 280,899 | Retain null as no recorded promotion | 280,899 | 259,991 |
| Missing delivery minutes | 18,921 | Exclude non-delivered events; retain measured durations | 18,921 | 0 |
| Unmatched customer IDs | 917 | Exclude test customer; validate remaining references | 917 | 0 |