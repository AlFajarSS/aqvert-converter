"""SVG -> PNG/JPG/WEBP (dirender dengan CairoSVG, sisi terpanjang 2048 px).
SVG dianggap input TIDAK tepercaya: entity XML, script, dan link eksternal ditolak."""
import re
import xml.etree.ElementTree as ET
from io import BytesIO
from pathlib import Path

from PIL import Image

from core.config import MAX_PIXELS
from ..base import Converter, ConversionError, flatten_rgb

MAX_SVG_BYTES = 10 * 1024 * 1024
MAX_SIDE = 2048
FORMATS = {"png": "PNG", "jpg": "JPEG", "webp": "WEBP"}
_FORBIDDEN = re.compile(
    rb"<!ENTITY|<script|<foreignObject|(?:xlink:)?href\s*=\s*[\"'](?!#|data:image/)", re.I)


def _num(v):
    m = re.match(r"\s*([0-9]*\.?[0-9]+)\s*(?:px)?\s*$", v or "")
    return float(m.group(1)) if m else None


def validate_svg(data: bytes) -> tuple[float, float]:
    """Cek keamanan & kembalikan (lebar, tinggi) perkiraan."""
    if _FORBIDDEN.search(data):
        raise ConversionError("svg_unsafe")
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        raise ConversionError("invalid_image")
    if root.tag.split("}")[-1] != "svg":
        raise ConversionError("invalid_image")
    vb = re.split(r"[,\s]+", (root.get("viewBox") or "").strip())
    if len(vb) == 4 and all(_num(x) is not None for x in vb):
        return float(vb[2]), float(vb[3])
    return _num(root.get("width")) or 1.0, _num(root.get("height")) or 1.0


def convert(src: Path, out_dir: Path, target: str) -> Path:
    if src.stat().st_size > MAX_SVG_BYTES:
        raise ConversionError("svg_too_large")
    data = src.read_bytes()
    w, h = validate_svg(data)
    try:
        import cairosvg  # type: ignore
    except Exception:          # tidak terpasang, atau library Cairo sistem belum ada
        raise ConversionError("dependency_missing")
    size = {"output_width": MAX_SIDE} if w >= h else {"output_height": MAX_SIDE}
    try:
        png = cairosvg.svg2png(bytestring=data, unsafe=False, **size)
    except Exception:
        raise ConversionError("invalid_image")
    if int.from_bytes(png[16:20], "big") * int.from_bytes(png[20:24], "big") > MAX_PIXELS:
        raise ConversionError("too_many_pixels")
    out = out_dir / f"result.{target}"
    try:
        if target == "png":
            out.write_bytes(png)
        else:
            img = Image.open(BytesIO(png))
            img.load()
            img = flatten_rgb(img) if target == "jpg" else img
            img.save(out, FORMATS[target])
    except Exception:
        raise ConversionError("convert_failed")
    return out


CONVERTER = Converter("svg-converter", frozenset({"svg"}), tuple(FORMATS), "png", convert)
