from pathlib import Path

from ..base import Converter, ConversionError, open_image


def convert(src: Path, out_dir: Path, target: str) -> Path:
    img = open_image(src, {"WEBP"})          # hanya frame pertama jika WEBP beranimasi
    if img.mode not in ("RGB", "RGBA", "L", "LA", "P"):
        img = img.convert("RGBA")
    out = out_dir / "result.png"
    try:
        img.save(out, "PNG", optimize=True)  # transparansi tetap dipertahankan
    except Exception:
        raise ConversionError("convert_failed")
    return out


CONVERTER = Converter("webp-to-png", frozenset({"webp"}), ("png",), "png", convert)
