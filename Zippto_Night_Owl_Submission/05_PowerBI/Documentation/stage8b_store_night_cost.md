# Store-night cost preparation

## Eligibility and dates

The available store source has night_enabled but no historical opening or activation dates. Stage 4 treats every enabled store as eligible from 28 September 2026 through the last observed order date, inclusive. The M query follows that rule. The current snapshot has 16 enabled stores × 56 dates = 896 store-nights, at ₹2,300 each, totaling ₹2,060,800. There are zero observed zero-order nights.

The query creates the store/date grid first, then left joins qualifying night order counts. An absent count becomes zero, while the full nightly cost remains. It does not multiply the order count by the fixed nightly charge. Compare the generated grid to Stage4CalendarReference during validation.

## Allocation

FactStoreNightCost contains the full charge once per eligible store-night. FactFixedCostAllocation creates four rows per store-night for hours 00–03. For occupied nights it allocates cost by each hour's share of that store-night's orders. This matches Stage 4's equal allocation per order when aggregated by hour. For empty nights it allocates one quarter to each night hour, as in Stage 4's reporting view. No allocation row is a delivered order.

In Stage 8C, use the full store-night fact for footprint and zero-order reporting. Use the allocation fact for contribution by city, date, store or hour when matching Stage 4's reporting allocation. Do not sum the two facts together. For an unfiltered launch view their fixed costs must reconcile. Day has no fixed night cost. An hour or period slicer filters the allocation fact, while the full calendar is intentionally unaffected by hour filters. Label footprint visuals accordingly.

## Experiment

Stage 5 distributes the common fixed footprint equally across all assigned users for its user-level comparison. It does not allocate by the users' order counts. Preserve this method for reproducing the Stage 5 results. The experiment group and customer slicers must not directly filter the store-night footprint. Decide and document the footprint scope for any new filtered experiment estimate before publishing it.

## Limitations

No historical activation dates or closure history are available. If these become available, obtain an approved eligibility rule and rebuild the date grid. The current end date is the last observed order date, matching Stage 4. A future operational calendar should use an authoritative reporting horizon if costs can continue after the final order. The current data cannot establish the cost of such an unobserved tail.

