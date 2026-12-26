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
