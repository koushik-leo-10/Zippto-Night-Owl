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
