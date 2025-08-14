# Daily Vendor Invoice Validation Bot

End-to-end, code-first RPA workflow (VS Code + GitHub + Python). Ingests daily vendor invoice CSVs, validates against rules, enriches with vendor master, and outputs a curated ledger, exceptions report, and HTML summary. Includes metrics (time saved, cost savings, throughput, SLA).

## Quickstart
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # optional; fill SMTP/metrics vars
python src/main.py
```

## Repo Layout
```
rpa_invoice_bot/
├── src/
│   ├── main.py           # entry point with logging, metrics, archiving
│   ├── config.py         # loads .env
│   ├── io_utils.py       # file I/O helpers
│   ├── validation.py     # business rules
│   ├── transform.py      # curation for master
│   ├── report.py         # summary HTML (KPIs + metrics)
│   ├── emailer.py        # optional SMTP email
│   └── metrics.py        # runtime/time-saved/ROI/SLA
├── data/
│   ├── input/            # place daily CSVs here
│   └── master/vendors.csv
├── output/               # generated reports & metrics
├── logs/                 # app.log
├── tests/                # pytest
├── FLOWCHART.mmd         # paste into mermaid.live or Lucidchart
├── PDD.md                # fully written PDD (Amrutha)
├── requirements.txt
├── .env.example
├── .gitignore
└── .github/workflows/ci.yml
```

## Metrics Configuration (optional)
You can tweak metrics via environment variables in `.env`:
```
MANUAL_BASELINE_MIN=40
HOURLY_RATE_USD=40
SLA_DEADLINE=07:10
```
