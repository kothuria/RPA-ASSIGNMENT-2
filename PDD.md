# Process Design Document (PDD) — Daily Vendor Invoice Validation Bot

**Process Owner:** Accounts Payable (AP)  
**Developer/BA:** TechAutomation Solutions — Amrutha (Student)  
**Run Frequency:** Daily at 07:00 America/Detroit  
**Version:** 1.0 (2025-08-13)

---

## 1. Background & Objective
AP receives daily invoice CSV exports from multiple vendors. Manual validation is slow and error-prone, causing delays and occasional overpayments. The objective is to automate ingestion, validation, enrichment, and reporting to reduce cycle time and defects while increasing throughput.

## 2. Current-State (Manual) Process
1. Download CSVs from shared folder or email.
2. Manually check headers, totals, dates, and vendor status.
3. Merge into a master workbook; add comments for anomalies.
4. Email a daily summary to stakeholders.
**Pain points:** time-consuming, inconsistent checks, missed duplicates, and no central log.

## 3. Target-State (Automated) Process
- Bot scans input folder for CSVs, validates and normalizes data, enriches with vendor master, generates outputs (master ledger, exceptions, summary).  
- Optional email dispatch with attachments.  
- Logging captures each run, files processed, and exception counts.

See `FLOWCHART.mmd` for the detailed flow.

## 4. Scope
**In:** CSV inputs, vendor master enrichment, deterministic business rules, HTML/Excel outputs, optional SMTP email.  
**Out:** Vendor portal scraping, ERP posting, payment creation.

## 5. Actors & Systems
- **Actors:** AP Analyst (owner), RPA Bot (Python process), AP Manager (approver).  
- **Systems:** File share, VS Code, GitHub, Python runtime, SMTP (optional).

## 6. Inputs / Outputs
**Inputs:** One or more CSV files with columns: `invoice_id, vendor_id, invoice_date, due_date, line_amount, tax_rate, line_total`.  
**Master Data:** `data/master/vendors.csv` with `vendor_id, vendor_name, status, tolerance_pct`.  
**Outputs:** `master_YYYY-MM-DD.xlsx`, `exceptions_YYYY-MM-DD.xlsx`, `summary_YYYY-MM-DD.html` and log file.

## 7. Business Rules
- R1: Required columns present; extra columns ignored but preserved.
- R2: Types — dates parseable; numeric columns are numeric.
- R3: Non-negative `line_amount`, `tax_rate` between 0 and 0.3, `line_total ≈ line_amount * (1+tax_rate)` within ± tolerance.
- R4: `invoice_date` not in future; `due_date` ≥ `invoice_date`.
- R5: `vendor_id` must exist in vendor master and `status` == "active".
- R6: No duplicate `invoice_id` within the same day’s batch or prior master (dedupe check supports historical cache).
- R7: Hard failures go to Exceptions; soft warnings appear in the summary.

## 8. Exceptions Handling
- All violations captured in `exceptions_*.xlsx` with fields: `type, invoice_id, vendor_id, message, row_index`.
- Run returns non-zero exit code if any **hard** exceptions occur (CI visibility).

## 9. SLAs & Controls
- SLA: Summary and exceptions posted by 07:10 daily.
- Controls: Git version control, code reviews, logging, .env-based secrets, CI tests on push, PII minimization.

## 10. Security & Compliance
- No credentials committed; `.env` ignored by git.
- Principle of least privilege for SMTP.
- Remove PII from logs; redact in errors.

## 11. Metrics & Data Collection
- **Time saved/run:** stopwatch current manual vs. bot runtime (captured via logs).  
- **Error reduction:** count exceptions detected (baseline from past 2 weeks).  
- **Cost savings:** time saved × $/hour + avoided penalties.  
- **Throughput:** invoices/day processed; measured from input counts.

## 12. Testing Strategy
- Unit tests for rule functions (pytest).  
- Sample CSVs with seeded defects.  
- Optional GitHub Actions to run tests on each push.

## 13. Deployment & Runbook
- Clone repo, create venv, install requirements, configure `.env`, schedule via Task Scheduler/Cron.  
- Failure triage: check `logs/app.log`, inspect `exceptions_*.xlsx`, re-run after fix.

---

**References:** Internal AP SOP (simulated), Python library docs (pandas, Jinja2, python-dotenv). APA-style references can be added in this section.
