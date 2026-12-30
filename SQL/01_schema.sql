DROP VIEW IF EXISTS vw_fraud_risk_score;
DROP TABLE IF EXISTS fact_stock_reconciliation;
DROP TABLE IF EXISTS fact_secondary_sales;
DROP TABLE IF EXISTS fact_primary_sales;
DROP TABLE IF EXISTS dim_promotion;
DROP TABLE IF EXISTS dim_kirana;
DROP TABLE IF EXISTS dim_distributor;
DROP TABLE IF EXISTS dim_sales_rep;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_date (
    date_id       INTEGER PRIMARY KEY,
    full_date     DATE    NOT NULL UNIQUE,
    year          SMALLINT NOT NULL,
    month         SMALLINT NOT NULL,
    day           SMALLINT NOT NULL,
    is_month_end  BOOLEAN NOT NULL
);

CREATE TABLE dim_product (
    sku_id          TEXT PRIMARY KEY,
    brand           TEXT NOT NULL,
    category        TEXT NOT NULL,
    mrp             NUMERIC(8,2) NOT NULL,
    units_per_case  INTEGER NOT NULL CHECK (units_per_case > 0)
);

CREATE TABLE dim_sales_rep (
    rep_id    TEXT PRIMARY KEY,
    rep_name  TEXT NOT NULL,
    region    TEXT NOT NULL
);

CREATE TABLE dim_distributor (
    distributor_id    TEXT PRIMARY KEY,
    distributor_name  TEXT NOT NULL,
    rep_id            TEXT NOT NULL REFERENCES dim_sales_rep(rep_id),
    region            TEXT NOT NULL
);

CREATE TABLE dim_kirana (
    kirana_id       TEXT PRIMARY KEY,
    kirana_name     TEXT NOT NULL,
    distributor_id  TEXT NOT NULL REFERENCES dim_distributor(distributor_id),
    pin_code        INTEGER NOT NULL
);

CREATE TABLE dim_promotion (
    promotion_id  TEXT PRIMARY KEY,
    promo_name    TEXT NOT NULL,
    sku_id        TEXT NOT NULL REFERENCES dim_product(sku_id),
    promo_start   DATE NOT NULL,
    promo_end     DATE NOT NULL,
    discount_pct  INTEGER NOT NULL CHECK (discount_pct BETWEEN 0 AND 100),
    CHECK (promo_end >= promo_start)
);

CREATE TABLE fact_primary_sales (
    primary_order_id  BIGINT PRIMARY KEY,
    date_id           INTEGER NOT NULL REFERENCES dim_date(date_id),
    distributor_id    TEXT    NOT NULL REFERENCES dim_distributor(distributor_id),
    sku_id            TEXT    NOT NULL REFERENCES dim_product(sku_id),
    rep_id            TEXT    NOT NULL REFERENCES dim_sales_rep(rep_id),
    qty_cases         INTEGER NOT NULL CHECK (qty_cases >= 0)
);

CREATE TABLE fact_secondary_sales (
    secondary_order_id  BIGINT PRIMARY KEY,
    date_id             INTEGER NOT NULL REFERENCES dim_date(date_id),
    kirana_id           TEXT    NOT NULL REFERENCES dim_kirana(kirana_id),
    distributor_id      TEXT    NOT NULL REFERENCES dim_distributor(distributor_id),
    sku_id              TEXT    NOT NULL REFERENCES dim_product(sku_id),
    qty_units           INTEGER NOT NULL CHECK (qty_units >= 0)
);

CREATE TABLE fact_stock_reconciliation (
    date_id         INTEGER NOT NULL REFERENCES dim_date(date_id),
    distributor_id  TEXT    NOT NULL REFERENCES dim_distributor(distributor_id),
    sku_id          TEXT    NOT NULL REFERENCES dim_product(sku_id),
    opening_units   BIGINT  NOT NULL,
    primary_units   BIGINT  NOT NULL,
    secondary_units BIGINT  NOT NULL,
    closing_units   BIGINT  NOT NULL,
    PRIMARY KEY (distributor_id, sku_id, date_id),
    CHECK (closing_units = opening_units + primary_units - secondary_units)
);
CREATE INDEX idx_primary_date     ON fact_primary_sales (date_id);
CREATE INDEX idx_primary_dist     ON fact_primary_sales (distributor_id);
CREATE INDEX idx_primary_sku      ON fact_primary_sales (sku_id);
CREATE INDEX idx_secondary_date   ON fact_secondary_sales (date_id);
CREATE INDEX idx_secondary_dist   ON fact_secondary_sales (distributor_id);
CREATE INDEX idx_secondary_kirana ON fact_secondary_sales (kirana_id);
CREATE INDEX idx_secondary_sku    ON fact_secondary_sales (sku_id);
CREATE INDEX idx_kirana_dist      ON dim_kirana (distributor_id);
CREATE INDEX idx_recon_dist_sku   ON fact_stock_reconciliation (distributor_id, sku_id);
