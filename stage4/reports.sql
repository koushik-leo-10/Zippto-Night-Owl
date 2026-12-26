-- GROUPED is replaced by a whitelisted grouping in stage4_run.py.
-- REPORT
SELECT GROUP_COLUMNS
       SUM(order_count) AS orders, SUM(gmv_u) AS gmv_u,
       SUM(refund_u) AS refund_u, SUM(gmv_u+refund_u) AS net_gmv_u,
       SUM(discount_u) AS discount_u, SUM(sales_u) AS sales_u,
       SUM(platform_u) AS platform_u, SUM(fee_u) AS fee_u,
       SUM(platform_u+fee_u) AS revenue_u,
       SUM(rider_u) AS rider_u, SUM(packaging_u) AS packaging_u,
       SUM(fixed_u) AS fixed_u,
       SUM(platform_u+fee_u-rider_u-packaging_u-fixed_u) AS margin_u,
       SUM(platform_u+fee_u-rider_u-packaging_u) AS variable_margin_u
FROM s4_reporting
GROUP_CLAUSE;
