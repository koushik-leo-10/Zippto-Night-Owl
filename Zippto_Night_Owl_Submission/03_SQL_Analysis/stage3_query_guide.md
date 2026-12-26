# SQL query guide

Queries use the SQLite views defined in views.sql. All lines below correspond to queries.sql.

## Q01 — How many delivered orders across all 16 weeks?

Count completed purchases over the entire dataset.

Tables and views used — orders.

Joins — No join. Each cleaned row is one delivered order.

~~~sql
SELECT COUNT(*) AS delivered_orders
FROM orders;
~~~

Line-by-line explanation

1. `SELECT COUNT(*) AS delivered_orders` — Count rows as delivered orders.

2. `FROM orders;` — Read the cleaned full-period order table.

## Q02 — What is net GMV by city since launch?

Rank merchandise value after refunds, excluding discounts and fees.

Tables and views used — since_orders, since_refunds.

Joins — Join city aggregates. Refund city and launch status come from the original order.

~~~sql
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
~~~

Line-by-line explanation

1. `WITH gross AS (` — Start a gross-value common table expression.

2. `SELECT city, SUM(gmv_paise) AS gross_paise FROM since_orders GROUP BY city` — Sum gross paise by city for the launch cohort.

3. `), refunded AS (` — Start the refund aggregate.

4. `SELECT original_order_city AS city, SUM(gmv_paise) AS refund_paise` — Use original city and sum signed refund paise.

5. `FROM since_refunds GROUP BY original_order_city` — Group refunds for the same original-order cohort.

6. `)` — Finish the aggregates.

7. `SELECT g.city, g.gross_paise / 100.0 AS gross_gmv,` — Select the city and convert gross paise to rupees.

8. `-COALESCE(r.refund_paise,0) / 100.0 AS refunded_gmv,` — Negate signed refunds and replace missing refunds with zero.

9. `(g.gross_paise + COALESCE(r.refund_paise,0)) / 100.0 AS net_gmv` — Add signed refunds to gross value.

10. `FROM gross g LEFT JOIN refunded r ON r.city=g.city` — Keep every gross city when matching refund totals.

11. `ORDER BY net_gmv DESC, g.city;` — Rank by net GMV descending, then city for ties.

## Q03 — What percentage of orders are night orders?

Measure night share among delivered orders since launch.

Tables and views used — since_orders.

Joins — No join.

~~~sql
SELECT COUNT(*) AS total_orders,
       SUM(CASE WHEN order_period='Night' THEN 1 ELSE 0 END) AS night_orders,
       100.0 * SUM(CASE WHEN order_period='Night' THEN 1 ELSE 0 END) / COUNT(*) AS night_pct
FROM since_orders;
~~~

Line-by-line explanation

1. `SELECT COUNT(*) AS total_orders,` — Count all eligible orders.

2. `SUM(CASE WHEN order_period='Night' THEN 1 ELSE 0 END) AS night_orders,` — Count Night rows using a conditional sum.

3. `100.0 * SUM(CASE WHEN order_period='Night' THEN 1 ELSE 0 END) / COUNT(*) AS night_pct` — Divide night count by total and multiply by 100.

4. `FROM since_orders;` — Read delivered orders since launch.

## Q04 — What is night and day AOV?

Measure gross merchandise value per delivered order.

Tables and views used — since_orders.

Joins — No join.

~~~sql
SELECT order_period, COUNT(*) AS orders, SUM(gmv_paise) AS gross_paise,
       SUM(gmv_paise) / (100.0 * COUNT(*)) AS aov_gmv
FROM since_orders
GROUP BY order_period
ORDER BY order_period;
~~~

Line-by-line explanation

1. `SELECT order_period, COUNT(*) AS orders, SUM(gmv_paise) AS gross_paise,` — Select period, count and gross paise.

2. `SUM(gmv_paise) / (100.0 * COUNT(*)) AS aov_gmv` — Divide gross value by count and convert paise to rupees.

3. `FROM since_orders` — Read launch-cohort orders.

4. `GROUP BY order_period` — Aggregate separately for Day and Night.

5. `ORDER BY order_period;` — Sort the period labels.

## Q05 — What is night and day on-time delivery percentage?

Measure the fraction delivered within the promise.

Tables and views used — since_orders.

Joins — No join.

~~~sql
SELECT order_period, COUNT(*) AS orders,
       SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) AS on_time,
       100.0 * SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) / COUNT(*) AS on_time_pct
FROM since_orders
GROUP BY order_period
ORDER BY order_period;
~~~

Line-by-line explanation

1. `SELECT order_period, COUNT(*) AS orders,` — Select period and order count.

2. `SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) AS on_time,` — Count rows meeting the promise, including equality.

3. `100.0 * SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) / COUNT(*) AS on_time_pct` — Divide on-time count by all orders in the period.

4. `FROM since_orders` — Read launch-cohort orders.

5. `GROUP BY order_period` — Group by period.

6. `ORDER BY order_period;` — Sort the period labels.

## Q06 — What is contribution margin per night and day order?

Measure revenue less rider, packaging and fixed night-store costs per order.

Tables and views used — order_economics, store_nights, cost_config.

Joins — The economics view joins hourly costs and constants. Cross join the one-row fixed-cost total.

~~~sql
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
~~~

Line-by-line explanation

1. `WITH bands AS (` — Start the period-level aggregate.

2. `SELECT order_period, COUNT(*) AS orders,` — Count orders per period.

3. `SUM(revenue_units) AS revenue_units, SUM(variable_cost_units) AS variable_units` — Sum revenue and variable costs in 1/10,000 INR units.

4. `FROM order_economics GROUP BY order_period` — Read economics and group by period.

5. `), fixed AS (` — Start the fixed-cost aggregate.

6. `SELECT COUNT(*) * (SELECT night_store_paise * 100 FROM cost_config) AS fixed_units` — Multiply store-night count by cost in the same units.

7. `FROM store_nights` — Read all enabled store-nights, including zero-order nights.

8. `)` — Finish the aggregates.

9. `SELECT order_period, orders, revenue_units, variable_units,` — Select period totals.

10. `CASE WHEN order_period='Night' THEN fixed_units ELSE 0 END AS fixed_units,` — Apply fixed cost only to Night.

11. `(revenue_units-variable_units-CASE WHEN order_period='Night' THEN fixed_units ELSE 0 END) AS margin_units,` — Calculate total contribution in integer units.

12. `(revenue_units-variable_units-CASE WHEN order_period='Night' THEN fixed_units ELSE 0 END)` — Repeat the contribution numerator for the per-order calculation.

13. `/ (10000.0 * orders) AS margin_per_order` — Convert units to rupees and divide by orders.

14. `FROM bands CROSS JOIN fixed` — Attach the single fixed-cost total to each period.

15. `ORDER BY order_period;` — Sort periods.

## Q07 — Which city has the lowest margin per night order?

Compare city-level night margin per order.

Tables and views used — order_economics, store_nights, cost_config.

Joins — Join city-level night aggregates to city-level fixed costs.

~~~sql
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
~~~

Line-by-line explanation

1. `WITH night AS (` — Start the city night-order aggregate.

2. `SELECT city, COUNT(*) AS orders, SUM(revenue_units-variable_cost_units) AS before_fixed_units` — Count orders and sum contribution before fixed cost.

3. `FROM order_economics WHERE order_period='Night' GROUP BY city` — Filter to Night and group by city.

4. `), fixed AS (` — Start the city fixed-cost aggregate.

5. `SELECT city, COUNT(*) AS store_nights,` — Count enabled store-nights in each city.

6. `COUNT(*) * (SELECT night_store_paise * 100 FROM cost_config) AS fixed_units` — Multiply by the fixed cost per store-night.

7. `FROM store_nights GROUP BY city` — Group the store-nights by city.

8. `)` — Finish the aggregates.

9. `SELECT n.city, n.orders, f.store_nights, f.fixed_units,` — Select city, order count and fixed-cost inputs.

10. `n.before_fixed_units-f.fixed_units AS margin_units,` — Subtract fixed costs from pre-fixed contribution.

11. `(n.before_fixed_units-f.fixed_units) / (10000.0*n.orders) AS margin_per_night_order` — Divide the rupee contribution by night orders.

12. `FROM night n JOIN fixed f ON f.city=n.city` — Join matching cities.

13. `ORDER BY margin_per_night_order, n.city;` — Sort lowest margin first.

## Q08 — What is the night repeat rate?

Measure repeat night purchasing among night customers.

Tables and views used — since_orders.

Joins — Group by customer before counting. No join.

~~~sql
WITH per_customer AS (
  SELECT customer_id, COUNT(*) AS night_orders
  FROM since_orders WHERE order_period='Night' GROUP BY customer_id
)
SELECT COUNT(*) AS night_customers,
       SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
       100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) / COUNT(*) AS repeat_pct
FROM per_customer;
~~~

Line-by-line explanation

1. `WITH per_customer AS (` — Start the customer aggregate.

2. `SELECT customer_id, COUNT(*) AS night_orders` — Count night orders per customer.

3. `FROM since_orders WHERE order_period='Night' GROUP BY customer_id` — Filter to since-launch Night orders and group.

4. `)` — Finish the customer aggregate.

5. `SELECT COUNT(*) AS night_customers,` — Count customers with at least one night order.

6. `SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_customers,` — Count customers with at least two.

7. `100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) / COUNT(*) AS repeat_pct` — Divide repeat customers by night customers and multiply by 100.

8. `FROM per_customer;` — Read the one-row-per-customer aggregate.

## Q09 — What is the night and day refund rate?

Measure refunded GMV as a share of gross GMV.

Tables and views used — since_orders, since_refunds.

Joins — Join period aggregates. Refund period is the original order period.

~~~sql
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
~~~

Line-by-line explanation

1. `WITH gross AS (` — Start the gross aggregate.

2. `SELECT order_period, SUM(gmv_paise) AS gross_paise FROM since_orders GROUP BY order_period` — Sum gross paise by original order period.

3. `), refunded AS (` — Start the refund aggregate.

4. `SELECT original_order_period AS order_period, -SUM(gmv_paise) AS refunded_paise` — Use original period and turn negative refunds into positive amounts.

5. `FROM since_refunds GROUP BY original_order_period` — Group refunds by original period.

6. `)` — Finish the aggregates.

7. `SELECT g.order_period, g.gross_paise / 100.0 AS gross_gmv,` — Select period and gross rupees.

8. `COALESCE(r.refunded_paise,0) / 100.0 AS refunded_gmv,` — Convert refunded paise to rupees, using zero if absent.

9. `100.0 * COALESCE(r.refunded_paise,0) / g.gross_paise AS refund_pct` — Divide refund value by gross value and multiply by 100.

10. `FROM gross g LEFT JOIN refunded r ON r.order_period=g.order_period` — Keep periods without refunds too.

11. `ORDER BY g.order_period;` — Sort periods.

## Q10 — How many duplicate rows were removed?

Count rows removed as duplicates by the cleaning pipeline.

Tables and views used — dispositions.

Joins — No join. This audit includes all raw statuses before test exclusions.

~~~sql
SELECT COUNT(*) AS duplicate_rows_removed,
       SUM(CASE WHEN disposition='exact_duplicate' THEN 1 ELSE 0 END) AS exact_rows,
       SUM(CASE WHEN disposition='equivalent_order_id' THEN 1 ELSE 0 END) AS equivalent_rows
FROM dispositions
WHERE disposition IN ('exact_duplicate','equivalent_order_id');
~~~

Line-by-line explanation

1. `SELECT COUNT(*) AS duplicate_rows_removed,` — Count removed duplicate rows.

2. `SUM(CASE WHEN disposition='exact_duplicate' THEN 1 ELSE 0 END) AS exact_rows,` — Count exact copies.

3. `SUM(CASE WHEN disposition='equivalent_order_id' THEN 1 ELSE 0 END) AS equivalent_rows` — Count equivalent-ID rows.

4. `FROM dispositions` — Read the cleaning disposition ledger.

5. `WHERE disposition IN ('exact_duplicate','equivalent_order_id');` — Restrict to the two duplicate removal reasons.

## Q11 — How many raw rows have UTC timestamps?

Count raw UTC timestamp rows.

Tables and views used — raw_orders.

Joins — No join. The Z suffix identifies UTC in this file.

~~~sql
SELECT COUNT(*) AS utc_raw_rows,
       SUM(CASE WHEN source_system='legacy_pos' THEN 1 ELSE 0 END) AS legacy_pos_utc_rows
FROM raw_orders
WHERE substr(created_at,-1)='Z';
~~~

Line-by-line explanation

1. `SELECT COUNT(*) AS utc_raw_rows,` — Count raw UTC rows.

2. `SUM(CASE WHEN source_system='legacy_pos' THEN 1 ELSE 0 END) AS legacy_pos_utc_rows` — Count how many came from legacy_pos.

3. `FROM raw_orders` — Read raw timestamp records.

4. `WHERE substr(created_at,-1)='Z';` — Select timestamps ending in Z.

## Q12 — What are night orders per assigned user and lift?

Measure orders per assigned user and relative lift.

Tables and views used — since_orders, assignments.

Joins — Left join per-user night counts to every assignment, including zero-order users.

~~~sql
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
~~~

Line-by-line explanation

1. `WITH per_user AS (` — Start the per-user aggregate.

2. `SELECT customer_id, COUNT(*) AS night_orders` — Count night orders for each customer.

3. `FROM since_orders WHERE order_period='Night' GROUP BY customer_id` — Filter to Night since launch and group by customer.

4. `), groups AS (` — Start group totals.

5. `SELECT a.experiment_group, COUNT(*) AS assigned_users,` — Count assigned users in each group.

6. `SUM(COALESCE(p.night_orders,0)) AS night_orders` — Sum night orders, using zero for unmatched users.

7. `FROM assignments a LEFT JOIN per_user p ON p.customer_id=a.customer_id` — Left join counts to assignments.

8. `GROUP BY a.experiment_group` — Group by experiment arm.

9. `), totals AS (` — Start the lift inputs.

10. `SELECT MAX(CASE WHEN experiment_group='free_delivery' THEN night_orders END) AS fn,` — Extract free-delivery night orders.

11. `MAX(CASE WHEN experiment_group='free_delivery' THEN assigned_users END) AS fu,` — Extract free-delivery assigned users.

12. `MAX(CASE WHEN experiment_group='control' THEN night_orders END) AS cn,` — Extract control night orders.

13. `MAX(CASE WHEN experiment_group='control' THEN assigned_users END) AS cu` — Extract control assigned users.

14. `FROM groups` — Read group totals.

15. `)` — Finish the lift inputs.

16. `SELECT g.experiment_group, g.assigned_users, g.night_orders,` — Select each group's counts.

17. `1.0*g.night_orders/g.assigned_users AS night_orders_per_user,` — Calculate orders per assigned user.

18. `100.0*(fn*cu-cn*fu)/(cn*fu) AS lift_pct` — Calculate relative lift from the two rates using integer counts.

19. `FROM groups g CROSS JOIN totals` — Attach the lift inputs to both groups.

20. `ORDER BY g.experiment_group;` — Sort group labels.