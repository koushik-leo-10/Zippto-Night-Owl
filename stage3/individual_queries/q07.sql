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
