# Power BI Desktop steps

1. Install or open a current Power BI Desktop version with Power BI Project and enhanced report format support. Open `project/Zippto Night Owl.pbip`. Keep the .Report and .SemanticModel folders alongside it.
2. If prompted, enable the relevant project format support and reopen Desktop. Inspect the six report tabs and the model. If Desktop reports a parsing error, retain the error text and resolve it before relying on the report.
3. Confirm that the Power Query source root points to this workspace. Refresh the model. Review any privacy or local-file access prompts and inspect query errors. The source files must remain accessible to the machine performing refresh.
4. Check that dimensions filter facts in one direction and that the assignment and store-night tables are loaded. Compare the row counts with Stage 8B validation. Verify that the six pages display the intended visuals and titles, including the waterfall and KPI cards.
5. Run `stage8c/queries/reconcile.dax` in DAX Query View following Stage 8C instructions. This query defines temporary reference measures. Also compare the persisted measures in the model with those results, especially when filter context differs. Review all failures and unsupported scopes.
6. Check the full launch scope against Stage 4 and Stage 5 reference outputs. Verify city and week selections, Night/Day boundaries, original-order refund attribution, assignment users without orders and complete eligible store-night costs. Check that saved experiment statistics disappear outside their supported scope.
7. Review chart formatting and interaction behavior in Desktop. Confirm that bars and totals, axis ordering, currency formats and labels render correctly. In particular, inspect the native card, table and waterfall role mappings, which were only checked against PBIR schemas offline.
8. Save a PBIX copy from Desktop if required. Capture actual screenshots after successful refresh and reconciliation. Do not treat the offline previews as screenshots.

The project source may need changes if Desktop rejects an authored definition. Make corrections in a working copy and record the error and validation result. No PBIX or Desktop-rendered screenshots are included in this delivery.
