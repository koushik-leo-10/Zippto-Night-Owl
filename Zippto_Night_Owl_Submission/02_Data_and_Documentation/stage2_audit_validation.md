# Stage 2 validation report
All assertions passed on the in-memory data and the exported CSVs.
| Check | Result |
| --- | --- |
| Raw rows accounted for | 340,249 / 340,249 |
| Unique delivered orders | 316,981 |
| Unique linked refund rows | 10,005 |
| Dimension keys and foreign keys | Pass |
| Canonical city matches store | Pass |
| Timestamp parsing and source formats | Pass |
| Midnight, 03:59:59 and 04:00 boundary tests | Pass |
| Launch boundary test | Pass |
| Night orders since launch at disabled stores | 0 |
| Refunds before original order | 0 |
| Refund magnitude exceeds original GMV | 0 |
| Reopened CSVs, classifications and GMV sums | Pass |
| Raw file SHA-256 unchanged | Pass |
See validation.json for counts and raw hashes. See row_flow.csv for the exclusive row waterfall.