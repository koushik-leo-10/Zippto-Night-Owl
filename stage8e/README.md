# Stage 8E — Interactive Power BI project

## Delivery status

The [PBIP source project](project/Zippto%20Night%20Owl.pbip) is a separate copy of Stage 8D. It retains the six main pages and adds two drill-through pages and six hidden tooltip pages. The project contains authored PBIR definitions for synchronized slicers, navigation, tooltips, cross-filter rules, dynamic titles and selected conditional colours. It also adds display-only comparison measures.

Power BI Desktop and its tabular engine were unavailable. No PBIX was produced. The project has not been opened, refreshed or clicked in Desktop. The interaction definitions are authored and structurally checked, with actual behavior still unverified.

## Files

- [Navigation and filter guide](navigation_and_filters.md)
- [Tooltip guide](tooltips.md)
- [Navigation inventory](navigation_inventory.csv)
- [Filter inventory](filter_inventory.csv)
- [Tooltip bindings](tooltip_inventory.csv)
- [Cross-filter rules](cross_filter_inventory.csv)
- [Structural validation](validation/structure.json)
- [Source-data filter tests](validation/source_filter_tests.csv)
- [Desktop test plan](desktop_test_plan.md)
- build_interactions.py and display_additions.py generate the project in a new directory.
- validate_structure.py, validate_filters.py and export_inventory.py reproduce the local checks and inventories.

## Local validation

From the workspace root, with pandas, jsonschema and referencing installed, run

```powershell
python -B stage8e/validate_structure.py
python -B stage8e/validate_filters.py
python -B stage8e/export_inventory.py
```

The structural check passed 3,566 checks, including PBIR schema validation, field references, navigation targets, drill-through bindings, layout bounds, and preservation of the Stage 8D model tables, relationships and original measures. The source-data test passed 124 checks using pandas and SQLite. These checks do not execute DAX, Power Query, visual actions or report rendering.

The source has 4,420 assigned users without launch orders and 896 eligible store-nights. No eligible store-night has zero orders in this snapshot. A separate allocation unit test exercises the empty-night branch using the source cost parameter.

## Rebuilding

Run `python -B stage8e/build_interactions.py --output <new-directory>` to create a fresh project. The script refuses to overwrite an existing directory. The default destination is stage8e/project. Generated source data paths remain those in the Stage 8D model. Keep the workspace accessible to Desktop.

Open the PBIP in Power BI Desktop, refresh and follow the [test plan](desktop_test_plan.md). Save a PBIX copy from Desktop only after the checks pass. Stage 8D and earlier outputs remain unchanged.

## Limitations

The authored reset action is Clear All Slicers. Confirm in Desktop that synchronized selections clear on every relevant page. Bookmarks were deferred because their saved visual state needs Desktop verification. The existing executive narrative is a static launch snapshot and does not respond to filters. Label it as such when presenting filtered results.

The Stage 8C DAX reconciliation and the Stage 8D Desktop rendering checks remain outstanding. Conditional colour, tooltip placement, title expressions and drill-through behavior also need Desktop verification.
