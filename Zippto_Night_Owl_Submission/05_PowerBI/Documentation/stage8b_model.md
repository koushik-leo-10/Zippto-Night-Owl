# Model specification

## Design

Use several fact tables sharing dimensions. An order, a refund, an assigned user and a store-night have different row meanings. Keeping them separate avoids multiplying money or excluding users with no orders. The CSV specifications contain the full field list, types, key fields and transformations.

| Table | Role | One row represents |
|---|---|---|
| FactOrders | Loaded fact | Delivered order across all 16 weeks |
| FactRefunds | Loaded fact | Refund transaction linked to an original order |
| FactAssignment | Loaded fact | Assigned customer, including zero-order users |
| FactStoreNightCost | Loaded fact | Eligible store and launch-period date |
| FactFixedCostAllocation | Loaded fact | Eligible store, date and night hour |
| DimDate | Loaded dimension | Date in a Monday-based week |
| DimTime | Loaded dimension | Local hour, with four-hour band and period |
| DimCity | Loaded dimension | Canonical city |
| DimCustomer | Loaded dimension | Customer |
| DimStore | Loaded dimension | Store |
| DimRider | Loaded dimension | Rider |
| DimExperiment | Loaded dimension | Assignment group |

CostConfig, CostRiderByHour, CityMapping, pRoot, helper functions and Stage4CalendarReference are staging only. Stage5Statistics, Stage5Weekly and Stage5WeeklyContrasts are optional disconnected reference tables for the full validated experiment population. Do not present their confidence intervals as recalculated for arbitrary slicers.

## Relationships

Create the relationships in relationships.csv as active, one-to-many, single direction from the dimension to the fact. The order and refund facts do not directly join in the model. Their original-order linkage is checked in validation. Do not add active City-to-Store or City-to-Customer relationships because city already filters facts directly. The city on FactAssignment is the customer's home city. Validation found no order/home-city mismatches in the current data.

DimExperiment filters assignments and the order/refund facts using the group enriched from assignment. It does not filter the fixed-cost facts. DimDate and DimTime filter orders and attributed refunds, not assignments. This keeps the assigned population intact when date or period filters select outcomes. Do not relate assigned_at to the order calendar for experiment outcome analysis.

For a city-filtered experiment, use the assigned customer's home city as the population definition and verify that order city still agrees after refresh. If that assumption fails, resolve attribution before publishing city experiment results. Store and rider filters describe orders and should not silently redefine the experiment population.

Use DimTime[Period] and DimTime[HourBand] for time slicers. The order_period on a refund describes its transaction clock, so use original_order_period or the shared time dimension instead. Use the date relationship to OriginalOrderDate for refunds.

## Scope and calculations

Keep all delivered orders in FactOrders for Q1. Apply IsSinceLaunch or the order flag for launch metrics. Refund GMV is negative. Net GMV is delivered GMV plus signed attributed refunds. AOV uses gross GMV. On-time means delivered_minutes <= promised_minutes. Night repeat is the share of customers with at least one night order who have at least two in the selected scope. Refund rate is refunded GMV magnitude divided by gross GMV.

Stage 4 base revenue is 22% of (GMV minus discount) plus delivery fees. Rider cost uses the order's local hour and packaging is ₹7 per order. Base revenue does not reverse refunds. The separate refund sensitivity is documented in Stage 4. Fixed costs come from the eligible store-night footprint.

Stage 5 experiment contribution charges the common fixed footprint equally per assigned user. This differs from Stage 4's order-based allocation. Keep the experiment calculation separate. Never subtract both fixed-cost facts. Define the experiment's time scope and fixed-cost scope explicitly before using filtered financial comparisons. Group selection should not cause the treatment/control lift comparison to lose its comparison arm.

## Refresh

The model reads CSV and JSON files under pRoot. For Desktop use a local path. For service refresh, use an accessible governed data location or an on-premises gateway with the same paths and permissions. A local drive path alone is not accessible to a cloud refresh. Refresh Stage 2 and Stage 4 outputs together when inputs change. Refresh Stage 5 outputs before updating statistical reference visuals. No public sharing of customer-level files.


## Cleaning boundary

Power Query reads the Stage 2 outputs, so it does not repeat deduplication or convert already-local clocks. Stage 2 first removes exact full-row duplicates, checks repeated IDs for equality after city and timestamp normalization, and prefers app then earliest raw line for equivalent records. Conflicting IDs stop the pipeline. Tests and cancellations are excluded and refunds are routed separately. Raw legacy_pos timestamps are UTC and app timestamps are local IST. The reference fnSourceTimestamp documents this rule for raw input only. Cleaned timestamps carry +0530 and fnIst checks that offset before reading the local clock.

Stage 2 city_mapping.csv is the authoritative spelling map. Cleaned facts already contain canonical names, so no fuzzy matching is performed. Stage3MetricReference and Stage2RowFlow are disconnected audit references. Q10 and Q11 describe raw cleaning evidence and cannot be derived from delivered orders alone.
