-- Run on an in-memory SQLite connection with the Stage 3 database attached as base.
-- All monetary columns ending in _u use 1/10,000 INR units.
CREATE TEMP VIEW s4_orders AS
WITH refunds AS (
  SELECT original_order_id, 100*SUM(gmv_paise) AS refund_u
  FROM base.refunds GROUP BY original_order_id
)
SELECT o.order_id, o.store_id, o.city, substr(o.created_at_ist,1,10) AS service_date,
       CAST(substr(o.created_at_ist,12,2) AS INTEGER) AS hour,
       o.order_period,
       printf('%02d-%02d', (CAST(substr(o.created_at_ist,12,2) AS INTEGER)/4)*4,
                           (CAST(substr(o.created_at_ist,12,2) AS INTEGER)/4)*4+3) AS hour_band,
       100*o.gmv_paise AS gmv_u, COALESCE(r.refund_u,0) AS refund_u, 100*o.discount_paise AS discount_u,
       100*(o.gmv_paise-o.discount_paise) AS sales_u,
       c.margin_percent*(o.gmv_paise-o.discount_paise) AS platform_u,
       100*o.delivery_fee_paise AS fee_u,
       100*h.rider_cost_paise AS rider_u, 100*c.packaging_paise AS packaging_u
FROM base.orders o
LEFT JOIN refunds r ON r.original_order_id=o.order_id
JOIN base.hourly_cost h ON h.hour=CAST(substr(o.created_at_ist,12,2) AS INTEGER)
CROSS JOIN base.cost_config c
WHERE o.is_since_launch=1;

-- The calendar starts with all enabled stores and dates, including zero-order nights.
CREATE TEMP VIEW s4_calendar AS
WITH counts AS (
  SELECT store_id, service_date, COUNT(*) AS orders
  FROM s4_orders WHERE order_period='Night' GROUP BY store_id, service_date
)
SELECT n.store_id, n.city, n.d AS service_date, COALESCE(k.orders,0) AS orders,
       100*c.night_store_paise AS fixed_u
FROM base.store_nights n
LEFT JOIN counts k ON k.store_id=n.store_id AND k.service_date=n.d
CROSS JOIN base.cost_config c;

-- Occupied store-nights spread fixed cost equally over their own night orders.
-- Zero-order nights have no order to receive a cost.
CREATE TEMP VIEW s4_allocated AS
SELECT o.*, CASE WHEN o.order_period='Night' THEN 1.0*c.fixed_u/c.orders ELSE 0 END AS fixed_u
FROM s4_orders o LEFT JOIN s4_calendar c
  ON o.order_period='Night' AND c.store_id=o.store_id AND c.service_date=o.service_date;

-- For hourly reporting only, distribute zero-order costs equally over 00,01,02,03.
-- Synthetic rows have zero orders and no revenue or variable costs.
CREATE TEMP VIEW s4_reporting AS
WITH hours(h) AS (VALUES (0),(1),(2),(3))
SELECT 1 AS order_count, city, service_date, hour, hour_band, order_period,
       gmv_u, refund_u, discount_u, sales_u, platform_u, fee_u, rider_u, packaging_u, fixed_u
FROM s4_allocated
UNION ALL
SELECT 0, c.city, c.service_date, h.h, '00-03', 'Night',
       0,0,0,0,0,0,0,0,1.0*c.fixed_u/4
FROM s4_calendar c CROSS JOIN hours h WHERE c.orders=0;
