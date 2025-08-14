import pandas as pd

def curate_master(df: pd.DataFrame) -> pd.DataFrame:
    cols = [c for c in ["invoice_id","vendor_id","vendor_name","status","invoice_date","due_date","line_amount","tax_rate","line_total","__source_file"] if c in df.columns]
    master = df[cols].copy()
    return master.sort_values(["vendor_id","invoice_id"])
