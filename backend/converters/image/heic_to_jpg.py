from pathlib import Path

from ..base import Converter, ConversionError, flatten_rgb, open_heic


def convert(src: Path, out_dir: Path, target: str) -> Path:
    img = flatten_rgb(open_heic(src))
    out = out_dir / "result.jpg"
    try:
        img.save(out, "JPEG", quality=92, optimize=True)   # metadata (mis. lokasi) tidak ikut disalin
    except Exception:
        raise ConversionError("convert_failed")
    return out


CONVERTER = Converter("heic-to-jpg", frozenset({"heic", "heif"}), ("jpg",), "jpg", convert)
