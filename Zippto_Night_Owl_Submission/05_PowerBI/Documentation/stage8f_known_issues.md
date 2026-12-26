# Known issues and limitations

## Desktop verification required

Power BI Desktop was unavailable. The PBIP has not been opened or rendered in Desktop. No PBIX was created. DAX and M execution, refresh, visual-specific field roles, interaction behavior and performance remain unverified. The local schema checks cannot detect every Desktop compatibility issue.

The Demand and Revenue hourly chart has 24 possible categories in a 456 px width. Check label sampling and readability at the intended display size. Inspect long currency labels in cards and tooltips, and confirm the waterfall total and sign conventions.

## Analytical scope

The fixed executive note describes the full launch snapshot. It does not change with filters or refresh and must be updated if the reference snapshot changes. Night minus Day cards deliberately compare periods even if the Period slicer is selected. Hour filters can leave one period unavailable.

Store eligibility follows the Stage 4 assumption because historical activation and closure dates are unavailable. Empty store-nights do not occur in this snapshot. The allocation branch was tested using a synthetic unit fixture only.

Experiment intervals and p-values are saved Stage 5 results. They are not recalculated for arbitrary filters. Experiment contribution is unavailable under time-of-day filtering. Check that unsupported scopes appear blank in Desktop.

## Design and performance

The review changed definitions for card typography, labels, layout, alternative text, tab order and selected mark colours. Actual contrast may differ with theme overrides. Keyboard and screen-reader behavior require manual testing.

No bookmarks were authored in Stage 8E. Bookmark behavior is therefore outside the current project. No runtime performance measurements are available. The retained audit measures and high-cardinality columns should be reviewed with external dependencies before any optimization.
