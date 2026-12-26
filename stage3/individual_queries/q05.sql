SELECT order_period, COUNT(*) AS orders,
       SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) AS on_time,
       100.0 * SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) / COUNT(*) AS on_time_pct
FROM since_orders
GROUP BY order_period
ORDER BY order_period;
