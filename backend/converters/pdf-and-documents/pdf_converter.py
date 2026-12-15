from pathlib import Path

from ..base import MB, ConversionError, Converter, Option
from ..shared.isolated import run_worker

TIMEOUT = 300                   # detik
PAGE_PIXEL_CAP = 30_000_000     # piksel maksimal per halaman (halaman raksasa dikecilkan otomatis)
OUTPUT_CAP = 300 * MB           # ukuran hasil maksimal

# Pilihan pengguna (HARUS sama dengan options di frontend/src/features.js)
OPTIONS = (
    Option("dpi", (72, 100, 150, 200), 150),             # ketajaman gambar
    Option("pages", (1, 3, 5, 10, 25, 50), 10),          # jumlah halaman, dihitung dari halaman pertama
)


def convert(src: Path, out_dir: Path, target: str, dpi: int = 150, pages: int = 10) -> Path:
    with open(src, "rb") as f:
        if b"%PDF-" not in f.read(1024):
            raise ConversionError("invalid_file")
    run_worker("pdf_worker.py", dict(src=str(src), out_dir=str(out_dir), target=target, dpi=dpi, pages=pages,
                                     max_pixels=PAGE_PIXEL_CAP, max_out_bytes=OUTPUT_CAP), TIMEOUT - 10)
    found = list(out_dir.glob("result.*"))           # result.png / result.jpg / result.zip (banyak halaman) / result.txt
    if len(found) != 1 or found[0].stat().st_size == 0:
        raise ConversionError("convert_failed")
    return found[0]


CONVERTER = Converter("pdf-converter", frozenset({"pdf"}), ("png", "jpg", "txt"), "png", convert,
                      max_bytes=1024 * MB, timeout=TIMEOUT, options=OPTIONS)
