from __future__ import annotations
import json, os
from dataclasses import dataclass, asdict
from datetime import datetime, date, time

@dataclass
class Metrics:
    run_date: str
    runtime_seconds: float
    manual_baseline_min: float
    time_saved_min: float
    throughput_invoices: int
    exceptions_count: int
    hourly_rate_usd: float
    cost_savings_usd: float
    sla_deadline: str
    sla_met: bool

def _parse_local_time(hhmm: str) -> time:
    hh, mm = hhmm.split(":")
    return time(int(hh), int(mm))

def compute_metrics(start_ts: datetime, end_ts: datetime, invoices: int, exceptions: int) -> Metrics:
    runtime_seconds = (end_ts - start_ts).total_seconds()
    manual_baseline_min = float(os.getenv("MANUAL_BASELINE_MIN", "40"))
    hourly_rate_usd = float(os.getenv("HOURLY_RATE_USD", "40"))
    sla_deadline_str = os.getenv("SLA_DEADLINE", "07:10")

    time_saved_min = max(0.0, manual_baseline_min - (runtime_seconds / 60.0))
    cost_savings_usd = (time_saved_min / 60.0) * hourly_rate_usd

    local_end = end_ts
    deadline_today = datetime.combine(end_ts.date(), _parse_local_time(sla_deadline_str))
    sla_met = local_end <= deadline_today

    return Metrics(
        run_date=str(date.today()),
        runtime_seconds=runtime_seconds,
        manual_baseline_min=manual_baseline_min,
        time_saved_min=time_saved_min,
        throughput_invoices=invoices,
        exceptions_count=exceptions,
        hourly_rate_usd=hourly_rate_usd,
        cost_savings_usd=cost_savings_usd,
        sla_deadline=sla_deadline_str,
        sla_met=sla_met,
    )

def write_metrics_json(metrics: Metrics, path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(asdict(metrics), f, indent=2)
