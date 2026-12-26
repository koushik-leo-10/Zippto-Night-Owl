# Zippto Night Owl design specification

## Scope

Use this specification and the six SVG references to build a Figma design system. No native Figma file was created. The references are schematic layouts derived from the Stage 8F PBIP. They contain placeholder values and plot areas. They are not Power BI screenshots.

## Colour styles

| Style | Value | Use |
| --- | --- | --- |
| Brand / Midnight | #0A0F1E | Header, text and dark surfaces |
| Brand / Orange | #FF5722 | Active navigation and emphasis |
| Brand / Teal | #00C4B4 | Brand accent on dark surfaces |
| Status / Negative | #FF4C4C | Negative marks with a text label |
| Data / Teal on white | #007E75 | Chart marks on white |
| Surface / Canvas | #F2F5F8 | Page background |
| Surface / Card | #FFFFFF | Cards and charts |
| Border / Subtle | #DCE2EA | Card borders and dividers |
| Text / Secondary | #334155 | Supporting copy |
| Text / Muted | #475569 | Axis labels and secondary text |

Use navy text on orange. Bright teal on white has low contrast, so use the darker data teal for small marks on white. Always pair negative colour with a sign or label.

## Typography

Use Segoe UI throughout the dashboard. Use Segoe UI Semibold for headings.

| Style | Size | Weight | Use |
| --- | --- | --- | --- |
| Page title | 24 pt | Semibold | Header |
| Page subtitle | 11 pt | Regular | Scope and context |
| KPI title | 11 pt | Semibold | Metric label |
| KPI value | 22 pt | Semibold | Main value |
| Chart title | 12 pt | Semibold | Visual heading |
| Supporting text | 11–13 pt | Regular | Filter guidance and annotations |

For Canva slides, use 32–38 pt titles, 20–24 pt body text and 12–14 pt source lines on a 16:9 canvas. Review at presentation size.

## Grid and spacing

The PBIP main canvas is 1440 × 1052 px. Use 24 px outer margins and 12 px gutters for data visuals. The navigation row uses 4 px gaps. Keep the header, navigation and filter band in the same positions on all six pages.

The reference SVGs include an extra 40 px caption area below the canvas to identify them as design references. Exclude that area when recreating the dashboard frame.

Spacing tokens are 4, 8, 12, 16 and 24 px. Align data visuals to the grid in layout_manifest.csv. The Demand page uses three columns and two chart rows. Other pages use their existing Stage 8F positions.

## Reusable Figma components

| Component | Variants | Specification |
| --- | --- | --- |
| Header | Main | Navy fill, 80 px high, 20 px inset, white title and muted subtitle |
| Navigation / Button | Active, Default, Back, Reset | 42 px high, 180 px navigation width or 140 px utility width, 7 px radius |
| Filter / Dropdown | Default, Selected, Focus | 104 px high, white surface, 8 px inset, field label above selection |
| Filter / Range | Default, Selected, Focus | 265 × 104 px, show both date bounds |
| KPI / Card | Standard, Comparison, Tooltip | White surface, 8 px radius, 12 px inset, label above value |
| Chart / Panel | Bar, Column, Line, Waterfall, Table | White surface, 8 px radius, clear title and units, room for axes |
| Note / Scope | Static, Filter guidance | White surface, explicit scope and update status |
| Icon / Navigation | Home, Back, Reset, Chevron | 16 px outline, 2 px stroke, accompanying text label |

Create component properties for label, value, unit, state and chart type. Use Auto Layout for component internals. Add a visible focus state and maintain a logical keyboard order. Use icons only as supporting cues.

## Six frames

1. Executive Overview uses six headline cards, period and weekly comparisons, a city table and an explicitly fixed launch note.
2. Demand and Revenue uses three KPI cards and six charts in a three-column, two-row grid. Check hourly label sampling.
3. Unit Economics uses four KPI cards and a two-column chart grid. Use signed margins and a cost bridge.
4. Customer Behaviour uses four KPI cards and a two-column chart grid. Label signup-month activity as active buyers.
5. Delivery Operations uses four KPI cards and a two-column chart grid. Identify refund share as a share of gross GMV.
6. Experiment and Growth uses six KPI cards and four charts. State the assigned-user denominator and the scope of saved intervals.

## Responsive review

Keep the desktop frame fixed to the PBIP layout. For a presentation or a narrow review frame, stack chart panels and wrap navigation only in a separate design variant. Do not imply that this variant is a Power BI mobile layout. Check long labels, 24-hour axis sampling, date inputs and focus order at the intended viewport.

## Manual Figma steps

Create a Figma file, add the colour and text styles, then create the components above. Import each SVG as a locked reference layer, recreate the frame at 1440 × 1052 px and replace schematic plot areas with editable component instances. Use the manifest for exact positions. Add prototype links between the six frames. Review accessibility and contrast after building the components.
