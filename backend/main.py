"""AQvert API (FastAPI). Jalankan: uvicorn main:app --port 8000"""
import asyncio
import json
import logging
import re
import shutil
import threading
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal, Optional
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.background import BackgroundTask

from converters import REGISTRY
from converters.base import ConversionError, parse_options
from core import config as cfg
from core.storage import init_dirs, purge_expired, safe_stem

log = logging.getLogger("aqvert")
JOB_RE = re.compile(r"^[0-9a-f]{32}$")
CHUNK = 1024 * 1024
_sem = asyncio.Semaphore(cfg.MAX_CONCURRENT)
_hits: dict = defaultdict(deque)
_report_lock = threading.Lock()


def err(status: int, code: str) -> HTTPException:
    return HTTPException(status, detail={"code": code})


def rate_limit(request: Request, bucket: str, limit: int, window: int) -> None:
    key, now = (bucket, request.client.host if request.client else "?"), time.time()
    q = _hits[key]
    while q and now - q[0] > window:
        q.popleft()
    if len(q) >= limit:
        raise err(429, "rate_limited")
    q.append(now)


async def _cleanup_loop():
    while True:
        await asyncio.sleep(60)
        try:
            purge_expired()
            for k in [k for k, q in _hits.items() if not q or time.time() - q[-1] > 3600]:
                _hits.pop(k, None)
        except Exception:
            log.exception("cleanup gagal")


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_dirs()
    cfg.DATA_DIR.mkdir(exist_ok=True)
    task = asyncio.create_task(_cleanup_loop())
    yield
    task.cancel()
    shutil.rmtree(cfg.WORK_DIR, ignore_errors=True)


app = FastAPI(title="AQvert", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(CORSMiddleware, allow_origins=cfg.ALLOWED_ORIGINS,
                   allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


def _limit_for(path: str) -> int:
    """Batas ukuran request: tiap fitur punya batas sendiri."""
    if path.startswith("/api/convert/"):
        conv = REGISTRY.get(path.rsplit("/", 1)[-1])
        return conv.max_bytes if conv else cfg.MAX_UPLOAD_BYTES
    return 1024 * 1024   # endpoint lain (mis. laporan bug) kecil saja


@app.middleware("http")
async def guard(request: Request, call_next):
    if request.method == "POST":
        length = request.headers.get("content-length")
        if length is None or not length.isdigit():
            return JSONResponse({"detail": {"code": "file_too_large"}}, status_code=411)
        if int(length) > _limit_for(request.url.path) + CHUNK:
            return JSONResponse({"detail": {"code": "file_too_large"}}, status_code=413)
    resp = await call_next(request)
    api = request.url.path.startswith("/api/")
    resp.headers.update({"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY",
                         "Referrer-Policy": "no-referrer"})
    if api:
        resp.headers["Cache-Control"] = "no-store"
        resp.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    else:   # halaman web (frontend hasil build)
        resp.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
            "connect-src 'self'; frame-ancestors 'none'")
    return resp


@app.get("/api/health")
def health():
    return {"status": "ok", "features": sorted(REGISTRY)}


async def _save_upload(file: UploadFile, dest: Path, limit: int) -> None:
    total = 0
    with open(dest, "wb") as f:
        while chunk := await file.read(CHUNK):
            total += len(chunk)
            if total > limit:
                raise err(413, "file_too_large")
            f.write(chunk)
    if total == 0:
        raise err(400, "empty_file")


@app.post("/api/convert/{feature_id}")
async def convert(feature_id: str, request: Request,
                  file: UploadFile = File(...), target: Optional[str] = Form(None),
                  options: Optional[str] = Form(None)):
    rate_limit(request, "convert", cfg.CONVERT_PER_MINUTE, 60)
    conv = REGISTRY.get(feature_id)
    if conv is None:
        raise err(404, "unknown_feature")
    ext = Path(file.filename or "").suffix.lower().lstrip(".")
    if ext not in conv.input_exts:
        raise err(400, "bad_extension")
    target = (target or conv.default_target).lower()
    if target not in conv.targets:
        raise err(400, "bad_target")
    try:
        opts = parse_options(conv, options)
    except ConversionError as e:
        raise err(400, e.code)

    job = uuid4().hex
    in_dir, out_dir = cfg.IN_DIR / job, cfg.OUT_DIR / job
    ok = False
    try:
        in_dir.mkdir(parents=True)
        out_dir.mkdir(parents=True)
        src = in_dir / f"source.{ext}"
        await _save_upload(file, src, conv.max_bytes)
        try:
            await asyncio.wait_for(_sem.acquire(), timeout=30)
        except asyncio.TimeoutError:
            raise err(503, "server_busy")
        try:
            result = await asyncio.wait_for(
                run_in_threadpool(conv.func, src, out_dir, target, **opts), timeout=conv.timeout)
        finally:
            _sem.release()
        final = out_dir / f"{safe_stem(file.filename)}.{result.suffix.lstrip('.')}"
        result.rename(final)
        ok = True
        return {"download_id": job, "filename": final.name, "size": final.stat().st_size,
                "expires_in": cfg.FILE_TTL_SECONDS}
    except ConversionError as e:
        raise err(422, e.code)
    except HTTPException:
        raise
    except asyncio.TimeoutError:
        raise err(504, "timeout")
    except Exception:
        log.exception("konversi gagal")
        raise err(500, "convert_failed")
    finally:
        shutil.rmtree(in_dir, ignore_errors=True)       # file asli SELALU dihapus
        if not ok:
            shutil.rmtree(out_dir, ignore_errors=True)
        await file.close()


@app.get("/api/download/{job_id}")
def download(job_id: str):
    if not JOB_RE.match(job_id):
        raise err(404, "bad_download")
    d = cfg.OUT_DIR / job_id
    files = list(d.iterdir()) if d.is_dir() else []
    if not files:
        raise err(404, "bad_download")
    return FileResponse(files[0], filename=files[0].name, media_type="application/octet-stream",
                        background=BackgroundTask(shutil.rmtree, d, ignore_errors=True))  # hapus setelah diunduh


class BugReport(BaseModel):
    category: Literal["bug", "error", "feature", "other"] = "bug"
    title: str = Field(min_length=3, max_length=120)
    message: str = Field(min_length=10, max_length=2000)
    contact: Optional[str] = Field(default=None, max_length=200)


@app.post("/api/bug-report")
def bug_report(report: BugReport, request: Request):
    rate_limit(request, "report", cfg.REPORT_PER_HOUR, 3600)
    line = json.dumps({"time": time.strftime("%Y-%m-%d %H:%M:%S"), **report.model_dump()}, ensure_ascii=False)
    with _report_lock:
        if cfg.REPORT_FILE.exists() and cfg.REPORT_FILE.stat().st_size > cfg.MAX_REPORT_FILE_BYTES:
            raise err(503, "server_busy")
        with open(cfg.REPORT_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    return {"ok": True}


# Jika frontend sudah di-build (npm run build), backend ikut menyajikannya: satu server, satu alamat.
# HARUS paling akhir agar tidak menimpa route /api.
if cfg.FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=cfg.FRONTEND_DIST, html=True), name="web")
