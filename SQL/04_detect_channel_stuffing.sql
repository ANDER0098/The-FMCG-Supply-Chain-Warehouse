WITH dist_day AS (
    SELECT date_id,
           distributor_id,
           SUM(primary_units)   AS primary_units,
           SUM(secondary_units) AS secondary_units
    FROM fact_stock_reconciliation
    GROUP BY date_id, distributor_id
),
daily AS (
    SELECT r.distributor_id,
           r.date_id,
           r.primary_units,
           r.secondary_units,
           AVG(r.primary_units) OVER w AS trail_primary_avg,
           AVG(r.secondary_units) OVER w AS trail_secondary_avg
    FROM dist_day r
    WINDOW w AS (
        PARTITION BY r.distributor_id
        ORDER BY r.date_id
        ROWS BETWEEN 28 PRECEDING AND 1 PRECEDING
    )
)
SELECT d.distributor_id,
       dist.distributor_name,
       dd.full_date      AS spike_date,
       d.primary_units,
       ROUND(d.trail_primary_avg)                        AS trail_28d_avg,
       ROUND((d.primary_units
              / NULLIF(d.trail_primary_avg, 0))::numeric, 1) AS spike_ratio,
       d.secondary_units,
       ROUND(d.trail_secondary_avg)                      AS trail_sec_avg
FROM daily d
JOIN dim_date dd         ON dd.date_id = d.date_id
JOIN dim_distributor dist ON dist.distributor_id = d.distributor_id
WHERE dd.is_month_end
  AND d.trail_primary_avg >= 500
  AND d.primary_units >= 4 * d.trail_primary_avg
ORDER BY spike_ratio DESC;
