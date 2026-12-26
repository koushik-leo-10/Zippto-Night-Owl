WITH per_customer AS (
  SELECT customer_id, COUNT(*) AS night_orders
  FROM since_orders WHERE order_period='Night' GROUP BY customer_id
)
SELECT COUNT(*) AS night_customers,
       SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
       100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) / COUNT(*) AS repeat_pct
FROM per_customer;
