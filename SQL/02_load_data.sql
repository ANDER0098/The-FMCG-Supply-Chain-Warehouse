\copy dim_date (full_date, date_id, year, month, day, is_month_end) FROM 'DATA/dim_date.csv' WITH (FORMAT csv, HEADER true)
\copy dim_product (sku_id, brand, category, mrp, units_per_case) FROM 'DATA/dim_product.csv' WITH (FORMAT csv, HEADER true)

INSERT INTO dim_promotion VALUES
    ('PROMO001', 'CleanMax Spring Clean Sale', 'SKU001',
     DATE '2023-04-10', DATE '2023-04-25', 20);

\copy dim_sales_rep (rep_id, rep_name, region) FROM 'DATA/dim_sales_rep.csv' WITH (FORMAT csv, HEADER true)
\copy dim_distributor (distributor_id, distributor_name, rep_id, region) FROM 'DATA/dim_distributor.csv' WITH (FORMAT csv, HEADER true)
\copy dim_kirana (kirana_id, kirana_name, distributor_id, pin_code) FROM 'DATA/dim_kirana.csv' WITH (FORMAT csv, HEADER true)
\copy fact_primary_sales (primary_order_id, date_id, distributor_id, sku_id, rep_id, qty_cases) FROM 'DATA/fact_primary_sales.csv' WITH (FORMAT csv, HEADER true)
\copy fact_secondary_sales (secondary_order_id, date_id, kirana_id, distributor_id, sku_id, qty_units) FROM 'DATA/fact_secondary_sales.csv' WITH (FORMAT csv, HEADER true)
ANALYZE;
