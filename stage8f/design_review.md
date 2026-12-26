# Page-by-page static design review

This review examines PBIR positions, field bindings, text and formatting properties. It does not assess rendered pixels. All rendering and keyboard behavior require Desktop confirmation.

## Executive Overview

Six headline cards establish the hierarchy above the period comparison, weekly contribution and city table. The review aligns both chart rows to the shared grid and keeps the two comparison cards beside the fixed launch note. The note now explicitly identifies its fixed full-launch scope. Night minus Day comparison cards intentionally remove the period filter while retaining other filters. An hour selection can make one side unavailable.

The city table is dense enough to warrant checking currency formatting and column widths after refresh. The fixed note must never be read as the selected-city result.

## Demand and Revenue

Three KPI cards lead into six charts. The original three-row arrangement gave charts only 204 px of height. The review uses two rows of 312 px charts, aligned on three equal columns. This gives axes more vertical room while reducing each chart width to 456 px. The hourly chart contains 24 possible categories, so label sampling and tooltips need inspection in Desktop.

Gross GMV, AOV and net revenue use distinct titles. The revenue measure includes delivery fees under the Stage 4 definition.

## Unit Economics

Night margin, fixed cost and break-even cards lead into the revenue-to-contribution waterfall and city, hour-band and period comparisons. The night-only city chart now uses neutral marks because the previous colour expression evaluated an all-period margin. Hour-band and period charts retain their context-sensitive margin colour.

Check that the waterfall renders its total and cost signs correctly. Break-even assumes unchanged observed variable contribution per order and the selected fixed footprint. Unsupported filter scopes can produce blanks.

## Customer Behaviour

The four cards sit above frequency, period behaviour, signup-month activity and city views. The frequency and period bars have room for category labels. The signup-month line counts active buyers by signup month and is not a retention-rate curve.

Customer-level filters can make operational fixed-cost measures unavailable elsewhere. Verify repeat-rate and frequency semantics under city, date and hour filters.

## Delivery Operations

Service cards precede city on-time, scheduled rider cost, period on-time and city refund charts. The refund measure is a share of gross GMV. The rider line shows the scheduled hourly rate and does not represent total rider spend.

Check duration units and the hour axis in Desktop. Refunds must follow original-order date, city and period.

## Experiment and Growth

The six cards show assignment sizes, lift, 95% lift bounds and a Holm-adjusted p-value. Weekly trends and group outcomes sit below. The contribution chart now uses a neutral mark because the operational margin colour did not apply to the experiment-specific allocation.

The confidence bounds are saved full-sample Stage 5 results. They should be blank outside their supported scope. Test selected group, city, date and hour behavior before sharing. A time-of-day filter makes experiment contribution unavailable by design.

## Shared design

All six main pages use the same header, navigation row, filter band and card baseline. Non-textbox visuals have authored alternative text and tab order follows the layout. The active navigation text uses navy on orange. The darker teal mark has a nominal 4.95:1 contrast against white. The original bright teal has 2.20:1 contrast against white. Orange and red are suitable as tested mark colours against white at 3.16:1 and 3.29:1, with labels and axis position carrying meaning as well.

These are colour-pair calculations from authored values. Actual rendering, theme overrides, focus indicators, text clipping and screen-reader behavior remain untested.
