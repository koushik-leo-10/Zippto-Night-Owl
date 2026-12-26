SELECT order_period, COUNT(*) AS orders, SUM(gmv_paise) AS gross_paise,
       SUM(gmv_paise) / (100.0 * COUNT(*)) AS aov_gmv
FROM since_orders
GROUP BY order_period
ORDER BY order_period;
