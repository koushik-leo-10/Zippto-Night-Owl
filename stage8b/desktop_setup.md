# Power BI Desktop setup

1. Open Power BI Desktop and choose Transform data. Create a blank query for each .pq file in power_query. Rename each query exactly to its filename without .pq. In Advanced Editor replace the default expression with the file contents.
2. Start with pRoot, fnCsv, fnKey, fnIst and fnSourceTimestamp. Set pRoot to the workspace root. fnSourceTimestamp is a reference helper for raw source-specific parsing and is not used to reconvert cleaned timestamps.
3. Add CityMapping, DimCity, DimCustomer, DimStore, DimRider, CostRiderByHour, CostConfig, DimTime, FactAssignment, DimExperiment, FactOrders, FactRefunds, DimDate, FactStoreNightCost and FactFixedCostAllocation. Add Stage4CalendarReference and ValidationChecks. Add Stage5Statistics, Stage5Weekly and Stage5WeeklyContrasts if using the validated statistical references. Stage3MetricReference and Stage2RowFlow are optional disconnected audit references.
4. Disable Enable load for pRoot, all functions, CityMapping, CostConfig, CostRiderByHour, Stage4CalendarReference and ValidationChecks. Load the dimensions and facts listed in model.md. The three Stage5 queries are optional disconnected tables.
5. Refresh the preview and inspect errors. ValidationChecks must show PASS for the current snapshot. It compares the generated calendar with the saved Stage 4 calendar. The expected counts are snapshot checks, not permanent business rules. Reconcile changed data to a new approved reference rather than blindly updating constants.
6. Close and apply. In Model view remove any automatically detected relationships that are not in relationships.csv. Create the listed active 1:* single-direction relationships. Use DimDate[Date] as the date table and mark it as a date table. Disable automatic date/time for this file if using the shared calendar.
7. Check the boundary examples 00:00 Night, 03:59 Night, 04:00 Day and the launch timestamp 2026-09-28 00:00 IST. Confirm 316,981 total orders, 173,726 launch orders, 42,000 assignments and 896 store-nights. Confirm 4,420 assigned users have no launch orders.
8. Verify refund links against original orders and confirm fixed allocation totals. Test city, week, hour, period and group filters. Check that selecting a period does not reduce the assigned-user denominator. The full-population Stage 5 statistical references must be labeled as such.
9. Save a new PBIX or PBIP in a separately approved location. No report pages or DAX are included in Stage 8B.

Power Query may evaluate referenced queries more than once for local CSV sources. Disable load for staging queries, avoid unnecessary preview refreshes and use a governed columnar source if scale becomes a problem. Confirm refresh credentials and gateway access before publishing.


Optional audit references Stage3MetricReference and Stage2RowFlow are disconnected. Disable load unless you need them in a validation view. Stage5 reference tables are also disconnected and represent the full experiment scope.
