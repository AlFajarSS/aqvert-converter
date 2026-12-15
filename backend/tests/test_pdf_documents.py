"""Tes fitur PDF & Dokumen. Bagian yang butuh pypdfium2 / LibreOffice dilewati otomatis jika tidak terpasang."""
import io
import os
import time
import zipfile

import pytest
from PIL import Image

import converters.shared.office as office
from converters import REGISTRY
from converters.base import ConversionError, parse_options
from converters.shared.isolated import run_limited, run_worker

try:
    import pypdfium2  # noqa: F401
    HAS_PDFIUM = True
except Exception:
    HAS_PDFIUM = False

needs_pdfium = pytest.mark.skipif(not HAS_PDFIUM, reason="pypdfium2 tidak terpasang")
needs_office = pytest.mark.skipif(office.find_soffice() is None, reason="LibreOffice tidak terpasang")


def make_pdf(pages, w=300, h=200) -> bytes:
    """PDF minimal buatan tangan (tanpa pustaka): satu teks per halaman; w/h dalam point."""
    n = len(pages)
    objs = {1: b"<< /Type /Catalog /Pages 2 0 R >>",
            2: f"<< /Type /Pages /Kids [{' '.join(f'{4 + 2 * i} 0 R' for i in range(n))}] /Count {n} >>".encode(),
            3: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"}
    for i, text in enumerate(pages):
        stream = f"BT /F1 18 Tf 20 {h // 2} Td ({text}) Tj ET".encode()
        objs[4 + 2 * i] = (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w} {h}] /Contents {5 + 2 * i} 0 R "
                           f"/Resources << /Font << /F1 3 0 R >> >> >>").encode()
        objs[5 + 2 * i] = b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream"
    out, offs = bytearray(b"%PDF-1.4\n"), {}
    for k in sorted(objs):
        offs[k] = len(out)
        out += f"{k} 0 obj\n".encode() + objs[k] + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for k in sorted(objs):
        out += f"{offs[k]:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def run(tmp_path, fid, name, target=None, opts=None):
    conv = REGISTRY[fid]
    out = tmp_path / f"out_{fid}_{name}_{target}_{len(list(tmp_path.iterdir()))}"
    out.mkdir()
    kwargs = parse_options(conv, opts)
    return conv.func(tmp_path / name, out, target or conv.default_target, **kwargs)


def rejected(tmp_path, fid, name, code, target=None):
    with pytest.raises(ConversionError) as e:
        run(tmp_path, fid, name, target)
    assert e.value.code == code


# ------------------------------------------------------------------ PDF Converter
@needs_pdfium
def test_pdf_multiple_pages_become_zip_and_single_page_becomes_image(tmp_path):
    (tmp_path / "3p.pdf").write_bytes(make_pdf(["Satu", "Dua", "Tiga"]))
    z = zipfile.ZipFile(run(tmp_path, "pdf-converter", "3p.pdf", "png"))
    assert [i.filename for i in z.infolist()] == ["page-001.png", "page-002.png", "page-003.png"]
    assert Image.open(io.BytesIO(z.read("page-001.png"))).format == "PNG"
    one = run(tmp_path, "pdf-converter", "3p.pdf", "jpg", '{"pages": 1}')
    assert one.suffix == ".jpg" and Image.open(one).format == "JPEG"


@needs_pdfium
def test_pdf_dpi_changes_image_size(tmp_path):
    (tmp_path / "a.pdf").write_bytes(make_pdf(["Halo"], 300, 200))
    assert Image.open(run(tmp_path, "pdf-converter", "a.pdf", "png", '{"dpi": 72}')).size == (300, 200)
    w200 = Image.open(run(tmp_path, "pdf-converter", "a.pdf", "png", '{"dpi": 200}')).size[0]
    assert abs(w200 - 300 * 200 / 72) <= 1                            # 300 point pada 200 dpi = sekitar 833 piksel


@needs_pdfium
def test_pdf_text_extraction(tmp_path):
    (tmp_path / "a.pdf").write_bytes(make_pdf(["Halo dunia", "Halaman dua"]))
    text = run(tmp_path, "pdf-converter", "a.pdf", "txt").read_text(encoding="utf-8")
    assert "Halo dunia" in text and "Halaman dua" in text
    only_first = run(tmp_path, "pdf-converter", "a.pdf", "txt", '{"pages": 1}').read_text(encoding="utf-8")
    assert "Halo dunia" in only_first and "Halaman dua" not in only_first


@needs_pdfium
def test_pdf_without_text_is_reported(tmp_path):
    Image.new("RGB", (200, 200), "white").save(tmp_path / "scan.pdf")      # PDF berisi gambar saja
    rejected(tmp_path, "pdf-converter", "scan.pdf", "pdf_no_text", "txt")


@needs_pdfium
def test_pdf_huge_page_is_scaled_down(tmp_path):
    (tmp_path / "huge.pdf").write_bytes(make_pdf(["x"], 14400, 14400))       # 200 inci x 200 inci
    im = Image.open(run(tmp_path, "pdf-converter", "huge.pdf", "png", '{"dpi": 200}'))
    assert im.size[0] * im.size[1] <= 30_000_000


@needs_pdfium
def test_pdf_bad_files(tmp_path):
    (tmp_path / "fake.pdf").write_bytes(b"bukan pdf")
    (tmp_path / "cut.pdf").write_bytes(make_pdf(["a"])[:100])
    (tmp_path / "zero.pdf").write_bytes(b"\x00" * 300)
    for name in ("fake.pdf", "cut.pdf", "zero.pdf"):
        rejected(tmp_path, "pdf-converter", name, "invalid_file")


@needs_pdfium
def test_pdf_with_password_is_reported(tmp_path):
    pypdf = pytest.importorskip("pypdf")
    (tmp_path / "plain.pdf").write_bytes(make_pdf(["rahasia"]))
    w = pypdf.PdfWriter()
    w.append(pypdf.PdfReader(str(tmp_path / "plain.pdf")))
    w.encrypt("kata-sandi")
    w.write(str(tmp_path / "locked.pdf"))
    rejected(tmp_path, "pdf-converter", "locked.pdf", "pdf_encrypted")


def test_pdf_options_are_validated():
    conv = REGISTRY["pdf-converter"]
    assert parse_options(conv, None) == {"dpi": 150, "pages": 10}
    for bad in ('{"dpi": 9999}', '{"pages": "10"}', '{"pages": 0}', '{"pages": true}', '{"x": 1}'):
        with pytest.raises(ConversionError) as e:
            parse_options(conv, bad)
        assert e.value.code == "bad_option"


# ------------------------------------------------------------------ proses terpisah
def test_worker_that_runs_too_long_is_stopped(tmp_path):
    t0 = time.time()
    with pytest.raises(ConversionError) as e:
        run_worker("pdf_worker.py", dict(src="x", out_dir=str(tmp_path), target="png", dpi=72, pages=1,
                                         max_pixels=1, max_out_bytes=1), 0.01)
    assert e.value.code == "timeout" and time.time() - t0 < 5


@pytest.mark.skipif(os.name == "nt", reason="uji pohon proses memakai /proc (Linux)")
def test_timeout_kills_the_whole_process_tree(tmp_path):
    pidfile = tmp_path / "child.pid"
    with pytest.raises(ConversionError):
        run_limited(["sh", "-c", f"sleep 300 & echo $! > {pidfile}; wait"], 1)
    child = int(pidfile.read_text())
    state = "S"
    for _ in range(30):                                   # tunggu sampai proses anak mati
        try:
            state = open(f"/proc/{child}/stat").read().rsplit(")", 1)[1].split()[0]
        except FileNotFoundError:
            state = None
        if state in (None, "Z"):
            break
        time.sleep(0.1)
    assert state in (None, "Z"), "proses anak masih hidup"


# ------------------------------------------------------------------ Document Converter
def _zip_with(path, files):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)


@pytest.fixture
def docs(tmp_path):
    """Menyiapkan a.txt dan good.docx / a.odt asli buatan LibreOffice."""
    (tmp_path / "a.txt").write_text("Halo dunia é ü", encoding="utf-8")
    (tmp_path / "good.docx").write_bytes(run(tmp_path, "document-converter", "a.txt", "docx").read_bytes())
    (tmp_path / "a.odt").write_bytes(run(tmp_path, "document-converter", "a.txt", "odt").read_bytes())
    return tmp_path


@needs_office
def test_document_formats(docs):
    for target in ("pdf", "docx", "odt", "rtf", "txt"):
        assert run(docs, "document-converter", "a.txt", target).stat().st_size > 0
    for fid_target in ("pdf", "txt", "odt", "rtf"):
        assert run(docs, "document-converter", "good.docx", fid_target).stat().st_size > 0
    assert run(docs, "document-converter", "a.odt", "docx").stat().st_size > 0


@needs_office
def test_document_text_survives_and_has_no_bom(docs):
    raw = run(docs, "document-converter", "good.docx", "txt").read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert "Halo dunia é ü" in raw.decode("utf-8")


@needs_office
@needs_pdfium
def test_document_to_pdf_then_pdf_to_text(docs):
    (docs / "made.pdf").write_bytes(run(docs, "document-converter", "a.txt", "pdf").read_bytes())
    assert "Halo dunia" in run(docs, "pdf-converter", "made.pdf", "txt").read_text(encoding="utf-8")


@needs_office
def test_document_unsafe_docx_is_rejected(docs):
    base = {i.filename: zipfile.ZipFile(docs / "good.docx").read(i) for i in zipfile.ZipFile(docs / "good.docx").infolist()}
    rels = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"

    _zip_with(docs / "img.docx", {**base, "word/_rels/document.xml.rels":
              f'<Relationships><Relationship Id="r1" Type="{rels}image" Target="http://evil/x.png" TargetMode="External"/></Relationships>'.encode()})
    _zip_with(docs / "tpl.docx", {**base, "word/_rels/document.xml.rels":
              f"<Relationships><Relationship Id='r1' TargetMode='External' Target='file:///etc/passwd' Type='{rels}attachedTemplate'/></Relationships>".encode()})
    _zip_with(docs / "macro.docx", {**base, "word/vbaProject.bin": b"MACRO"})
    _zip_with(docs / "field.docx", {**base, "word/document.xml": base["word/document.xml"].replace(
        b"</w:body>", b'<w:p><w:r><w:instrText> INCLUDEPICTURE "http://evil/x.png" </w:instrText></w:r></w:p></w:body>')})
    for name in ("img.docx", "tpl.docx", "macro.docx", "field.docx"):
        rejected(docs, "document-converter", name, "doc_unsafe")
    _zip_with(docs / "nodoc.docx", {k: v for k, v in base.items() if k != "word/document.xml"})
    rejected(docs, "document-converter", "nodoc.docx", "invalid_file")
    (docs / "fake.docx").write_bytes(b"ini bukan zip")
    rejected(docs, "document-converter", "fake.docx", "invalid_file")
    # tautan biasa (hyperlink) harus tetap diizinkan
    _zip_with(docs / "link.docx", {**base, "word/_rels/document.xml.rels":
              f'<Relationships><Relationship Id="r1" Type="{rels}hyperlink" Target="https://contoh.id" TargetMode="External"/></Relationships>'.encode()})
    assert run(docs, "document-converter", "link.docx", "pdf").stat().st_size > 0


@needs_office
def test_document_unsafe_odt_rtf_txt_are_rejected(docs):
    ob = {i.filename: zipfile.ZipFile(docs / "a.odt").read(i) for i in zipfile.ZipFile(docs / "a.odt").infolist()}
    _zip_with(docs / "ext.odt", {**ob, "content.xml": ob["content.xml"].replace(
        b"</office:text>", b'<text:p><draw:frame><draw:image xlink:href="http://evil/x.png"/></draw:frame></text:p></office:text>')})
    _zip_with(docs / "macro.odt", {**ob, "Basic/Standard/Module1.xml": b"<x/>"})
    (docs / "obj.rtf").write_bytes(b"{\\rtf1 hai {\\object{\\*\\objdata 0105}}}")
    for name in ("ext.odt", "macro.odt", "obj.rtf"):
        rejected(docs, "document-converter", name, "doc_unsafe")
    (docs / "fake.rtf").write_bytes(b"bukan rtf")
    (docs / "fake.doc").write_bytes(b"bukan doc")
    (docs / "bin.txt").write_bytes(b"ab\x00cd")
    for name in ("fake.rtf", "fake.doc", "bin.txt"):
        rejected(docs, "document-converter", name, "invalid_file")
    (docs / "ok.rtf").write_bytes(b"{\\rtf1\\ansi Halo dunia}")
    assert run(docs, "document-converter", "ok.rtf", "txt").read_text(encoding="utf-8").strip() == "Halo dunia"


@needs_office
def test_document_zip_bomb_is_rejected(docs, monkeypatch):
    monkeypatch.setattr(office, "MAX_UNPACKED", 1024 * 1024)                 # uji dipercepat: batas diturunkan ke 1 MB
    with zipfile.ZipFile(docs / "bomb.docx", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", b"<w:document/>")
        with z.open("padding.bin", "w") as fh:
            for _ in range(5):
                fh.write(b"\0" * (1024 * 1024))
    assert (docs / "bomb.docx").stat().st_size < 100_000
    rejected(docs, "document-converter", "bomb.docx", "unpacked_too_large")


@pytest.mark.skipif(os.name == "nt", reason="memakai skrip shell sebagai LibreOffice palsu")
def test_document_timeout_stops_the_office_process_and_cleans_up(tmp_path, monkeypatch):
    fake = tmp_path / "fake_soffice"
    fake.write_text("#!/bin/sh\nsleep 30\n")                           # LibreOffice palsu yang "macet"
    fake.chmod(0o755)
    monkeypatch.setattr(office, "find_soffice", lambda: str(fake))
    (tmp_path / "a.txt").write_text("Halo", encoding="utf-8")
    out = tmp_path / "out"
    out.mkdir()
    t0 = time.time()
    with pytest.raises(ConversionError) as e:
        office.convert_document(tmp_path / "a.txt", out, "pdf", 1)
    assert e.value.code == "timeout" and time.time() - t0 < 10
    from core.config import WORK_DIR
    assert not list(WORK_DIR.glob("lo-*")), "folder profil sementara tidak dibersihkan"
