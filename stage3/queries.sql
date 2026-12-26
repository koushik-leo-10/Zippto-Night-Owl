-- Q01
SELECT COUNT(*) AS delivered_orders
FROM orders;

-- Q02
WITH gross AS (
  SELECT city, SUM(gmv_paise) AS gross_paise FROM since_orders GROUP BY city
), refunded AS (
  SELECT original_order_city AS city, SUM(gmv_paise) AS refund_paise
  FROM since_refunds GROUP BY original_order_city
)
SELECT g.city, g.gross_paise / 100.0 AS gross_gmv,
       -COALESCE(r.refund_paise,0) / 100.0 AS refunded_gmv,
       (g.gross_paise + COALESCE(r.refund_paise,0)) / 100.0 AS net_gmv
FROM gross g LEFT JOIN refunded r ON r.city=g.city
ORDER BY net_gmv DESC, g.city;

-- Q03
SELECT COUNT(*) AS total_orders,
       SUM(CASE WHEN order_period='Night' THEN 1 ELSE 0 END) AS night_orders,
       100.0 * SUM(CASE WHEN order_period='Night' THEN 1 ELSE 0 END) / COUNT(*) AS night_pct
FROM since_orders;

-- Q04
SELECT order_period, COUNT(*) AS orders, SUM(gmv_paise) AS gross_paise,
       SUM(gmv_paise) / (100.0 * COUNT(*)) AS aov_gmv
FROM since_orders
GROUP BY order_period
ORDER BY order_period;

-- Q05
SELECT order_period, COUNT(*) AS orders,
       SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) AS on_time,
       100.0 * SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) / COUNT(*) AS on_time_pct
FROM since_orders
GROUP BY order_period
ORDER BY order_period;

-- Q06
WITH bands AS (
  SELECT order_period, COUNT(*) AS orders,
         SUM(revenue_units) AS revenue_units, SUM(variable_cost_units) AS variable_units
  FROM order_economics GROUP BY order_period
), fixed AS (
  SELECT COUNT(*) * (SELECT night_store_paise * 100 FROM cost_config) AS fixed_units
  FROM store_nights
)
SELECT order_period, orders, revenue_units, variable_units,
       CASE WHEN order_period='Night' THEN fixed_units ELSE 0 END AS fixed_units,
       (revenue_units-variable_units-CASE WHEN order_period='Night' THEN fixed_units ELSE 0 END) AS margin_units,
       (revenue_units-variable_units-CASE WHEN order_period='Night' THEN fixed_units ELSE 0 END)
         / (10000.0 * orders) AS margin_per_order
FROM bands CROSS JOIN fixed
ORDER BY order_period;

-- Q07
WITH night AS (
  SELECT city, COUNT(*) AS orders, SUM(revenue_units-variable_cost_units) AS before_fixed_units
  FROM order_economics WHERE order_period='Night' GROUP BY city
), fixed AS (
  SELECT city, COUNT(*) AS store_nights,
         COUNT(*) * (SELECT night_store_paise * 100 FROM cost_config) AS fixed_units
  FROM store_nights GROUP BY city
)
SELECT n.city, n.orders, f.store_nights, f.fixed_units,
       n.before_fixed_units-f.fixed_units AS margin_units,
       (n.before_fixed_units-f.fixed_units) / (10000.0*n.orders) AS margin_per_night_order
FROM night n JOIN fixed f ON f.city=n.city
ORDER BY margin_per_night_order, n.city;

-- Q08
WITH per_customer AS (
  SELECT customer_id, COUNT(*) AS night_orders
  FROM since_orders WHERE order_period='Night' GROUP BY customer_id
)
SELECT COUNT(*) AS night_customers,
       SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
       100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) / COUNT(*) AS repeat_pct
FROM per_customer;

-- Q09
WITH gross AS (
  SELECT order_period, SUM(gmv_paise) AS gross_paise FROM since_orders GROUP BY order_period
), refunded AS (
  SELECT original_order_period AS order_period, -SUM(gmv_paise) AS refunded_paise
  FROM since_refunds GROUP BY original_order_period
)
SELECT g.order_period, g.gross_paise / 100.0 AS gross_gmv,
       COALESCE(r.refunded_paise,0) / 100.0 AS refunded_gmv,
       100.0 * COALESCE(r.refunded_paise,0) / g.gross_paise AS refund_pct
FROM gross g LEFT JOIN refunded r ON r.order_period=g.order_period
ORDER BY g.order_period;

-- Q10
SELECT COUNT(*) AS duplicate_rows_removed,
       SUM(CASE WHEN disposition='exact_duplicate' THEN 1 ELSE 0 END) AS exact_rows,
       SUM(CASE WHEN disposition='equivalent_order_id' THEN 1 ELSE 0 END) AS equivalent_rows
FROM dispositions
WHERE disposition IN ('exact_duplicate','equivalent_order_id');

-- Q11
SELECT COUNT(*) AS utc_raw_rows,
       SUM(CASE WHEN source_system='legacy_pos' THEN 1 ELSE 0 END) AS legacy_pos_utc_rows
FROM raw_orders
WHERE substr(created_at,-1)='Z';

-- Q12
WITH per_user AS (
  SELECT customer_id, COUNT(*) AS night_orders
  FROM since_orders WHERE order_period='Night' GROUP BY customer_id
), groups AS (
  SELECT a.experiment_group, COUNT(*) AS assigned_users,
         SUM(COALESCE(p.night_orders,0)) AS night_orders
  FROM assignments a LEFT JOIN per_user p ON p.customer_id=a.customer_id
  GROUP BY a.experiment_group
), totals AS (
  SELECT MAX(CASE WHEN experiment_group='free_delivery' THEN night_orders END) AS fn,
         MAX(CASE WHEN experiment_group='free_delivery' THEN assigned_users END) AS fu,
         MAX(CASE WHEN experiment_group='control' THEN night_orders END) AS cn,
         MAX(CASE WHEN experiment_group='control' THEN assigned_users END) AS cu
  FROM groups
)
SELECT g.experiment_group, g.assigned_users, g.night_orders,
       1.0*g.night_orders/g.assigned_users AS night_orders_per_user,
       100.0*(fn*cu-cn*fu)/(cn*fu) AS lift_pct
FROM groups g CROSS JOIN totals
ORDER BY g.experiment_group;
