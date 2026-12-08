from pathlib import Path

from ..base import Converter, ConversionError, open_image


def convert(src: Path, out_dir: Path, target: str) -> Path:
    img = open_image(src, {"JPEG"})          # JFIF adalah JPEG dengan ekstensi .jfif
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")             # mis. CMYK -> RGB
    out = out_dir / "result.png"
    try:
        img.save(out, "PNG", optimize=True)
    except Exception:
        raise ConversionError("convert_failed")
    return out


CONVERTER = Converter("jfif-to-png", frozenset({"jfif"}), ("png",), "png", convert)
