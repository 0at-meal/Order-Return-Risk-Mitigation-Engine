
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS product_master;
DROP TABLE IF EXISTS pincode_master;
DROP TABLE IF EXISTS rto_reasons;
DROP TABLE IF EXISTS delivery_providers;

-- customers.csv
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    customer_uuid TEXT,
    registration_date TIMESTAMP,
    customer_segment TEXT,
    total_orders INTEGER,
    total_order_value REAL,
    last_order_date TIMESTAMP,
    is_active BOOLEAN
);

-- product_master.csv
CREATE TABLE product_master (
    product_id INTEGER PRIMARY KEY,
    product_sku TEXT,
    product_name TEXT,
    product_category TEXT,
    product_subcategory TEXT,
    avg_price REAL,
    weight_kg REAL,
    fragile_flag BOOLEAN,
    high_value_flag BOOLEAN
);

-- pincode_master.csv columns (mapped)
CREATE TABLE pincode_master (
    pincode TEXT PRIMARY KEY, -- mapped from pin_code
    city TEXT,
    district TEXT,
    state TEXT,
    tier TEXT, -- mapped from tier_classification
    is_urban BOOLEAN, -- mapped from urban_rural_flag
    lat REAL, -- mapped from latitude
    lon REAL, -- mapped from longitude
    serviceable BOOLEAN, -- mapped from is_serviceable
    region TEXT
);

-- rto_reasons.csv
CREATE TABLE rto_reasons (
    rto_reason_id INTEGER PRIMARY KEY,
    reason_category TEXT,
    reason_description TEXT,
    customer_fault BOOLEAN,
    created_at TIMESTAMP
);

-- delivery_providers.csv
CREATE TABLE delivery_providers (
    provider_id INTEGER PRIMARY KEY, -- mapped or from column
    provider_name TEXT,
    provider_code TEXT,
    base_cost REAL,
    sla_days INTEGER,
    coverage_type TEXT,
    is_active BOOLEAN
);

-- orders.csv
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    order_uuid TEXT,
    customer_id INTEGER,
    pincode TEXT, -- mapped from pin_code
    provider_id INTEGER,
    product_id INTEGER, -- simplistic, maybe separate table if N:M
    order_date TIMESTAMP,
    order_time TEXT,
    order_value REAL,
    payment_mode TEXT,
    order_status TEXT,
    product_category TEXT,
    delivery_attempts INTEGER,
    delivery_date TIMESTAMP,
    delivery_days INTEGER,
    is_rto BOOLEAN,
    rto_reason_id INTEGER,
    rto_sub_reason TEXT,
    forward_shipping_cost REAL,
    reverse_shipping_cost REAL,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY(pincode) REFERENCES pincode_master(pincode),
    FOREIGN KEY(rto_reason_id) REFERENCES rto_reasons(rto_reason_id),
    FOREIGN KEY(provider_id) REFERENCES delivery_providers(provider_id)
);

-- ─────────────────────────────────────────────────────
-- ML EXPERIMENT TRACKING
-- ─────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS model_runs (
    run_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    run_ts          TIMESTAMP NOT NULL DEFAULT (datetime('now')),
    model_version   TEXT NOT NULL,
    git_sha         TEXT,
    train_rows      INTEGER NOT NULL,
    test_rows       INTEGER NOT NULL,
    features        TEXT NOT NULL,
    precision       REAL NOT NULL,
    recall          REAL NOT NULL,
    auc             REAL NOT NULL,
    threshold       REAL NOT NULL DEFAULT 0.5,
    artifact_path   TEXT NOT NULL,
    notes           TEXT
);

-- ─────────────────────────────────────────────────────
-- PIPELINE OBSERVABILITY
-- ─────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS pipeline_runs (
    run_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    stage           TEXT NOT NULL,
    status          TEXT NOT NULL CHECK(status IN ('running', 'success', 'failed')),
    started_at      TIMESTAMP NOT NULL DEFAULT (datetime('now')),
    finished_at     TIMESTAMP,
    rows_affected   INTEGER,
    error_msg       TEXT,
    data_snapshot   TEXT
);

-- ─────────────────────────────────────────────────────
-- MISSING INDEXES (performance)
-- ─────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_orders_customer  ON orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_pincode   ON orders(pincode);
CREATE INDEX IF NOT EXISTS idx_orders_date      ON orders(order_date);
CREATE INDEX IF NOT EXISTS idx_orders_product   ON orders(product_id);
CREATE INDEX IF NOT EXISTS idx_orders_provider  ON orders(provider_id);

-- ─────────────────────────────────────────────────────
-- MISSING CONSTRAINTS (correctness)
-- ─────────────────────────────────────────────────────
CREATE UNIQUE INDEX IF NOT EXISTS uq_orders_uuid     ON orders(order_uuid);
CREATE UNIQUE INDEX IF NOT EXISTS uq_customers_uuid  ON customers(customer_uuid);
