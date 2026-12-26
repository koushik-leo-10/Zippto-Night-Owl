PRAGMA foreign_keys = ON;
CREATE TABLE customers (
  customer_id TEXT PRIMARY KEY, city TEXT NOT NULL, signup_date TEXT NOT NULL
);
CREATE TABLE stores (
  store_id TEXT PRIMARY KEY, city TEXT NOT NULL, night_enabled INTEGER NOT NULL CHECK(night_enabled IN (0,1))
);
CREATE TABLE riders (rider_id TEXT PRIMARY KEY, city TEXT NOT NULL);
CREATE TABLE assignments (
  customer_id TEXT PRIMARY KEY REFERENCES customers(customer_id),
  experiment_group TEXT NOT NULL, assigned_at TEXT NOT NULL
);
CREATE TABLE orders (
  order_id TEXT PRIMARY KEY,
  customer_id TEXT NOT NULL REFERENCES customers(customer_id),
  store_id TEXT NOT NULL REFERENCES stores(store_id),
  rider_id TEXT NOT NULL REFERENCES riders(rider_id),
  city TEXT NOT NULL, created_at_ist TEXT NOT NULL, source_system TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status='DELIVERED'),
  gmv_paise INTEGER NOT NULL, discount_paise INTEGER NOT NULL, delivery_fee_paise INTEGER NOT NULL,
  promo_code TEXT, promised_minutes INTEGER NOT NULL, delivered_minutes INTEGER NOT NULL,
  order_period TEXT NOT NULL CHECK(order_period IN ('Night','Day')),
  is_since_launch INTEGER NOT NULL CHECK(is_since_launch IN (0,1))
);
CREATE TABLE refunds (
  order_id TEXT PRIMARY KEY, original_order_id TEXT NOT NULL REFERENCES orders(order_id),
  gmv_paise INTEGER NOT NULL, created_at_ist TEXT NOT NULL,
  original_order_created_at_ist TEXT NOT NULL, original_order_period TEXT NOT NULL,
  original_order_since_launch INTEGER NOT NULL, original_order_city TEXT NOT NULL
);
CREATE TABLE hourly_cost (hour INTEGER PRIMARY KEY, rider_cost_paise INTEGER NOT NULL);
CREATE TABLE cost_config (
  singleton INTEGER PRIMARY KEY CHECK(singleton=1), margin_percent INTEGER NOT NULL,
  packaging_paise INTEGER NOT NULL, night_store_paise INTEGER NOT NULL
);
CREATE TABLE raw_orders (
  raw_line INTEGER PRIMARY KEY, order_id TEXT, created_at TEXT, source_system TEXT
);
CREATE TABLE dispositions (raw_csv_line INTEGER PRIMARY KEY, order_id TEXT, disposition TEXT);
CREATE INDEX orders_launch_period ON orders(is_since_launch, order_period);
CREATE INDEX orders_customer ON orders(customer_id);
CREATE INDEX refunds_original ON refunds(original_order_id);
