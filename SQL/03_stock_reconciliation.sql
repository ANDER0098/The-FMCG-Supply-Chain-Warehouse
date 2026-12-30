TRUNCATE fact_stock_reconciliation;
WITH
spine AS (
    SELECT d.date_id,
           dist.distributor_id,
           p.sku_id,
           p.units_per_case
    FROM dim_date d
    CROSS JOIN dim_distributor dist
    CROSS JOIN dim_product p
),
primary_daily AS (
    SELECT date_id, distributor_id, sku_id,
           SUM(qty_cases) AS qty_cases
    FROM fact_primary_sales
    GROUP BY date_id, distributor_id, sku_id
),
secondary_daily AS (
    SELECT date_id, distributor_id, sku_id,
           SUM(qty_units) AS qty_units
    FROM fact_secondary_sales
    GROUP BY date_id, distributor_id, sku_id
),
ledger AS (
    SELECT sp.date_id,
           sp.distributor_id,
           sp.sku_id,
           COALESCE(pr.qty_cases, 0) * sp.units_per_case AS primary_units,
           COALESCE(se.qty_units, 0)                    AS secondary_units
    FROM spine sp
    LEFT JOIN primary_daily pr
           ON pr.date_id        = sp.date_id
          AND pr.distributor_id = sp.distributor_id
          AND pr.sku_id         = sp.sku_id
    LEFT JOIN secondary_daily se
           ON se.date_id        = sp.date_id
          AND se.distributor_id = sp.distributor_id
          AND se.sku_id         = sp.sku_id
),
running AS (
    SELECT date_id, distributor_id, sku_id,
           primary_units, secondary_units,
           COALESCE(
               SUM(primary_units - secondary_units) OVER (
                   PARTITION BY distributor_id, sku_id
                   ORDER BY date_id
                   ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
               ), 0) AS opening_units
    FROM ledger
)
INSERT INTO fact_stock_reconciliation
    (date_id, distributor_id, sku_id,
     opening_units, primary_units, secondary_units, closing_units)
SELECT date_id, distributor_id, sku_id,
       opening_units,
       primary_units,
       secondary_units,
       opening_units + primary_units - secondary_units AS closing_units
FROM running;
SELECT COUNT(*) AS recon_rows,
       COUNT(DISTINCT distributor_id) AS distributors,
       COUNT(DISTINCT sku_id) AS skus
FROM fact_stock_reconciliation;
