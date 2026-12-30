from pathlib import Path
import base64

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT     = Path(__file__).resolve().parent
CSV_DIR  = ROOT / "report" / "csv"
CHART_DIR = ROOT / "report" / "charts"
OUT_FILE = ROOT / "report" / "dashboard.html"
CHART_DIR.mkdir(parents=True, exist_ok=True)

BLUE, RED, AMBER, GREEN, GREY = "#4e79a7", "#e15759", "#f28e2b", "#59a14f", "#9aa0ab"
plt.rcParams.update({
    "figure.facecolor": "#1b1e27", "axes.facecolor": "#1b1e27",
    "axes.edgecolor": "#3a3f4d", "axes.labelcolor": "#dfe3ea",
    "xtick.color": "#dfe3ea", "ytick.color": "#dfe3ea",
    "text.color": "#dfe3ea", "grid.color": "#3a3f4d",
    "font.size": 9, "axes.grid": True, "grid.alpha": 0.35,
})

TIER_COLORS = {"CRITICAL": "#c0392b", "HIGH": RED, "MEDIUM": AMBER, "CLEAN": GREEN}

risk   = pd.read_csv(CSV_DIR / "risk_list.csv")
dist005 = pd.read_csv(CSV_DIR / "dist005_daily.csv", parse_dates=["full_date"])
dist018 = pd.read_csv(CSV_DIR / "dist018_sku001_daily.csv", parse_dates=["full_date"])
drops  = pd.read_csv(CSV_DIR / "drop_size_buckets.csv")

def save(fig, name):
    path = CHART_DIR / name
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path

def img64(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()

dist005["trail"] = dist005["primary_units"].shift(1).rolling(28, min_periods=1).mean()
flagged = dist005[
    dist005["full_date"].dt.is_month_end
    & dist005["trail"].ge(500)
    & dist005["primary_units"].ge(4 * dist005["trail"])
]

fig, ax = plt.subplots(figsize=(9.6, 3.4))
ax.plot(dist005["full_date"], dist005["primary_units"], color=BLUE, lw=1.2, label="Daily purchases (units)")
ax.plot(dist005["full_date"], dist005["trail"], color=GREY, lw=1.2, ls="--", label="Trailing 28-day average")
ax.scatter(flagged["full_date"], flagged["primary_units"], color=RED, s=42, zorder=3,
           label=f"Month-end spikes (4x or more): {len(flagged)}")
ax.set_title("DIST005 - primary purchases (Jan-Jun 2023)", fontsize=10, loc="left")
ax.set_ylabel("units / day")
ax.legend(loc="upper left", fontsize=8, framealpha=0.2)
fig.autofmt_xdate()
chart1 = save(fig, "channel_stuffing.png")

fig, ax = plt.subplots(figsize=(9.6, 3.4))
ax.axvspan(pd.Timestamp("2023-04-10"), pd.Timestamp("2023-04-25"),
           color=AMBER, alpha=0.25, label="Promo window (20% off)")
ax.plot(dist018["full_date"], dist018["secondary_units"], color=BLUE, lw=1.4,
        label="Daily sales to kiranas (units)")
ax.annotate("No recorded sales\n10-25 April",
            xy=(pd.Timestamp("2023-04-17"), 0), xytext=(pd.Timestamp("2023-03-24"), 240),
            color=AMBER, fontsize=8, ha="center",
            arrowprops=dict(arrowstyle="->", color=AMBER))
ax.annotate("Sales resume\n26 April",
            xy=(pd.Timestamp("2023-04-26"), 357), xytext=(pd.Timestamp("2023-05-16"), 330),
            color=RED, fontsize=8, ha="center",
            arrowprops=dict(arrowstyle="->", color=RED))
ax.set_title("DIST018 / SKU001 - sales to kirana stores around the April promo", fontsize=10, loc="left")
ax.set_ylabel("units / day")
ax.legend(loc="upper left", fontsize=8, framealpha=0.2)
fig.autofmt_xdate()
chart2 = save(fig, "promo_leakage.png")

bucket_order = ["1-20", "21-60", "61-100", "101-150", "151-200",
                "201-250", "251-300", "300+"]
pivot = (drops.pivot(index="bucket", columns="cohort", values="drop_count")
         .reindex(bucket_order).fillna(0))
x = range(len(bucket_order))
w = 0.38
fig, ax = plt.subplots(figsize=(9.6, 3.4))
ax.bar([i - w/2 for i in x], pivot["DIST012"], width=w,
       color=RED, label="DIST012")
ax.bar([i + w/2 for i in x], pivot["All other distributors"], width=w,
       color=GREY, label="All other distributors (19)")
ax.set_yscale("log")
ax.set_xticks(list(x))
ax.set_xticklabels(bucket_order)
ax.set_xlabel("units per delivery")
ax.set_ylabel("number of drops (log scale)")
ax.set_title("Delivery sizes by distributor group", fontsize=10, loc="left")
ax.legend(fontsize=8, framealpha=0.2)
chart3 = save(fig, "drop_sizes.png")

top = risk.head(8).iloc[::-1]
fig, ax = plt.subplots(figsize=(9.6, 3.0))
colors = [TIER_COLORS.get(t, GREY) for t in top["risk_tier"]]
ax.barh(top["distributor_id"], top["risk_score"], color=colors)
for y_pos, (_, row) in enumerate(top.iterrows()):
    ax.text(row["risk_score"] + 0.6, y_pos, f"{int(row['risk_score'])}  {row['risk_tier']}",
            va="center", fontsize=8, color="#dfe3ea")
ax.set_xlim(0, 60)
ax.set_xlabel("risk score (0-100)")
ax.set_title("Distributor risk scores", fontsize=10, loc="left")
chart4 = save(fig, "risk_ranking.png")

kpis = {
    "distributors": len(risk),
    "high_risk": int((risk["risk_tier"] == "HIGH").sum()),
    "stuffing": int(risk["stuffing_flags"].sum()),
    "dumps": int(risk["route_dump_events"].sum()),
}

css = """
  body { background:#12141a; color:#dfe3ea; font-family:'Segoe UI',Arial,sans-serif;
         margin:0; padding:32px 40px; }
  h1 { font-size:22px; margin:0 0 4px 0; }
  .sub { color:#9aa0ab; font-size:12px; margin-bottom:24px; }
  .kpis { display:flex; gap:14px; margin-bottom:28px; flex-wrap:wrap; }
  .kpi { background:#1b1e27; border:1px solid #3a3f4d; border-radius:10px;
         padding:14px 22px; min-width:150px; }
  .kpi .v { font-size:26px; font-weight:600; }
  .kpi .l { font-size:11px; color:#9aa0ab; }
  .kpi.alert .v { color:#e15759; }
  table { border-collapse:collapse; width:100%; font-size:12.5px; }
  th { text-align:left; color:#9aa0ab; font-weight:600; padding:8px 10px;
       border-bottom:1px solid #3a3f4d; }
  td { padding:8px 10px; border-bottom:1px solid #232733; }
  tr:hover td { background:#1b1e27; }
  .badge { padding:2px 10px; border-radius:999px; font-size:11px; font-weight:600; }
  .b-HIGH  { background:#e15759; color:#12141a; }
  .b-MEDIUM{ background:#f28e2b; color:#12141a; }
  .b-CLEAN { background:#59a14f; color:#12141a; }
  .card { background:#171a22; border:1px solid #2c313d; border-radius:12px;
          padding:20px 22px; margin-bottom:26px; }
  .card h2 { font-size:15px; margin:0 0 6px 0; }
  .card p { color:#9aa0ab; font-size:12.5px; margin:0 0 14px 0; line-height:1.5; }
  img { width:100%; border-radius:6px; }
  footer { color:#aab4c4; font-size:11px; margin-top:20px; line-height:1.6; }
  @media print {
    @page { size:A4; margin:0; }
    body { padding:26px 32px; print-color-adjust:exact; }
    .kpi { min-width:0; flex:1; padding:10px 12px; }
    .kpis { margin-bottom:16px; gap:10px; }
    .card { padding:12px 16px; margin-bottom:14px; break-inside:avoid; }
    .card p { margin-bottom:6px; }
    .kpis + .card + .card + .card { break-before:page; padding-top:28px; }
    tr, table { break-inside:avoid; }
    td, th { padding:4px 7px; }
    .card img { display:block; max-height:225px; object-fit:contain; }
    .kpis + .card img, .kpis + .card + .card img { max-height:315px; }
    footer { margin-top:8px; }
  }
  @media screen and (max-width: 730px) {
    body { padding:16px; }
    .card { padding:14px; overflow-x:auto; }
    .kpi { min-width:100px; flex:1; }
  }
"""

rows_html = ""
for _, r in risk.head(10).iterrows():
    tier = r["risk_tier"]
    rows_html += f"""
      <tr><td>{r['distributor_id']}</td><td>{r['distributor_name']}</td>
      <td>{r['region']}</td><td>{int(r['stuffing_flags'])}</td>
      <td>{int(r['promo_leak_flags'])}</td><td>{int(r['route_dump_events'])}</td>
      <td><b>{int(r['risk_score'])}</b></td>
      <td><span class="badge b-{tier}">{tier}</span></td></tr>"""

def card(title, text, img):
    return f'<div class="card"><h2>{title}</h2><p>{text}</p><img src="{img64(img)}" alt="{title}"></div>'

html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FMCG distributor review</title><style>{css}</style></head>
<body>
<h1>FMCG distributor review</h1>
<div class="sub">Synthetic sales data &middot; Jan-Jun 2023</div>

<div class="kpis">
  <div class="kpi"><div class="v">{kpis['distributors']}</div><div class="l">distributors screened</div></div>
  <div class="kpi alert"><div class="v">{kpis['high_risk']}</div><div class="l">high priority</div></div>
  <div class="kpi"><div class="v">{kpis['stuffing']}</div><div class="l">month-end spikes</div></div>
  <div class="kpi"><div class="v">{kpis['dumps']}</div><div class="l">bulk deliveries</div></div>
</div>

{card("1. Month-end purchases | DIST005",
      "Purchases exceeded four times the previous 28-day average at five month-ends. "
      "Compare these orders with retail sales and closing stock.", chart1)}

{card("2. Promotion sales | DIST018",
      "No sales of SKU001 were recorded from 10 to 25 April. "
      "The next day, stores bought 357 units. Check the timing against the promotion terms.", chart2)}

{card("3. Delivery sizes | DIST012",
      "This distributor recorded 168 deliveries of at least 100 units. "
      "These accounted for 29.7% of its volume. Check the invoices against the delivery records.", chart3)}

{card("4. Review priorities",
      "Three distributors scored at least 25 points. A single month-end spike put DIST003 in the medium tier.", chart4)}

<div class="card"><h2>Distributors by score (top 10 of {kpis['distributors']})</h2>
<table>
<tr><th>ID</th><th>Distributor</th><th>Region</th><th>Spikes</th>
<th>Promo flags</th><th>Bulk deliveries</th><th>Score</th><th>Tier</th></tr>
{rows_html}
</table></div>

<footer>
The risk view assigns up to 40 points for purchase spikes, 30 for promotion gaps and 30 for bulk deliveries.
The scores prioritise follow-up on simulated transactions.
</footer>
</body></html>"""

OUT_FILE.write_text(html, encoding="utf-8")
print(f"Dashboard written: {OUT_FILE}")
print(f"  size: {OUT_FILE.stat().st_size / 1024:.0f} KB (charts embedded)")
print(f"  KPIs: {kpis}")
