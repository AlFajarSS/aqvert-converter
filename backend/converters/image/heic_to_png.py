from pathlib import Path

from ..base import Converter, ConversionError, open_heic


def convert(src: Path, out_dir: Path, target: str) -> Path:
    img = open_heic(src)
    if img.mode not in ("RGB", "RGBA", "L", "LA", "P"):
        img = img.convert("RGBA")
    out = out_dir / "result.png"
    try:
        img.save(out, "PNG", optimize=True)
    except Exception:
        raise ConversionError("convert_failed")
    return out


CONVERTER = Converter("heic-to-png", frozenset({"heic", "heif"}), ("png",), "png", convert)
