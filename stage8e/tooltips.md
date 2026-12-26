# Tooltip guide

Six hidden report pages contain supporting measures and definitions. Their bindings are listed in tooltip_inventory.csv.

| Tooltip | Supporting values | Definition |
| --- | --- | --- |
| City performance | Delivered orders, net GMV, margin per order | Net GMV subtracts refunds attributed to original orders. Margin includes allocated fixed costs. |
| Hourly profitability | Orders, contribution, rider cost | Hours are IST. Fixed cost follows Stage 8B hourly allocation. |
| Night and Day | Orders, AOV, margin per order | Night is 00:00 to before 04:00 IST. |
| Customer behaviour | Unique customers, night customers, night repeat rate | Repeat means at least two selected night orders divided by night customers. |
| Delivery performance | On-time percentage, duration, refund rate | On time means delivered duration is at or below the promise. Refund rate is refunded GMV divided by gross GMV. |
| Experiment outcomes | Assigned users, conversion, night orders per assigned user | All assigned users remain in the denominator. |

Tooltip pages inherit the source visual context when rendered as intended. Verify the hover content and city, hour and group context in Desktop. The tooltip bindings have passed structural checks only.
