"""Pekerja PDF. Dijalankan sebagai PROSES TERPISAH oleh converters/shared/isolated.py:
    python pdf_worker.py '<json>'
Kalau PDF berbahaya membuat PDFium crash, hanya proses ini yang mati, bukan server.
Kesalahan dilaporkan lewat stderr sebagai  ERR:<kode>  dan kode keluar 2.
"""
import io
import json
import math
import sys
import zipfile
from pathlib import Path


def fail(code: str):
    sys.stderr.write(f"ERR:{code}\n")
    sys.exit(2)


def render_pages(pdf, count, target, dpi, max_pixels, max_out, out_dir):
    fmt, ext, opts = ("PNG", "png", {}) if target == "png" else ("JPEG", "jpg", {"quality": 90})
    zip_path = out_dir / "result.zip"
    zf = zipfile.ZipFile(zip_path, "w", zipfile.ZIP_STORED) if count > 1 else None
    total = 0
    for i in range(count):
        page = pdf[i]
        w, h = page.get_size()                              # ukuran halaman dalam point (1/72 inci)
        if not (w > 0 and h > 0):
            fail("invalid_file")
        scale = dpi / 72
        if math.ceil(w * scale) * math.ceil(h * scale) > max_pixels:     # halaman raksasa: kecilkan otomatis, bukan gagal
            scale = math.sqrt(max_pixels / (w * h)) * 0.999               # 0,999 menutup selisih pembulatan
        img = page.render(scale=scale).to_pil()
        if target == "jpg":
            img = img.convert("RGB")
        buf = io.BytesIO()
        img.save(buf, fmt, **opts)
        data = buf.getvalue()
        total += len(data)
        if total > max_out:
            fail("output_too_large")
        if zf:
            zf.writestr(f"page-{i + 1:03d}.{ext}", data)
        else:
            (out_dir / f"result.{ext}").write_bytes(data)
    if zf:
        zf.close()


def extract_text(pdf, count, max_out, out_dir):
    parts = []
    for i in range(count):
        parts.append(pdf[i].get_textpage().get_text_range().replace("\r\n", "\n").strip())
    if not any(parts):
        fail("pdf_no_text")                                 # biasanya PDF hasil scan (isinya gambar)
    text = "\n\n".join(parts)
    if len(text.encode("utf-8")) > max_out:
        fail("output_too_large")
    (out_dir / "result.txt").write_text(text, encoding="utf-8")


def main():
    a = json.loads(sys.argv[1])
    src, out_dir, target = Path(a["src"]), Path(a["out_dir"]), a["target"]
    try:
        import pypdfium2 as pdfium
    except Exception:
        fail("dependency_missing")
    try:
        pdf = pdfium.PdfDocument(str(src))
    except Exception as e:
        fail("pdf_encrypted" if "password" in str(e).lower() else "invalid_file")
    if len(pdf) < 1:
        fail("invalid_file")
    count = min(len(pdf), int(a["pages"]))
    if target in ("png", "jpg"):
        render_pages(pdf, count, target, int(a["dpi"]), int(a["max_pixels"]), int(a["max_out_bytes"]), out_dir)
    elif target == "txt":
        extract_text(pdf, count, int(a["max_out_bytes"]), out_dir)
    else:
        fail("bad_target")


if __name__ == "__main__":
    main()
