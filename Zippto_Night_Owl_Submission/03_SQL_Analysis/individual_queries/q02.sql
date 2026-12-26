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
