"""
DAFTAR FITUR. Untuk menambah fitur baru:
  1. buat file converters/nama_fitur.py yang punya variabel CONVERTER
  2. import dan daftarkan di bawah ini
  3. aktifkan di frontend/src/features.js (enabled: true) dan isi frontend/src/info.js
"""
from . import (heic_to_jpg, heic_to_png, image_converter, jfif_to_png, png_to_svg,
               svg_converter, webp_to_jpg, webp_to_png)

REGISTRY = {c.id: c for c in (
    image_converter.CONVERTER,
    png_to_svg.CONVERTER,
    webp_to_jpg.CONVERTER,
    webp_to_png.CONVERTER,
    jfif_to_png.CONVERTER,
    heic_to_jpg.CONVERTER,
    heic_to_png.CONVERTER,
    svg_converter.CONVERTER,
)}
