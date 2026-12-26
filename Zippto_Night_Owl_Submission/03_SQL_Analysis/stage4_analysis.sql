-- Run after views.sql on the connection with Stage 3 attached as base.
-- Monetary results below are INR. Fixed allocation can produce fractional units.
-- Revenue waterfall by period
SELECT order_period, SUM(order_count) AS orders,
       SUM(gmv_u)/10000.0 AS gross_gmv, SUM(refund_u)/10000.0 AS refunds,
       SUM(gmv_u+refund_u)/10000.0 AS net_gmv, SUM(discount_u)/10000.0 AS discounts,
       SUM(sales_u)/10000.0 AS net_sales_before_refunds,
       SUM(platform_u)/10000.0 AS platform_revenue, SUM(fee_u)/10000.0 AS delivery_fees,
       SUM(platform_u+fee_u)/10000.0 AS revenue, SUM(rider_u)/10000.0 AS rider_cost,
       SUM(packaging_u)/10000.0 AS packaging_cost, SUM(fixed_u)/10000.0 AS night_store_cost,
       SUM(platform_u+fee_u-rider_u-packaging_u-fixed_u)/10000.0 AS contribution
FROM s4_reporting GROUP BY order_period;

-- City and period profitability
SELECT city, order_period, SUM(order_count) AS orders,
       SUM(platform_u+fee_u-rider_u-packaging_u-fixed_u)/10000.0 AS contribution,
       SUM(platform_u+fee_u-rider_u-packaging_u-fixed_u)/(10000.0*NULLIF(SUM(order_count),0)) AS per_order
FROM s4_reporting GROUP BY city, order_period ORDER BY city, order_period;

-- Hour profitability
SELECT hour, SUM(order_count) AS orders,
       SUM(platform_u+fee_u-rider_u-packaging_u-fixed_u)/10000.0 AS contribution,
       SUM(platform_u+fee_u-rider_u-packaging_u-fixed_u)/(10000.0*NULLIF(SUM(order_count),0)) AS per_order
FROM s4_reporting GROUP BY hour ORDER BY hour;

-- Four-hour band profitability
SELECT hour_band, SUM(order_count) AS orders,
       SUM(platform_u+fee_u-rider_u-packaging_u-fixed_u)/10000.0 AS contribution,
       SUM(platform_u+fee_u-rider_u-packaging_u-fixed_u)/(10000.0*NULLIF(SUM(order_count),0)) AS per_order
FROM s4_reporting GROUP BY hour_band ORDER BY hour_band;

-- Calendar includes zero-order store-nights
SELECT store_id, city, service_date, orders, fixed_u/10000.0 AS fixed_cost
FROM s4_calendar ORDER BY service_date, city, store_id;
