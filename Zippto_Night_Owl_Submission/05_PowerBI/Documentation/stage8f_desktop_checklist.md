# Power BI Desktop manual verification checklist

Every test in this checklist is NOT RUN. Static checks and source-data comparisons are recorded separately in structural_qa.md. Record actual results, evidence and any failures before release.

| Test | Expected behavior | Actual status |
| --- | --- | --- |
| Open PBIP | Open the Stage 8F project with its report and semantic model folders intact. No parsing errors. | NOT RUN |
| Model loading | All 23 tables and 24 relationships load. Single-direction relationships match Stage 8B. | NOT RUN |
| Refresh | Local source paths resolve. Review credentials, privacy settings, M errors and row counts. | NOT RUN |
| DAX reconciliation | Run Stage 8C reconcile.dax in DAX Query View. Compare persisted model measures too. Export results and investigate every failure. | NOT RUN |
| Visual rendering | Inspect all six main pages, two detail pages and tooltip pages. Check titles, axes, units, card clipping, waterfall totals and labels. | NOT RUN |
| Accessibility | Use keyboard navigation and a screen reader. Check reading order, alternative text, focus visibility and contrast. | NOT RUN |
| City and date | Select each city and a launch date range. Match source_filter_tests.csv for the same scope. | NOT RUN |
| Week and period | Intersect week, date, hour and period filters. Pre-launch rows stay outside launch measures. | NOT RUN |
| Boundary | Verify 03:59:59 IST is Night and 04:00:00 IST is Day. | NOT RUN |
| Cross-filter | Select a city, hour band and week on the first five pages. Check target visuals and clear the selection. Experiment charts should remain isolated from one another. | NOT RUN |
| Experiment | Check control and treatment denominators, including zero-order users. Compare full-sample lift and group values with Stage 5. | NOT RUN |
| Fixed costs | Check ₹2,060,800 in the full launch footprint. Test the zero-order branch in a controlled copy and reconcile hourly allocations. | NOT RUN |
| Refund attribution | Filter by original-order date, city and period. Compare refund amounts with source checks. | NOT RUN |
| Drill-through | Right-click a city, then a store. Confirm the selected context and correct store list. | NOT RUN |
| Navigation | Test every page button, Home, Back and active-page indication. | NOT RUN |
| Tooltips | Hover city, hour, period, customer, delivery and experiment visuals. Verify definitions and filter context. | NOT RUN |
| Reset | Clear slicers and confirm synchronized selections reset across main pages. | NOT RUN |
| Titles and colours | Check dynamic scope labels, neutral night and experiment marks, and negative margin colours on supported charts. | NOT RUN |
| Bookmarks | No authored bookmarks are present. If added later, test saved filter state in a separate copy. | NOT APPLICABLE / NOT RUN |
| Export | Export the selected store detail table and verify filters, units and aggregate rows. | NOT RUN |
| Performance | Use Performance Analyzer for cold and repeated page loads, slicer changes and DAX queries. Record timings. | NOT RUN |
| Save | Save a PBIX copy from Desktop if supported. Reopen it and repeat key checks. | NOT RUN |

Use the Stage 8C reconciliation query and merge script as documented in stage8c/implementation.md. The query defines temporary measures, so also check the persisted measures used by the report.
