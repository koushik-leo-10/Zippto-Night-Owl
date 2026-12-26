# Desktop interaction test plan

All Desktop tests below remain NOT RUN. Record actual values and screenshots after opening and refreshing the PBIP.

| Test | Expected result | Status |
| --- | --- | --- |
| Open project and refresh | Six main pages render, model refresh succeeds, no DAX or M errors | NOT RUN |
| City and date range | Orders and original-order refunds match source_filter_tests.csv for the same city and dates | NOT RUN |
| Week and date range | Both filters intersect, with no pre-launch orders included in launch metrics | NOT RUN |
| Hour 3 and hour 4 | 03:59:59 is Night and 04:00:00 is Day | NOT RUN |
| Period and hour | Fixed costs follow Stage 8B allocation and are zero in Day scope | NOT RUN |
| Experiment city and date | Assigned users remain the selected home-city population even when dates change | NOT RUN |
| Experiment groups | Lift compares both groups and group-level outcomes include zero-order users | NOT RUN |
| Empty store-night | Eligible nights remain in the calendar and their fixed costs are retained | NOT RUN |
| Refunds | Filter by original order date, city and period | NOT RUN |
| City drill-through | Only stores belonging to the selected city have values | NOT RUN |
| Store drill-through | Detail shows the selected store and inherited context | NOT RUN |
| Navigation | Active indication, Home, Back and all page links work | NOT RUN |
| Reset | Clear All Slicers clears synchronized selections and restores default scope | NOT RUN |
| Tooltips | Each hover shows the intended definition and context | NOT RUN |
| Titles and colours | Titles retain chart names and reflect scope, negative margin uses red | NOT RUN |
| Export | Store detail exports only the selected aggregate rows | NOT RUN |

Run the Stage 8C reconciliation in DAX Query View and compare persisted measures before treating the report as validated. Inspect native visual role mappings, tooltip bindings and button actions if Desktop reports errors. Save the exact discrepancies and retest after correction.
