from dataclasses import dataclass
from dotenv import load_dotenv
import os

load_dotenv()

@dataclass
class Config:
    IN_DIR: str = os.getenv("IN_DIR", "data/input")
    OUT_DIR: str = os.getenv("OUT_DIR", "output")
    VENDOR_MASTER: str = os.getenv("VENDOR_MASTER", "data/master/vendors.csv")
    COMPANY_TZ: str = os.getenv("COMPANY_TZ", "America/Detroit")
    SMTP_HOST: str = os.getenv("SMTP_HOST", "")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM: str = os.getenv("SMTP_FROM", "")
    SMTP_TO: str = os.getenv("SMTP_TO", "")

cfg = Config()
