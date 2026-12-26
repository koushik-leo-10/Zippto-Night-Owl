SELECT COUNT(*) AS total_orders,
       SUM(CASE WHEN order_period='Night' THEN 1 ELSE 0 END) AS night_orders,
       100.0 * SUM(CASE WHEN order_period='Night' THEN 1 ELSE 0 END) / COUNT(*) AS night_pct
FROM since_orders;
