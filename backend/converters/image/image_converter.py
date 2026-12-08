from pathlib import Path

from ..base import Converter, ConversionError, flatten_rgb, open_image

FORMATS = {"png": "PNG", "jpg": "JPEG", "webp": "WEBP", "bmp": "BMP", "gif": "GIF", "tiff": "TIFF"}
INPUTS = {"png", "jpg", "jpeg", "jfif", "webp", "bmp", "gif", "tif", "tiff"}


def convert(src: Path, out_dir: Path, target: str) -> Path:
    img = open_image(src)
    if target in ("jpg", "bmp"):
        img = flatten_rgb(img)
    elif img.mode not in ("RGB", "RGBA", "L", "LA", "P"):
        img = img.convert("RGBA")
    out = out_dir / f"result.{target}"
    try:
        img.save(out, FORMATS[target])
    except Exception:
        raise ConversionError("convert_failed")
    return out


CONVERTER = Converter("image-converter", frozenset(INPUTS), tuple(FORMATS), "png", convert)
