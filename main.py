import logging, shutil
from pathlib import Path
from datetime import date, datetime
import pandas as pd

from config import cfg
from io_utils import find_csvs, read_csvs, ensure_dir, write_excel
from validation import validate
from transform import curate_master
from report import build_summary_html
from emailer import send_email
from metrics import compute_metrics, write_metrics_json

def setup_logging():
    ensure_dir("logs")
    logging.basicConfig(
        filename="logs/app.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    logging.getLogger().addHandler(console)

def archive_inputs(paths, archive_root: Path):
    if not paths:
        return
    today_dir = archive_root / date.today().isoformat()
    today_dir.mkdir(parents=True, exist_ok=True)
    for p in paths:
        try:
            shutil.copy2(p, today_dir / p.name)
        except Exception:
            logging.exception("Failed to archive input %s", p)

def main():
    setup_logging()
    start_ts = datetime.now()
    logging.info("Run started")

    paths = find_csvs(cfg.IN_DIR)
    if not paths:
        logging.info("No input files found; exiting.")
        return 0

    raw = read_csvs(paths)

    vendor_master = pd.read_csv(cfg.VENDOR_MASTER)
    clean, exceptions = validate(raw, vendor_master)

    master = curate_master(clean)

    out_dir = ensure_dir(cfg.OUT_DIR)
    today = date.today().isoformat()

    master_path = Path(out_dir) / f"master_{today}.xlsx"
    ex_path = Path(out_dir) / f"exceptions_{today}.xlsx"
    html_path = Path(out_dir) / f"summary_{today}.html"
    metrics_path = Path(out_dir) / f"metrics_{today}.json"

    write_excel(master, master_path)
    write_excel(exceptions, ex_path)

    end_ts = datetime.now()
    m = compute_metrics(start_ts, end_ts, invoices=len(master), exceptions=len(exceptions))
    write_metrics_json(m, str(metrics_path))

    html = build_summary_html(master, exceptions, metrics={
        "runtime_seconds": m.runtime_seconds,
        "manual_baseline_min": m.manual_baseline_min,
        "time_saved_min": m.time_saved_min,
        "cost_savings_usd": m.cost_savings_usd,
        "sla_deadline": m.sla_deadline,
        "sla_met": m.sla_met,
    })
    html_path.write_text(html, encoding="utf-8")

    logging.info("Outputs: %s, %s, %s, %s", master_path, ex_path, html_path, metrics_path)

    subject = f"AP Daily Summary — {today} (invoices={len(master)} exceptions={len(exceptions)})"
    body = "Automated summary attached.\n\nThis email was sent by the RPA bot."
    mailed = send_email(cfg.SMTP_HOST, cfg.SMTP_PORT, cfg.SMTP_USER, cfg.SMTP_PASSWORD, cfg.SMTP_FROM, cfg.SMTP_TO, subject, body, [str(master_path), str(ex_path), str(html_path), str(metrics_path)])
    if mailed:
        logging.info("Summary email sent.")
    else:
        logging.info("Email not configured or skipped.")

    archive_inputs(paths, Path("data/processed"))
    logging.info("Archived %d input file(s).", len(paths))

    logging.info("Run finished in %.2f sec", m.runtime_seconds)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
