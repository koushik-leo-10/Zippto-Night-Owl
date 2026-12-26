# Measure catalog

Home table for all measures is FactOrders.

## Delivered Orders All Weeks

All cleaned delivered orders, including pre-launch. Q1 uses this measure.

Format: #,0

```dax
Delivered Orders All Weeks =
COALESCE(COUNTROWS(FactOrders), 0)
```

## Delivered Orders

Launch-period delivered orders, intersecting the current date filter.

Format: #,0

```dax
Delivered Orders =
CALCULATE([Delivered Orders All Weeks], KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE()))
```

## Gross Merchandise Value

Gross delivered merchandise value since launch.

Format: ₹#,0.00

```dax
Gross Merchandise Value =
CALCULATE(COALESCE(SUM(FactOrders[gmv]), 0), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE()))
```

## Discount Amount

Discounts on delivered orders.

Format: ₹#,0.00

```dax
Discount Amount =
CALCULATE(COALESCE(SUM(FactOrders[discount]), 0), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE()))
```

## Delivery Fee Revenue

Delivery fees on delivered orders.

Format: ₹#,0.00

```dax
Delivery Fee Revenue =
CALCULATE(COALESCE(SUM(FactOrders[delivery_fee]), 0), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE()))
```

## Refund Amount

Positive refunded GMV attributed to original order date, city and hour.

Format: ₹#,0.00

```dax
Refund Amount =
-CALCULATE(COALESCE(SUM(FactRefunds[gmv]), 0), KEEPFILTERS(FactRefunds[original_order_since_launch] = TRUE()))
```

## Net GMV

Merchandise value after attributed refunds.

Format: ₹#,0.00

```dax
Net GMV =
[Gross Merchandise Value] - [Refund Amount]
```

## Average Order Value

Gross GMV per delivered order.

Format: ₹#,0.00

```dax
Average Order Value =
DIVIDE([Gross Merchandise Value], [Delivered Orders])
```

## Night Orders

00:00–03:59:59 IST; 04:00 belongs to Day.

Format: #,0

```dax
Night Orders =
CALCULATE([Delivered Orders], KEEPFILTERS(DimTime[Period] = "Night"))
```

## Day Orders

All other local hours.

Format: #,0

```dax
Day Orders =
CALCULATE([Delivered Orders], KEEPFILTERS(DimTime[Period] = "Day"))
```

## Night Order Share

Night orders divided by delivered orders in the selected scope.

Format: 0.00%

```dax
Night Order Share =
DIVIDE([Night Orders], [Delivered Orders])
```

## Net Revenue

Stage 4 base platform revenue plus delivery fees; excludes refund revenue reversals.

Format: ₹#,0.00

```dax
Net Revenue =
([Gross Merchandise Value] - [Discount Amount]) * SELECTEDVALUE(CostConfig[gross_margin_on_goods]) + [Delivery Fee Revenue]
```

## Rider Cost

Hourly rider cost summed over delivered orders.

Format: ₹#,0.00

```dax
Rider Cost =
CALCULATE(COALESCE(SUM(FactOrders[RiderCostPerOrder]), 0), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE()))
```

## Packaging Cost

Packaging cost per delivered order from CostConfig.

Format: ₹#,0.00

```dax
Packaging Cost =
[Delivered Orders] * SELECTEDVALUE(CostConfig[packaging_cost_per_order])
```

## Total Variable Costs

Rider and packaging costs.

Format: ₹#,0.00

```dax
Total Variable Costs =
[Rider Cost] + [Packaging Cost]
```

## Operational Cost Scope Valid

Fixed costs have no group, customer or rider allocation. Use experiment-specific measures for group economics.

Format: General

```dax
Operational Cost Scope Valid =
NOT (ISFILTERED(DimExperiment) || ISFILTERED(DimCustomer) || ISFILTERED(DimRider))
```

## Allocated Night Store Cost

Internal helper, allocated by store-night and hour. Do not use directly for group comparisons.

Format: ₹#,0.00

```dax
Allocated Night Store Cost =
COALESCE(SUM(FactFixedCostAllocation[AllocatedFixedCostINR]), 0)
```

## Night Store Cost

Full footprint for selected dates, cities, stores and hours, including empty nights.

Format: ₹#,0.00

```dax
Night Store Cost =
IF([Operational Cost Scope Valid], [Allocated Night Store Cost], BLANK())
```

## Total Variable and Fixed Costs

Variable costs plus allocated night store costs.

Format: ₹#,0.00

```dax
Total Variable and Fixed Costs =
IF([Operational Cost Scope Valid], [Total Variable Costs] + [Night Store Cost], BLANK())
```

## Contribution Margin

Stage 4 base contribution after fixed night cost.

Format: ₹#,0.00

```dax
Contribution Margin =
IF([Operational Cost Scope Valid], [Net Revenue] - [Total Variable and Fixed Costs], BLANK())
```

## Contribution Margin per Order

Contribution per delivered order. Blank for unsupported cost scope or zero orders.

Format: ₹#,0.00

```dax
Contribution Margin per Order =
DIVIDE([Contribution Margin], [Delivered Orders])
```

## Contribution Margin by City

Use DimCity[City] as the grouping field.

Format: ₹#,0.00

```dax
Contribution Margin by City =
[Contribution Margin]
```

## Contribution Margin by Hour Band

Use DimTime[HourBand] as the grouping field.

Format: ₹#,0.00

```dax
Contribution Margin by Hour Band =
[Contribution Margin]
```

## Unique Customers

Customers with a delivered order in the selected launch scope.

Format: #,0

```dax
Unique Customers =
CALCULATE(COALESCE(DISTINCTCOUNT(FactOrders[customer_id]), 0), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE()))
```

## Night Customers

Customers with at least one night order.

Format: #,0

```dax
Night Customers =
CALCULATE([Unique Customers], KEEPFILTERS(DimTime[Period] = "Night"))
```

## Night Repeat Customers

Night customers with at least two selected night orders.

Format: #,0

```dax
Night Repeat Customers =
VAR Customers = CALCULATETABLE(VALUES(FactOrders[customer_id]), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE()), KEEPFILTERS(DimTime[Period] = "Night"))
RETURN COALESCE(COUNTROWS(FILTER(Customers, [Night Orders] >= 2)), 0)
```

## Night Repeat Rate

Repeat night customers divided by night customers.

Format: 0.00%

```dax
Night Repeat Rate =
DIVIDE([Night Repeat Customers], [Night Customers])
```

## Average Orders per Customer

Orders per active customer in the selected scope.

Format: 0.00

```dax
Average Orders per Customer =
DIVIDE([Delivered Orders], [Unique Customers])
```

## Customers in Frequency Segment

Count active customers in selected nonoverlapping frequency bands.

Format: #,0

```dax
Customers in Frequency Segment =
VAR Customers = CALCULATETABLE(VALUES(FactOrders[customer_id]), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE()))
RETURN COALESCE(SUMX(FrequencyBands, VAR Lo = FrequencyBands[MinOrders] VAR Hi = FrequencyBands[MaxOrders] RETURN COUNTROWS(FILTER(Customers, VAR N = [Delivered Orders] RETURN N >= Lo && N <= Hi))), 0)
```

## On-Time Orders

Delivered duration at or below the promised duration.

Format: #,0

```dax
On-Time Orders =
CALCULATE([Delivered Orders], KEEPFILTERS(FactOrders[delivered_minutes] <= FactOrders[promised_minutes]))
```

## On-Time Delivery Percentage

On-time delivered orders divided by delivered orders.

Format: 0.00%

```dax
On-Time Delivery Percentage =
DIVIDE([On-Time Orders], [Delivered Orders])
```

## Refund Rate

Refunded GMV divided by gross GMV, not a count-based refund rate.

Format: 0.00%

```dax
Refund Rate =
DIVIDE([Refund Amount], [Gross Merchandise Value])
```

## Average Delivery Duration

Mean delivery duration in minutes for delivered orders.

Format: 0.00

```dax
Average Delivery Duration =
CALCULATE(AVERAGE(FactOrders[delivered_minutes]), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE()))
```

## Experiment Scope Valid

Experiment outcomes require a launch date and no store/rider filters.

Format: General

```dax
Experiment Scope Valid =
NOT (ISFILTERED(DimStore) || ISFILTERED(DimRider)) && CALCULATE(COUNTROWS(DimDate), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE())) > 0
```

## Assigned Users by Group

Count assigned users, including those with zero orders.

Format: #,0

```dax
Assigned Users by Group =
IF([Experiment Scope Valid], COALESCE(COUNTROWS(FactAssignment), 0), BLANK())
```

## Users with at Least One Night Order

Assigned users with at least one selected launch night order; all orders match assignments.

Format: #,0

```dax
Users with at Least One Night Order =
IF([Experiment Scope Valid], [Night Customers], BLANK())
```

## Night Orders by Experiment Group

Night orders in the selected assigned group.

Format: #,0

```dax
Night Orders by Experiment Group =
IF([Experiment Scope Valid], [Night Orders], BLANK())
```

## Night Orders per Assigned User

Night orders divided by all assigned users in the group.

Format: 0.000000

```dax
Night Orders per Assigned User =
DIVIDE([Night Orders by Experiment Group], [Assigned Users by Group])
```

## Conversion Rate

Share of assigned users with at least one selected night order.

Format: 0.00%

```dax
Conversion Rate =
DIVIDE([Users with at Least One Night Order], [Assigned Users by Group])
```

## GMV per Assigned User

Gross GMV per assigned user.

Format: ₹#,0.00

```dax
GMV per Assigned User =
IF([Experiment Scope Valid], DIVIDE([Gross Merchandise Value], [Assigned Users by Group]), BLANK())
```

## All Assigned Users

Global assignment denominator for Stage 5 fixed-cost allocation.

Format: #,0

```dax
All Assigned Users =
CALCULATE(COUNTROWS(FactAssignment), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimCustomer), REMOVEFILTERS(DimExperiment))
```

## Experiment Common Fixed Cost

Global fixed footprint for selected dates, allocated equally to all assigned users as in Stage 5.

Format: ₹#,0.00

```dax
Experiment Common Fixed Cost =
CALCULATE([Allocated Night Store Cost], REMOVEFILTERS(DimCity), REMOVEFILTERS(DimStore), REMOVEFILTERS(DimCustomer), REMOVEFILTERS(DimRider), REMOVEFILTERS(DimExperiment), REMOVEFILTERS(DimTime))
```

## Contribution Margin per Assigned User

Stage 5 total contribution per assigned user. Time-of-day filtering is unsupported for this metric.

Format: ₹#,0.00

```dax
Contribution Margin per Assigned User =
IF([Experiment Scope Valid] && NOT ISFILTERED(DimTime), DIVIDE([Net Revenue] - [Total Variable Costs], [Assigned Users by Group]) - DIVIDE([Experiment Common Fixed Cost], [All Assigned Users]), BLANK())
```

## Treatment Assigned Users

Treatment sample size, ignoring group selection.

Format: #,0

```dax
Treatment Assigned Users =
CALCULATE([Assigned Users by Group], REMOVEFILTERS(DimExperiment), DimExperiment[experiment_group] = "free_delivery")
```

## Control Assigned Users

Control sample size, ignoring group selection.

Format: #,0

```dax
Control Assigned Users =
CALCULATE([Assigned Users by Group], REMOVEFILTERS(DimExperiment), DimExperiment[experiment_group] = "control")
```

## Treatment Night Orders per Assigned User

Treatment night demand per assigned user.

Format: 0.000000

```dax
Treatment Night Orders per Assigned User =
CALCULATE([Night Orders per Assigned User], REMOVEFILTERS(DimExperiment), DimExperiment[experiment_group] = "free_delivery")
```

## Control Night Orders per Assigned User

Control night demand per assigned user.

Format: 0.000000

```dax
Control Night Orders per Assigned User =
CALCULATE([Night Orders per Assigned User], REMOVEFILTERS(DimExperiment), DimExperiment[experiment_group] = "control")
```

## Treatment vs Control Lift

Relative lift in night orders per assigned user.

Format: 0.00%

```dax
Treatment vs Control Lift =
VAR TreatmentValue = [Treatment Night Orders per Assigned User]
VAR ControlValue = [Control Night Orders per Assigned User]
RETURN IF(NOT ISBLANK(TreatmentValue) && NOT ISBLANK(ControlValue), DIVIDE(TreatmentValue - ControlValue, ABS(ControlValue)), BLANK())
```

## Treatment Conversion Rate

Treatment night conversion.

Format: 0.00%

```dax
Treatment Conversion Rate =
CALCULATE([Conversion Rate], REMOVEFILTERS(DimExperiment), DimExperiment[experiment_group] = "free_delivery")
```

## Control Conversion Rate

Control night conversion.

Format: 0.00%

```dax
Control Conversion Rate =
CALCULATE([Conversion Rate], REMOVEFILTERS(DimExperiment), DimExperiment[experiment_group] = "control")
```

## Conversion Difference

Absolute difference in proportions; multiply by 100 for percentage points.

Format: 0.00%

```dax
Conversion Difference =
IF(NOT ISBLANK([Treatment Conversion Rate]) && NOT ISBLANK([Control Conversion Rate]), [Treatment Conversion Rate] - [Control Conversion Rate], BLANK())
```

## Conversion Relative Lift

Relative change in night conversion.

Format: 0.00%

```dax
Conversion Relative Lift =
DIVIDE([Conversion Difference], ABS([Control Conversion Rate]))
```

## Conversion Difference SE

Unpooled sample-variance standard error, matching Stage 5's ddof=1 calculation.

Format: 0.000000

```dax
Conversion Difference SE =
VAR TreatmentValue = [Treatment Conversion Rate] VAR ControlValue = [Control Conversion Rate]
VAR NT = [Treatment Assigned Users] VAR NC = [Control Assigned Users]
RETURN IF(NT > 1 && NC > 1, SQRT(DIVIDE(TreatmentValue * (1-TreatmentValue), NT-1) + DIVIDE(ControlValue * (1-ControlValue), NC-1)), BLANK())
```

## Conversion Difference CI Low

Lower 95% unpooled normal interval for absolute conversion difference.

Format: 0.00%

```dax
Conversion Difference CI Low =
IF(NOT ISBLANK([Conversion Difference SE]), [Conversion Difference] - 1.959963984540054 * [Conversion Difference SE], BLANK())
```

## Conversion Difference CI High

Upper 95% unpooled normal interval for absolute conversion difference.

Format: 0.00%

```dax
Conversion Difference CI High =
IF(NOT ISBLANK([Conversion Difference SE]), [Conversion Difference] + 1.959963984540054 * [Conversion Difference SE], BLANK())
```

## Conversion Z P Value

Two-sided pooled two-proportion z test, unadjusted.

Format: 0.000000E+00

```dax
Conversion Z P Value =
VAR NT = [Treatment Assigned Users] VAR NC = [Control Assigned Users]
VAR PooledRate = DIVIDE([Treatment Conversion Rate] * NT + [Control Conversion Rate] * NC, NT + NC)
VAR SE = SQRT(PooledRate * (1-PooledRate) * (DIVIDE(1, NT) + DIVIDE(1, NC)))
VAR Z = DIVIDE([Conversion Difference], SE)
RETURN IF(NT > 0 && NC > 0 && SE > 0, 2 * NORM.S.DIST(-ABS(Z), TRUE()), BLANK())
```

## Conversion Significant 05

Unadjusted 5% test only; use Stage 5 Holm p for the primary family.

Format: General

```dax
Conversion Significant 05 =
IF(ISBLANK([Conversion Z P Value]), BLANK(), [Conversion Z P Value] < 0.05)
```

## Experiment Variable Margin per Assigned User

Variable contribution per assigned user before shared fixed cost.

Format: ₹#,0.00

```dax
Experiment Variable Margin per Assigned User =
IF([Experiment Scope Valid], DIVIDE([Net Revenue] - [Total Variable Costs], [Assigned Users by Group]), BLANK())
```

## Stage 5 Snapshot Scope Valid

Full experiment reference only; group comparison is already treatment versus control.

Format: General

```dax
Stage 5 Snapshot Scope Valid =
NOT (ISFILTERED(DimDate) || ISFILTERED(DimCity) || ISFILTERED(DimTime) || ISFILTERED(DimStore) || ISFILTERED(DimRider) || ISFILTERED(DimCustomer))
```

## Stage 5 Reference Difference

Select one Stage5Statistics metric to show its saved difference.

Format: 0.000000

```dax
Stage 5 Reference Difference =
IF([Stage 5 Snapshot Scope Valid], SELECTEDVALUE(Stage5Statistics[difference]), BLANK())
```

## Stage 5 Reference CI Low

Saved 95% lower difference interval, in the selected metric's units.

Format: 0.000000

```dax
Stage 5 Reference CI Low =
IF([Stage 5 Snapshot Scope Valid], SELECTEDVALUE(Stage5Statistics[difference_ci_low]), BLANK())
```

## Stage 5 Reference CI High

Saved 95% upper difference interval.

Format: 0.000000

```dax
Stage 5 Reference CI High =
IF([Stage 5 Snapshot Scope Valid], SELECTEDVALUE(Stage5Statistics[difference_ci_high]), BLANK())
```

## Stage 5 Reference P Value

Saved unadjusted test p-value.

Format: 0.000000E+00

```dax
Stage 5 Reference P Value =
IF([Stage 5 Snapshot Scope Valid], SELECTEDVALUE(Stage5Statistics[p_value]), BLANK())
```

## Stage 5 Reference Holm P

Saved Holm-adjusted p-value for the primary family.

Format: 0.000000E+00

```dax
Stage 5 Reference Holm P =
IF([Stage 5 Snapshot Scope Valid], SELECTEDVALUE(Stage5Statistics[holm_p]), BLANK())
```

## Stage 5 Reference Lift

Saved relative lift, converted from percentage points to a fraction.

Format: 0.00%

```dax
Stage 5 Reference Lift =
IF([Stage 5 Snapshot Scope Valid], DIVIDE(SELECTEDVALUE(Stage5Statistics[lift_pct]), 100), BLANK())
```

## Stage 5 Reference Lift CI Low

Saved lower relative-lift interval.

Format: 0.00%

```dax
Stage 5 Reference Lift CI Low =
IF([Stage 5 Snapshot Scope Valid], DIVIDE(SELECTEDVALUE(Stage5Statistics[lift_ci_low]), 100), BLANK())
```

## Stage 5 Reference Lift CI High

Saved upper relative-lift interval.

Format: 0.00%

```dax
Stage 5 Reference Lift CI High =
IF([Stage 5 Snapshot Scope Valid], DIVIDE(SELECTEDVALUE(Stage5Statistics[lift_ci_high]), 100), BLANK())
```

## Stage 5 Weekly Reference Lift

Saved weekly lift; group by disconnected Stage5WeeklyContrasts[week].

Format: 0.00%

```dax
Stage 5 Weekly Reference Lift =
IF([Stage 5 Snapshot Scope Valid], DIVIDE(SELECTEDVALUE(Stage5WeeklyContrasts[lift_pct]), 100), BLANK())
```

## Stage 5 Novelty Change pp

Late minus early lift in percentage points.

Format: 0.00

```dax
Stage 5 Novelty Change pp =
IF([Stage 5 Snapshot Scope Valid], SELECTEDVALUE(Stage5Novelty[late_minus_early_lift_percentage_points]), BLANK())
```

## Stage 5 Novelty Change P

Saved paired user-influence comparison of early and late lift.

Format: 0.000000E+00

```dax
Stage 5 Novelty Change P =
IF([Stage 5 Snapshot Scope Valid], SELECTEDVALUE(Stage5Novelty[change_p]), BLANK())
```

## Duplicate Rows Removed

Raw audit snapshot of removed exact and equivalent-ID duplicates; ignores report filters.

Format: #,0

```dax
Duplicate Rows Removed =
CALCULATE(SUM(Stage2RowFlow[removed_or_routed]), REMOVEFILTERS(Stage2RowFlow), Stage2RowFlow[step] IN {"exact_duplicate", "equivalent_order_id"})
```

## UTC Raw Rows

Raw UTC count from Stage 3 reference; not derivable from cleaned orders.

Format: #,0

```dax
UTC Raw Rows =
CALCULATE(MAX(Stage3MetricReference[decimal_value_12dp]), REMOVEFILTERS(Stage3MetricReference), Stage3MetricReference[q_no] = 11, Stage3MetricReference[metric] = "utc_raw_rows")
```

## Total Orders per Assigned User

Total launch orders per assigned user.

Format: 0.000000

```dax
Total Orders per Assigned User =
IF([Experiment Scope Valid], DIVIDE([Delivered Orders], [Assigned Users by Group]), BLANK())
```

## Day Orders per Assigned User

Day orders per assigned user.

Format: 0.000000

```dax
Day Orders per Assigned User =
IF([Experiment Scope Valid], DIVIDE([Day Orders], [Assigned Users by Group]), BLANK())
```

## Experiment Night Contribution per Assigned User

Stage 5 exploratory night margin per assigned user, including equal share of common fixed cost.

Format: ₹#,0.00

```dax
Experiment Night Contribution per Assigned User =
IF([Experiment Scope Valid] && NOT ISFILTERED(DimTime), DIVIDE(CALCULATE([Net Revenue] - [Total Variable Costs], KEEPFILTERS(DimTime[Period] = "Night")), [Assigned Users by Group]) - DIVIDE([Experiment Common Fixed Cost], [All Assigned Users]), BLANK())
```

## Experiment Contribution per Order

Stage 5 total contribution divided by delivered orders in the selected group.

Format: ₹#,0.00

```dax
Experiment Contribution per Order =
IF([Experiment Scope Valid] && NOT ISFILTERED(DimTime), DIVIDE([Contribution Margin per Assigned User] * [Assigned Users by Group], [Delivered Orders]), BLANK())
```

## Night Orders Difference

Treatment minus control night orders per assigned user.

Format: 0.000000

```dax
Night Orders Difference =
IF(NOT ISBLANK([Treatment Night Orders per Assigned User]) && NOT ISBLANK([Control Night Orders per Assigned User]), [Treatment Night Orders per Assigned User] - [Control Night Orders per Assigned User], BLANK())
```

## Night Orders Lift CI Low

Saved full-experiment bootstrap lift lower bound.

Format: 0.00%

```dax
Night Orders Lift CI Low =
IF([Stage 5 Snapshot Scope Valid], DIVIDE(CALCULATE(MAX(Stage5Statistics[lift_ci_low]), REMOVEFILTERS(Stage5Statistics), Stage5Statistics[metric] = "night_orders_per_user"), 100), BLANK())
```

## Night Orders Lift CI High

Saved full-experiment bootstrap lift upper bound.

Format: 0.00%

```dax
Night Orders Lift CI High =
IF([Stage 5 Snapshot Scope Valid], DIVIDE(CALCULATE(MAX(Stage5Statistics[lift_ci_high]), REMOVEFILTERS(Stage5Statistics), Stage5Statistics[metric] = "night_orders_per_user"), 100), BLANK())
```

## Night Orders Difference CI Low

Saved full-experiment difference interval lower bound.

Format: 0.000000

```dax
Night Orders Difference CI Low =
IF([Stage 5 Snapshot Scope Valid], CALCULATE(MAX(Stage5Statistics[difference_ci_low]), REMOVEFILTERS(Stage5Statistics), Stage5Statistics[metric] = "night_orders_per_user"), BLANK())
```

## Night Orders Difference CI High

Saved full-experiment difference interval upper bound.

Format: 0.000000

```dax
Night Orders Difference CI High =
IF([Stage 5 Snapshot Scope Valid], CALCULATE(MAX(Stage5Statistics[difference_ci_high]), REMOVEFILTERS(Stage5Statistics), Stage5Statistics[metric] = "night_orders_per_user"), BLANK())
```

## Night Orders Holm P

Holm-adjusted p-value for the full primary family.

Format: 0.000000E+00

```dax
Night Orders Holm P =
IF([Stage 5 Snapshot Scope Valid], CALCULATE(MAX(Stage5Statistics[holm_p]), REMOVEFILTERS(Stage5Statistics), Stage5Statistics[metric] = "night_orders_per_user"), BLANK())
```

## Night Orders Significant Holm 05

Full-experiment significance after Holm correction.

Format: General

```dax
Night Orders Significant Holm 05 =
IF(ISBLANK([Night Orders Holm P]), BLANK(), [Night Orders Holm P] < 0.05)
```

## Stage 5 Weekly Lift CI Low

Saved weekly lift interval lower bound; select a disconnected reference week.

Format: 0.00%

```dax
Stage 5 Weekly Lift CI Low =
IF([Stage 5 Snapshot Scope Valid], DIVIDE(SELECTEDVALUE(Stage5WeeklyContrasts[lift_ci_low]), 100), BLANK())
```

## Stage 5 Weekly Lift CI High

Saved weekly lift interval upper bound.

Format: 0.00%

```dax
Stage 5 Weekly Lift CI High =
IF([Stage 5 Snapshot Scope Valid], DIVIDE(SELECTEDVALUE(Stage5WeeklyContrasts[lift_ci_high]), 100), BLANK())
```

## Stage 5 Novelty Change CI Low pp

Saved lower bound on late minus early lift, in percentage points.

Format: 0.00

```dax
Stage 5 Novelty Change CI Low pp =
IF([Stage 5 Snapshot Scope Valid], SELECTEDVALUE(Stage5Novelty[change_ci_low]), BLANK())
```

## Stage 5 Novelty Change CI High pp

Saved upper bound on late minus early lift, in percentage points.

Format: 0.00

```dax
Stage 5 Novelty Change CI High pp =
IF([Stage 5 Snapshot Scope Valid], SELECTEDVALUE(Stage5Novelty[change_ci_high]), BLANK())
```

## Eligible Store Nights

Eligible footprint count; date, city and store filters apply. Hour filters do not change the footprint.

Format: #,0

```dax
Eligible Store Nights =
COALESCE(COUNTROWS(FactStoreNightCost), 0)
```

## Zero Order Store Nights

Eligible store-nights with no night orders.

Format: #,0

```dax
Zero Order Store Nights =
CALCULATE([Eligible Store Nights], KEEPFILTERS(FactStoreNightCost[ZeroOrder] = TRUE()))
```

## Assigned Users without Orders

Assigned users with no orders in the selected launch scope.

Format: #,0

```dax
Assigned Users without Orders =
IF([Experiment Scope Valid], COALESCE(COUNTROWS(EXCEPT(VALUES(FactAssignment[customer_id]), CALCULATETABLE(VALUES(FactOrders[customer_id]), KEEPFILTERS(DimDate[IsSinceLaunch] = TRUE())))), 0), BLANK())
```

## Duplicate Order IDs in Cleaned Data

Global cleaned-order duplicate ID check, ignoring report filters.

Format: #,0

```dax
Duplicate Order IDs in Cleaned Data =
CALCULATE(COUNTROWS(FactOrders) - DISTINCTCOUNT(FactOrders[order_id]), REMOVEFILTERS())
```
