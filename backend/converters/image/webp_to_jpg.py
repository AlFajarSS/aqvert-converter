from pathlib import Path

from ..base import Converter, ConversionError, flatten_rgb, open_image


def convert(src: Path, out_dir: Path, target: str) -> Path:
    img = flatten_rgb(open_image(src, {"WEBP"}))
    out = out_dir / "result.jpg"
    try:
        img.save(out, "JPEG", quality=92, optimize=True)
    except Exception:
        raise ConversionError("convert_failed")
    return out


CONVERTER = Converter("webp-to-jpg", frozenset({"webp"}), ("jpg",), "jpg", convert)
