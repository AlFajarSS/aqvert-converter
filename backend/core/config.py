"""Semua pengaturan AQvert ada di sini."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MAX_UPLOAD_BYTES = 200 * 1024 * 1024  # batas file: 200 MB
MAX_PIXELS = 100_000_000              # tolak gambar raksasa (decompression bomb)
FILE_TTL_SECONDS = 1800               # file dihapus otomatis setelah 30 menit (harus lebih besar dari timeout fitur)
MAX_CONCURRENT = int(os.getenv("AQVERT_MAX_CONCURRENT", "2"))
CONVERT_PER_MINUTE = 30               # rate limit per IP
REPORT_PER_HOUR = 5
WORK_DIR = Path(os.getenv("AQVERT_TMP", BASE_DIR / "tmp"))
IN_DIR, OUT_DIR = WORK_DIR / "in", WORK_DIR / "out"
DATA_DIR = BASE_DIR / "data"
FRONTEND_DIST = Path(os.getenv("AQVERT_FRONTEND_DIST", BASE_DIR.parent / "frontend" / "dist"))
REPORT_FILE = DATA_DIR / "reports.jsonl"
MAX_REPORT_FILE_BYTES = 5 * 1024 * 1024
ALLOWED_ORIGINS = [o.strip() for o in os.getenv(
    "AQVERT_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()]
