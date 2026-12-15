"""Menjalankan program/skrip lain sebagai PROSES TERPISAH dengan batas waktu.

Kenapa terpisah? PDF atau dokumen berbahaya bisa membuat pustaka bawaan (PDFium, LibreOffice) crash atau hang.
Kalau berjalan di dalam server, server ikut mati. Dengan proses terpisah, yang mati hanya proses itu.
Saat waktu habis, SELURUH turunan proses ikut dimatikan (LibreOffice menjalankan beberapa proses).
"""
import json
import logging
import os
import re
import signal
import subprocess
import sys
from pathlib import Path

from ..base import ConversionError

log = logging.getLogger("aqvert.converters")
WORKERS_DIR = Path(__file__).resolve().parents[1] / "workers"     # backend/converters/workers
_WINDOWS = os.name == "nt"


def _kill_tree(proc: subprocess.Popen) -> None:
    try:
        if _WINDOWS:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
        else:
            os.killpg(proc.pid, signal.SIGKILL)       # proses dimulai sebagai pemimpin grup sendiri
    except OSError:
        pass
    try:
        proc.kill()
    except OSError:
        pass


def _limit_memory(pid: int, mb: int) -> None:
    """Batas memori (hanya Linux). Di Windows/Mac dilewati tanpa error."""
    try:
        import resource
        limit = mb * 1024 * 1024
        resource.prlimit(pid, resource.RLIMIT_AS, (limit, limit))
    except Exception:
        pass


def run_limited(cmd: list, timeout: float, env: dict | None = None, cwd=None, mem_limit_mb: int | None = None):
    """Jalankan perintah; kembalikan (kode_keluar, stderr). Waktu habis -> semua proses dimatikan + ConversionError('timeout')."""
    flags = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if _WINDOWS else {"start_new_session": True}
    proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            env=env, cwd=cwd, **flags)
    if mem_limit_mb:
        _limit_memory(proc.pid, mem_limit_mb)
    try:
        _, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        _kill_tree(proc)
        try:
            proc.communicate(timeout=5)
        except Exception:
            pass
        raise ConversionError("timeout")
    return proc.returncode, err


def run_worker(script: str, params: dict, timeout: float, mem_limit_mb: int = 3072) -> None:
    """Jalankan backend/converters/workers/<script> dengan parameter JSON. Kode error dari worker ('ERR:kode') diteruskan."""
    cmd = [sys.executable, str(WORKERS_DIR / script), json.dumps(params)]
    code, err = run_limited(cmd, timeout, mem_limit_mb=mem_limit_mb)
    if code == 0:
        return
    text = err.decode("utf-8", "replace")
    found = re.search(r"ERR:([a-z_]+)", text)
    if found:
        raise ConversionError(found.group(1))
    log.warning("worker %s gagal (kode %s): %s", script, code, text[-400:])
    raise ConversionError("invalid_file" if code < 0 else "convert_failed")   # kode negatif = proses mati (crash)
