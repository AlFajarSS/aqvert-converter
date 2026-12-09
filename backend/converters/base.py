import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from PIL import Image, ImageOps

from core.config import MAX_PIXELS

Image.MAX_IMAGE_PIXELS = MAX_PIXELS


class ConversionError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


MB = 1024 * 1024


@dataclass(frozen=True)
class Option:
    """Pilihan yang bisa diatur pengguna (tampil sebagai dropdown). Nilai HARUS salah satu dari choices."""
    name: str
    choices: tuple
    default: object


@dataclass(frozen=True)
class Converter:
    id: str
    input_exts: frozenset
    targets: tuple
    default_target: str
    func: Callable[[Path, Path, str], Path]   # (sumber, folder_output, target) -> file hasil
    category: str = ""            # diisi OTOMATIS dari nama folder tempat file ini berada
    max_bytes: int = 200 * MB      # batas ukuran file untuk fitur ini
    timeout: int = 60              # batas waktu konversi (detik)
    options: tuple = ()            # tuple berisi Option(...); nilainya dikirim ke func sebagai keyword


def open_image(path: Path, allowed_formats: set | None = None) -> Image.Image:
    """Buka & validasi gambar dari ISI file (bukan hanya ekstensi)."""
    try:
        with Image.open(path) as im:
            fmt, (w, h) = im.format, im.size
            if w * h > MAX_PIXELS:
                raise ConversionError("too_many_pixels")
            if allowed_formats and fmt not in allowed_formats:
                raise ConversionError("wrong_format")
            im.verify()
        img = Image.open(path)
        img.load()
        return ImageOps.exif_transpose(img)
    except ConversionError:
        raise
    except Exception:
        raise ConversionError("invalid_image")


def flatten_rgb(img: Image.Image) -> Image.Image:
    """Ubah ke RGB; area transparan jadi putih (untuk JPG/BMP)."""
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        bg.paste(rgba, mask=rgba.getchannel("A"))
        return bg
    return img.convert("RGB")


def open_heic(path: Path) -> Image.Image:
    """Buka HEIC/HEIF. Butuh pustaka pillow-heif."""
    try:
        import pillow_heif  # type: ignore
        pillow_heif.register_heif_opener()
    except Exception:
        raise ConversionError("dependency_missing")
    return open_image(path, {"HEIF", "HEIC"})


def parse_options(conv: Converter, text) -> dict:
    """Baca & validasi pilihan dari tampilan (teks JSON). Nilai di luar daftar pilihan ditolak."""
    raw = {}
    if text:
        if len(text) > 1000:
            raise ConversionError("bad_option")
        try:
            raw = json.loads(text)
        except ValueError:
            raise ConversionError("bad_option")
        if not isinstance(raw, dict):
            raise ConversionError("bad_option")
    known = {o.name: o for o in conv.options}
    if set(raw) - set(known):                       # pilihan yang tidak dikenal
        raise ConversionError("bad_option")
    result = {}
    for name, opt in known.items():
        value = raw.get(name, opt.default)
        if isinstance(value, bool) or value not in opt.choices:
            raise ConversionError("bad_option")
        result[name] = opt.choices[opt.choices.index(value)]   # nilai baku dari daftar
    return result
