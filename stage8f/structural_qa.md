# Structural QA

The offline validator passed 4,524 checks with no errors. It checks PBIR JSON schemas against the local schema registry, field and measure references, navigation destinations, tooltip targets, drill-through bindings, visual bounds, overlap and synchronized slicer field consistency. It also verifies that report query bindings, filters, page interactions and the semantic model match Stage 8E.

The project contains six main pages, two drill-through pages, six tooltip pages and 185 visuals. The 31 slicers and 52 buttons are authored definitions. Their presence does not establish working interactions.

The fresh build matched all 206 delivered project files by hash. The [structural result](validation/structure.json) and [reproduction result](validation/reproduction.json) record these checks.

## Source-data checks

The 124 pandas and SQLite checks passed. They cover order uniqueness, city and date slices, week and period slices, the 04:00 boundary, original-order refunds, assigned-user denominators and fixed-cost allocation. The source has 4,420 assigned users with no launch orders. It has 896 eligible store-nights, no observed empty store-nights and ₹2,060,800 in fixed costs. A synthetic unit fixture checks the empty-night allocation branch using the source cost parameter.

The launch net GMV is ₹95,121,024.41 after ₹1,882,781.03 in attributed refunds. These agree with the Stage 4 reference. The source tests do not execute the PBIP model.

[Source check results](validation/source_filter_tests.csv) and [reference coverage](validation/reference_coverage.csv) provide the evidence. The [Stage 3 reference export](validation/stage3_reference_metrics.csv) preserves all 12 question results, including raw audit counts for Q10 and Q11. All 139 saved Stage 8C Python checks passed, while all 139 DAX results remain NOT RUN.

## Unverified

Schema validity does not prove visual role correctness or successful loading. DAX compilation, M evaluation, actual slicer sync, visual interactions, navigation, tooltip rendering, export and refresh require Power BI Desktop.
