-- IST timestamps are serialized with their local clock and +0530 offset.
-- Extract the clock from the text. SQLite date functions may convert offsets to UTC.
CREATE VIEW since_orders AS SELECT * FROM orders WHERE is_since_launch=1;
CREATE VIEW since_refunds AS SELECT * FROM refunds WHERE original_order_since_launch=1;
-- Monetary units here are 1/10,000 INR. This keeps the 22% calculation exact.
CREATE VIEW order_economics AS
SELECT o.*,
       c.margin_percent*(o.gmv_paise-o.discount_paise)+100*o.delivery_fee_paise AS revenue_units,
       100*(h.rider_cost_paise+c.packaging_paise) AS variable_cost_units
FROM since_orders o
JOIN hourly_cost h ON h.hour=CAST(substr(o.created_at_ist,12,2) AS INTEGER)
CROSS JOIN cost_config c;
-- Every calendar date since launch through the last observed order date is a night.
CREATE VIEW service_dates AS
WITH RECURSIVE dates(d) AS (
  SELECT '2026-09-28'
  UNION ALL
  SELECT date(d,'+1 day') FROM dates
  WHERE d < (SELECT substr(MAX(created_at_ist),1,10) FROM orders)
)
SELECT d FROM dates;
CREATE VIEW store_nights AS
SELECT s.store_id, s.city, d.d
FROM stores s CROSS JOIN service_dates d WHERE s.night_enabled=1;
