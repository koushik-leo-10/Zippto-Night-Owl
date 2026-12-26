# Metric definitions and filter behavior

The catalog gives the exact DAX formula and display format. All public order, revenue, customer and delivery metrics use the launch window, except Delivered Orders All Weeks, which supports Q1. Launch begins 28 September 2026 at 00:00 IST. Night is 00:00 inclusive to 04:00 exclusive. DimTime is derived from the Stage 8B local-clock hour.

## Financial definitions

Gross GMV is delivered merchandise value. Refund Amount is the positive magnitude of signed refund GMV, attributed to the original order's date, city and hour. Net GMV subtracts that amount. AOV is gross GMV divided by delivered orders.

Stage 4 base net revenue is the cost-sheet margin fraction times (GMV minus discount), plus delivery fee revenue. Refund revenue reversals are excluded from the base case. Rider cost is the per-hour lookup on each order; packaging is the cost-sheet amount per delivered order. Contribution subtracts both variable costs and the allocated fixed footprint.

Night Store Cost sums FactFixedCostAllocation. It includes the cost of empty store-nights, allocated across the four night hours for hourly analysis. Eligible Store Nights and Zero Order Store Nights read the full calendar and do not respond to hour filters. Use the allocated cost for hour-filtered profitability and never add it to the full calendar cost.

City, store, date and hour filters work through the Stage 8B dimensions. Operational margin is blank when experiment, customer or rider dimensions are directly filtered because the fixed-cost allocation does not support those scopes. Use the experiment-specific measures for group economics. Fact columns should not be used as slicers. Direct fact filters can bypass these safeguards.

## Customers and delivery

Unique Customers counts customers with at least one selected delivered order. Night Repeat Rate divides customers with at least two selected night orders by customers with at least one. Average Orders per Customer uses active customers. FrequencyBands contains proposed nonoverlapping presentation bands of 1, 2–3, 4–5 and 6+ orders. The disconnected table does not redefine the original repeat-rate metric.

On-time orders have delivered_minutes less than or equal to promised_minutes. Refund Rate is refunded GMV divided by gross GMV. Average Delivery Duration is the mean delivered_minutes.

## Audit metrics

Duplicate Rows Removed reads Stage2RowFlow, while UTC Raw Rows reads the Stage 3 raw audit result. These are global source-audit values. The cleaned fact cannot reconstruct removed rows or original UTC formats. Duplicate Order IDs in Cleaned Data checks the current full fact independently of report filters.

