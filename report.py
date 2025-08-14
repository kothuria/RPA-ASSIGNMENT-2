import pandas as pd
from jinja2 import Template
from datetime import date

TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<title>Daily AP Summary - {{ run_date }}</title>
<style>
body { font-family: Arial, sans-serif; margin: 24px; }
h1, h2 { margin-bottom: 0; }
small { color: #666; }
table { border-collapse: collapse; width: 100%; margin-top: 10px; }
th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
th { background: #f2f2f2; }
.section { margin-top: 24px; }
.kpi { display: inline-block; padding: 10px 14px; border: 1px solid #ddd; border-radius: 8px; margin-right: 10px; }
.badge { display:inline-block; padding:2px 6px; border-radius:6px; border:1px solid #ddd; }
.badge.ok { background:#e6f7e6; }
.badge.fail { background:#fde8e8; }
code { background:#f4f4f4; padding:2px 4px; border-radius:4px; }
</style>
</head>
<body>
<h1>Daily AP Summary</h1>
<small>Run date: {{ run_date }}</small>

<div class="section">
  <div class="kpi"><strong>Total invoices:</strong> {{ total_invoices }}</div>
  <div class="kpi"><strong>Total amount:</strong> {{ total_amount }}</div>
  <div class="kpi"><strong>Exceptions:</strong> {{ exceptions_count }}</div>
</div>

<div class="section">
  <h2>Operational Metrics</h2>
  <table>
    <tr><th>Bot runtime (sec)</th><td>{{ runtime_seconds }}</td></tr>
    <tr><th>Manual baseline (min)</th><td>{{ manual_baseline_min }}</td></tr>
    <tr><th>Time saved (min)</th><td>{{ time_saved_min }}</td></tr>
    <tr><th>Cost savings (USD)</th><td>{{ cost_savings_usd }}</td></tr>
    <tr><th>SLA deadline</th><td>{{ sla_deadline }}</td></tr>
    <tr><th>SLA met?</th><td><span class="badge {% if sla_met %}ok{% else %}fail{% endif %}">{{ "Yes" if sla_met else "No" }}</span></td></tr>
  </table>
  <small>Formulas: time_saved = baseline − runtime_sec/60; cost_savings = (time_saved/60) × hourly_rate.</small>
</div>

<div class="section">
  <h2>Exceptions by Type</h2>
  {{ exceptions_table | safe }}
</div>

<div class="section">
  <h2>Totals by Vendor</h2>
  {{ by_vendor_table | safe }}
</div>

</body>
</html>
"""

def build_summary_html(master: pd.DataFrame, exceptions: pd.DataFrame, metrics: dict | None = None) -> str:
    total_invoices = len(master)
    total_amount = master["line_total"].fillna(0).sum() if "line_total" in master.columns else 0
    by_type = exceptions.groupby("type").size().reset_index(name="count") if exceptions is not None and not exceptions.empty else pd.DataFrame(columns=["type","count"])
    if "vendor_name" in master.columns:
        by_vendor = master.groupby(["vendor_id","vendor_name"], dropna=False)["line_total"].sum().reset_index(name="total")
    else:
        by_vendor = pd.DataFrame()

    def to_html(df: pd.DataFrame) -> str:
        if df.empty:
            return "<p>(none)</p>"
        return df.to_html(index=False)

    metrics = metrics or {}
    html = Template(TEMPLATE).render(
        run_date=str(date.today()),
        total_invoices=total_invoices,
        total_amount=f"${total_amount:,.2f}",
        exceptions_count=0 if exceptions is None or exceptions.empty else len(exceptions),
        exceptions_table=to_html(by_type),
        by_vendor_table=to_html(by_vendor),
        runtime_seconds=f"{metrics.get('runtime_seconds', 0):.2f}",
        manual_baseline_min=f"{metrics.get('manual_baseline_min', 0):.2f}",
        time_saved_min=f"{metrics.get('time_saved_min', 0):.2f}",
        cost_savings_usd=f"${metrics.get('cost_savings_usd', 0):,.2f}",
        sla_deadline=metrics.get('sla_deadline', '07:10'),
        sla_met=bool(metrics.get('sla_met', False)),
    )
    return html
