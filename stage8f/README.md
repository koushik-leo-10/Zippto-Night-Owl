# Stage 8F — Static UI/UX and QA review

## Outcome

[Open the review-copy PBIP](project/Zippto%20Night%20Owl.pbip). The project is a separate copy of Stage 8E with presentation-only edits. The semantic model is byte-for-byte identical to Stage 8E. The six main pages, two drill-through pages and six tooltip pages remain in the project.

Power BI Desktop and its tabular engine were unavailable. No PBIX exists in this delivery. Opening, refreshing, rendering, clicking, DAX execution, Power Query execution and runtime performance remain unverified.

## Review evidence

| Evidence | Result |
| --- | --- |
| PBIR and reference checks | 4,524 passed |
| Source-data checks using pandas and SQLite | 124 passed |
| Prior Stage 8C Python checks | 139 passed in the saved report |
| Prior Stage 8C DAX checks | 139 NOT RUN in the saved report |
| Semantic model preservation | Exact file match with Stage 8E |
| Project regeneration | 206 project files match a fresh build |
| Desktop interaction and visual tests | NOT RUN |

See [structural QA](structural_qa.md), [page review](design_review.md), [model review](model_review.md), [Desktop checklist](desktop_checklist.md) and [known issues](known_issues.md).

## Files inspected

The review covered the Stage 8E PBIP, report and semantic model folders, all page and visual definitions, navigation and filter inventories, tooltip and drill-through definitions, and Stage 8E validation scripts and reports. The Stage 8B model and store-night documentation, Stage 8C measure definitions and reconciliation, Stage 8D report source and schema registry, Stage 3 metric export, Stage 4 cost outputs, Stage 5 group outputs and Stage 2 cleaned source files informed the analytical checks.

## Changes

The review copy uses consistent title and card styling, explicit alternative text on non-textbox visuals and a reading-order tab sequence. The Demand and Revenue charts use a taller two-row grid. Executive visuals align to the shared grid. Statistical card labels identify the 95% interval and Holm adjustment. The fixed launch annotation states that it does not respond to filters.

A night-only city chart and an experiment contribution chart previously used an operational all-period margin colour expression. The review copy uses neutral marks for those charts. Other teal marks use a darker shade for contrast on white. No base measures, relationships, queries, filter bindings or visual data fields changed.

The [change log](change_log.json) records visual-level edits. [Visual audit](validation/visual_audit.csv) and [page audit](validation/page_audit.csv) describe the resulting definitions.

## Reproduce

From the workspace root with pandas, jsonschema and referencing installed, run

```powershell
python -B stage8f/validate_structure.py
python -B stage8f/validate_source.py
python -B stage8f/audit.py
python -B stage8f/collect_references.py
```

To generate a fresh review copy, use `python -B stage8f/prepare_review.py --output <new-directory>`. The builder refuses to overwrite an existing project. Keep the project folders together. Source paths remain those in the Stage 8E model.

Stop here for approval before Stage 8G.
