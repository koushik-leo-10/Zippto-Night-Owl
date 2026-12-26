# Stage 8D — Zippto Night Owl report source

## Status

A six-page Power BI Project (PBIP) source is in [project](project/Zippto%20Night%20Owl.pbip). It contains native PBIR visual definitions and an import semantic model generated from the existing Stage 8B Power Query and Stage 8C DAX definitions. It is a source project, not a PBIX file.

Power BI Desktop and its tabular engine were unavailable in this environment. Opening, refreshing, compiling DAX and M, and rendering the visuals in Desktop remain unverified. The project must be opened and tested there before submission. The PNGs in [previews](previews) are offline source-data illustrations, not screenshots of Power BI. SVGs show the authored layout.

## Contents

- [Project](project/Zippto%20Night%20Owl.pbip) and its report and semantic model folders. Keep these together.
- [Visual inventory](visual_inventory.csv) lists titles, visual types, fields, positions and launch filters.
- [Page guide](page_guide.md) explains the six pages.
- [Desktop steps](desktop_steps.md) covers opening, refresh, validation and saving a PBIX.
- [PBIR validation](validation/pbir_checks.json) records schema, binding and layout checks.
- [Display validation](validation/display_checks.csv) records static model-reference and independent source-data checks.
- build_model.py and build_report.py generate the source. render_previews.py produces offline illustrations. validate_project.py and validate_display.py perform local checks.

## What was checked

The authored report has six pages, 53 content visuals and six page headers. The model contains 23 tables, 24 relationships and 104 measures, including 13 additional display measures. The PBIR schema and field-binding checks passed for 68 JSON files. The 140 static/Python checks passed. These checks do not execute DAX or Power Query and cannot establish that Desktop will render every visual correctly.

The current Stage 4 calendar contains 896 eligible store-nights and zero observed empty nights. The model retains the complete calendar and its allocation logic so future eligible empty nights are not dropped. Experiment denominators use the assignment table, including users without orders.

The executive narrative is a static launch-snapshot annotation. It does not change with filters or refresh. Review it against the refreshed reference results before reuse. Experiment confidence bounds and Holm p-values are saved Stage 5 statistics and are intentionally blank outside their supported full-sample scope.

## Reproduce local checks

Run from the workspace root with Python, pandas, jsonschema and referencing installed.

```powershell
python -B stage8d/validate_project.py
python -B stage8d/validate_display.py
```

For PNG regeneration, install matplotlib and run `python -B stage8d/render_previews.py`.

The source builders overwrite generated Stage 8D project files. Do not run them over edits made in Power BI Desktop. Work on a copy if you need to regenerate. The model uses absolute local source paths inherited from the workspace. After moving the workspace, update the pRoot value in the model's Power Query expressions or regenerate in a fresh copy at the new location.

## Scope and limitations

Stage 8D uses default page navigation and standard visual interactions only. Advanced drill-through, custom tooltips, reset buttons and design-system work are deferred. Cost measures return blank for unsupported customer, rider or experiment scopes rather than allocating operational fixed costs to those slices. Experiment contribution uses the Stage 5 shared fixed-cost allocation. Hourly fixed-cost allocation follows Stage 8B. Signup-month charts count observed active buyers and do not establish retention rates.
