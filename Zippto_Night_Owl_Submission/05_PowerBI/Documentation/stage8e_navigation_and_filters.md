# Navigation and filter behavior

## Navigation

The six main pages share a navigation row. The current page uses orange and the other page buttons use navy. Home opens Executive Overview. Back returns to the previous page. Reset filters uses the Clear All Slicers action. Detail pages include Home and Back.

City detail is bound to DimCity[City]. Right-click a city data point and choose Drill through > City detail. The store table is restricted to the selected city through display measures because DimCity does not directly filter DimStore. Right-click a store in that table and choose Drill through > Store detail. The detail table groups results by local date and hour for export.

The source visual must contain the matching dimension field. The store drill-through starts from the store table on City detail. Desktop must confirm the context and action behavior.

## Filters

| Filter | Field | Intended scope |
| --- | --- | --- |
| City | DimCity[City] | Synchronized across the six main pages. For experiments, city denotes assigned home city. |
| Date range | DimDate[Date] | Synchronized outcome dates. Measures still intersect with the launch boundary. |
| Week | DimDate[WeekSinceLaunch] | Synchronized launch week. Combines with the date range. |
| Hour | DimTime[Hour] | Synchronized IST order hour. |
| Night or Day | DimTime[Period] | Synchronized period. Night ends immediately before 04:00 IST. |
| Experiment group | DimExperiment[experiment_group] | Experiment page only. Comparison measures retain both arms where defined. |

Date and hour filters apply to outcomes. The assignment table retains all users in the selected city and group, including those without orders. Date and time do not filter assignments. Group comparisons use the Stage 8C measures that remove group selection when both arms are required.

Operational fixed-cost measures return blank for unsupported customer, rider or experiment scopes. Experiment contribution uses the Stage 5 common fixed-cost allocation and is blank under time-of-day filtering. A selected hour can leave a Night versus Day comparison blank when one period has no observations.

The six main pages synchronize slicer groups. Drill-through pages receive context from the selected data point and do not have their own synchronized slicers. The default drill-through binding requests additional filter context. Check this in Desktop.

## Cross-filtering

The first five pages explicitly request data filtering between data visuals. The Experiment page isolates chart selections from other visuals to protect the comparison and uses slicers for scope changes. Saved full-sample statistical results are blank outside the supported scope defined in Stage 8C.

The static executive snapshot does not update with filters. Dynamic chart titles and the two Night minus Day comparison cards follow the available filter context. Margin colours are intended to show negative values in red and other values in teal.
