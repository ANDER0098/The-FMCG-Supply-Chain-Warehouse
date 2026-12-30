# FMCG distributor sales and stock reconciliation

A distributor can buy more stock without selling more to stores. This project compares those two flows across 20 distributors and 500 kirana stores using synthetic transactions from January to June 2023.

[Dashboard](report/dashboard.pdf) · [Distributor scores](report/csv/risk_list.csv) · [Schema](doc/star_schema.png)

## Results

| Distributor | Pattern | What to check |
|---|---|---|
| DIST005 | Five month-end purchases exceeded four times the prior 28-day average. | Compare orders with retail sales and closing stock. |
| DIST012 | 168 deliveries of at least 100 units accounted for 29.7% of volume. | Compare invoices with delivery records. |
| DIST018 | SKU001 recorded no sales during the April promotion and 357 units the next day. | Check when stores received the discount. |

DIST003 had one month-end spike. The other 16 distributors had no flags. The [risk view](SQL/07_fraud_risk_view.sql) ranks these cases for follow-up. The data simulates the three patterns, so these results cannot establish performance on real sales.

![Distributor risk scores](report/charts/risk_ranking.png)

## Rebuild the dashboard

From the repository root, run these commands with Python 3. The [saved extracts](report/csv) are enough to build the HTML report.

```sh
python -m pip install -r requirements.txt
python build_dashboard.py
```

Open `report/dashboard.html` locally. To update the PDF and the [pipeline diagram](doc/diagram.png), run `node doc/render_reports.js` with Playwright and Chromium installed.

## Rebuild the warehouse

The [generator](generate_data.py) uses seed 42. It fills in the secondary sales file and skips existing dimension and primary sales files. Run it once before loading a fresh checkout.

Use a dedicated PostgreSQL database called `fmcg`. The schema script drops and recreates the project tables and view. Run psql from the repository root so the import and export paths resolve.

```sh
python generate_data.py
psql -v ON_ERROR_STOP=1 -d fmcg -f SQL/01_schema.sql -f SQL/02_load_data.sql -f SQL/03_stock_reconciliation.sql
psql -v ON_ERROR_STOP=1 -d fmcg -f SQL/07_fraud_risk_view.sql -f SQL/08_dashboard_exports.sql
python build_dashboard.py
```

The [stock ledger](SQL/03_stock_reconciliation.sql) converts cases to units and includes days without transactions. The [purchase query](SQL/04_detect_channel_stuffing.sql) totals all five products per distributor per day before calculating the 28-day average. Separate queries cover [promotion periods](SQL/05_detect_promotion_leakage.sql) and [delivery sizes](SQL/06_detect_route_falsification.sql).
