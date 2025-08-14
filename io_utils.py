import logging
from pathlib import Path
from typing import List
import pandas as pd

def find_csvs(in_dir: str) -> List[Path]:
    p = Path(in_dir)
    p.mkdir(parents=True, exist_ok=True)
    return sorted(p.glob("*.csv"))

def read_csvs(paths: List[Path]) -> pd.DataFrame:
    frames = []
    for path in paths:
        try:
            df = pd.read_csv(path)
            df["__source_file"] = path.name
            frames.append(df)
        except Exception:
            logging.exception("Failed reading %s", path)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)

def ensure_dir(path: str) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p

def write_excel(df: pd.DataFrame, path: Path) -> None:
    df.to_excel(path, index=False)
