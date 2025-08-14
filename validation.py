import pandas as pd
from typing import Tuple

REQUIRED_COLS = ["invoice_id","vendor_id","invoice_date","due_date","line_amount","tax_rate","line_total"]

def _ensure_columns(df: pd.DataFrame):
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    exceptions = []
    if missing:
        for c in missing:
            exceptions.append({"type":"missing_column","invoice_id":None,"vendor_id":None,"message":f"Missing column {c}","row_index":None})
        for c in missing:
            df[c] = None
    return df, pd.DataFrame(exceptions)

def _coerce_types(df: pd.DataFrame) -> pd.DataFrame:
    for c in ["line_amount","tax_rate","line_total"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    for c in ["invoice_date","due_date"]:
        df[c] = pd.to_datetime(df[c], errors="coerce").dt.date
    return df

def validate(df: pd.DataFrame, vendor_master: pd.DataFrame, tolerance_default: float=0.02) -> Tuple[pd.DataFrame, pd.DataFrame]:
    df, ex0 = _ensure_columns(df.copy())
    df = _coerce_types(df)

    exceptions = [] if ex0.empty else ex0.to_dict("records")

    vm = vendor_master.rename(columns={"tolerance_pct":"_tolerance_pct"}).copy()
    df = df.merge(vm, on="vendor_id", how="left")

    for idx, row in df.iterrows():
        inv = row.get("invoice_id"); ven = row.get("vendor_id")
        for c in REQUIRED_COLS:
            if pd.isna(row.get(c)):
                exceptions.append({"type":"null_value","invoice_id":inv,"vendor_id":ven,"message":f"{c} is null","row_index":idx})
        if pd.notna(row.get("invoice_date")) and pd.notna(row.get("due_date")):
            if row["due_date"] < row["invoice_date"]:
                exceptions.append({"type":"date_order","invoice_id":inv,"vendor_id":ven,"message":"due_date < invoice_date","row_index":idx})
        if pd.notna(row.get("line_amount")) and row["line_amount"] < 0:
            exceptions.append({"type":"negative_amount","invoice_id":inv,"vendor_id":ven,"message":"line_amount negative","row_index":idx})
        if pd.notna(row.get("tax_rate")) and not (0 <= row["tax_rate"] <= 0.3):
            exceptions.append({"type":"tax_out_of_range","invoice_id":inv,"vendor_id":ven,"message":"tax_rate outside [0,0.3]","row_index":idx})
        tol = row.get("_tolerance_pct", tolerance_default)
        try:
            expected = float(row["line_amount"]) * (1 + float(row["tax_rate"]))
            actual = float(row["line_total"])
            if pd.notna(expected) and pd.notna(actual):
                if abs(actual - expected) > tol * max(1.0, expected):
                    exceptions.append({"type":"line_total_mismatch","invoice_id":inv,"vendor_id":ven,"message":f"line_total {actual} != expected {expected:.2f} (tol {tol})","row_index":idx})
        except Exception:
            pass
        if pd.isna(row.get("status")) or str(row.get("status")).lower() != "active":
            exceptions.append({"type":"vendor_inactive_or_unknown","invoice_id":inv,"vendor_id":ven,"message":"vendor not active or unknown","row_index":idx})
    if "invoice_id" in df.columns:
        dup_mask = df["invoice_id"].duplicated(keep=False)
        for i in df[dup_mask].index.tolist():
            exceptions.append({"type":"duplicate_invoice_id","invoice_id":df.at[i,"invoice_id"],"vendor_id":df.at[i,"vendor_id"],"message":"Duplicate invoice_id in batch","row_index":int(i)})
    return df, pd.DataFrame(exceptions)
