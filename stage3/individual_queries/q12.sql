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
