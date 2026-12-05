"""Pengelolaan file sementara: semua file dihapus setelah selesai/kedaluwarsa."""
import re
import shutil
import time
from pathlib import Path

from .config import FILE_TTL_SECONDS, IN_DIR, OUT_DIR, WORK_DIR


def init_dirs() -> None:
    shutil.rmtree(WORK_DIR, ignore_errors=True)   # sisa file dari sesi lama dibuang
    IN_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)


def safe_stem(filename: str | None) -> str:
    stem = Path(filename or "file").stem
    stem = re.sub(r"[^A-Za-z0-9._-]+", "_", stem).strip("._-")
    return (stem or "file")[:80]


def purge_expired() -> None:
    now = time.time()
    for root in (IN_DIR, OUT_DIR):
        for d in root.iterdir():
            try:
                if now - d.stat().st_mtime > FILE_TTL_SECONDS:
                    shutil.rmtree(d, ignore_errors=True)
            except OSError:
                pass
