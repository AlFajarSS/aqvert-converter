"""
PENDAFTARAN FITUR OTOMATIS.

Semua file .py di dalam folder kategori (image, video-and-audio, pdf-and-documents, gif, others, ...)
yang punya variabel CONVERTER langsung terdaftar. Tidak perlu mengedit file ini.
- Nama folder otomatis menjadi kategori fitur.
- Folder `shared` (dan nama berawalan _) tidak dianggap kategori.
- Jika satu file rusak, hanya fitur itu yang gagal dimuat (tercatat di log), server tetap jalan.
"""
import importlib
import logging
import pkgutil
import re
from dataclasses import replace
from pathlib import Path

from core.config import FILE_TTL_SECONDS

from .base import Converter

log = logging.getLogger("aqvert.converters")
_ROOT = Path(__file__).parent
_NOT_CATEGORY = {"shared"}


def _check(conv) -> None:
    if not isinstance(conv, Converter):
        raise TypeError("CONVERTER harus berupa Converter(...)")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", conv.id):
        raise ValueError(f"id tidak valid: {conv.id!r} (pakai huruf kecil, angka, dan tanda -)")
    if not conv.targets or conv.default_target not in conv.targets:
        raise ValueError(f"{conv.id}: default_target harus ada di dalam targets")
    if any(e != e.lower() or e.startswith(".") for e in conv.input_exts):
        raise ValueError(f"{conv.id}: input_exts harus huruf kecil tanpa titik")
    names = [o.name for o in conv.options]
    if len(names) != len(set(names)) or any(not re.fullmatch(r"[a-z]+", n) for n in names):
        raise ValueError(f"{conv.id}: nama option tidak valid / ganda")
    for o in conv.options:
        if not o.choices or o.default not in o.choices:
            raise ValueError(f"{conv.id}: option {o.name}: default harus ada di dalam choices")
    if conv.timeout + 60 > FILE_TTL_SECONDS:
        raise ValueError(f"{conv.id}: timeout terlalu besar dibanding FILE_TTL_SECONDS (core/config.py)")


def _discover():
    registry, failed = {}, {}
    for cat in sorted(p for p in _ROOT.iterdir() if p.is_dir()):
        if cat.name.startswith(("_", ".")) or cat.name in _NOT_CATEGORY:
            continue
        for mod in pkgutil.iter_modules([str(cat)]):
            if mod.name.startswith("_"):
                continue
            name = f"{__name__}.{cat.name}.{mod.name}"
            try:
                conv = getattr(importlib.import_module(name), "CONVERTER", None)
                if conv is None:
                    continue
                _check(conv)
                if conv.id in registry:
                    raise ValueError(f"id ganda: {conv.id}")
                registry[conv.id] = replace(conv, category=cat.name)
            except Exception as e:
                log.exception("Fitur gagal dimuat: %s", name)
                failed[name] = repr(e)
    return registry, failed


REGISTRY, FAILED = _discover()
