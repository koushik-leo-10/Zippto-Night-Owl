-- Run after views.sql on the connection with Stage 3 attached as base.
WITH fixed AS (
  SELECT city, COUNT(*) AS store_nights, SUM(fixed_u) AS fixed_u
  FROM s4_calendar GROUP BY city
), night AS (
  SELECT city, COUNT(*) AS orders,
         SUM(platform_u+fee_u-rider_u-packaging_u) AS variable_u, SUM(refund_u) AS refund_u
  FROM s4_orders WHERE order_period='Night' GROUP BY city
), city AS (
  SELECT f.city, f.store_nights, f.fixed_u, COALESCE(n.orders,0) AS orders,
         COALESCE(n.variable_u,0) AS variable_u, COALESCE(n.refund_u,0) AS refund_u
  FROM fixed f LEFT JOIN night n ON n.city=f.city
), totals AS (
  SELECT * FROM city
  UNION ALL
  SELECT 'ALL', SUM(store_nights), SUM(fixed_u), SUM(orders), SUM(variable_u), SUM(refund_u) FROM city
), scenarios AS (
  SELECT city, store_nights, fixed_u, orders, variable_u, 'cost_sheet' AS scenario FROM totals
  UNION ALL
  SELECT city, store_nights, fixed_u, orders,
         variable_u + refund_u*(SELECT margin_percent FROM base.cost_config)/100, 'refund_scenario'
  FROM totals
)
SELECT city, scenario, store_nights, orders, fixed_u, variable_u,
       CASE WHEN variable_u>0 AND orders>0
         THEN (fixed_u*orders+variable_u-1)/variable_u END AS break_even_orders
FROM scenarios
ORDER BY city, scenario;
