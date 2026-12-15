"""Konversi dokumen (DOCX, DOC, ODT, RTF, TXT) lewat LibreOffice, dengan pemeriksaan keamanan lebih dulu.

LibreOffice tetap memproses file dari orang tak dikenal. Pemeriksaan di sini MENGURANGI risiko (makro, tautan keluar,
zip bomb), bukan menghilangkannya. Untuk server publik, jalankan di Docker/server terisolasi.
"""
import os
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from core.config import WORK_DIR
from ..base import MB, ConversionError
from .isolated import run_limited

# target -> filter LibreOffice
FILTERS = {"pdf": "pdf:writer_pdf_Export", "docx": "docx:MS Word 2007 XML", "odt": "odt:writer8",
           "rtf": "rtf:Rich Text Format", "txt": "txt:Text (encoded):UTF8"}

MAX_UNPACKED = 500 * MB       # isi DOCX/ODT setelah dibuka (anti zip bomb)
MAX_MEMBERS = 5000
SCAN_LIMIT = 200 * MB
_OLE_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"

# relasi DOCX yang membuat LibreOffice mengambil file dari luar (gambar tertaut, template, objek, dsb.)
_FETCH_TYPES = {"image", "attachedtemplate", "oleobject", "frame", "subdocument", "afchunk", "externallink"}
_REL = re.compile(rb"<Relationship\b[^>]*>", re.I)
_DOCX_BAD = re.compile(rb"INCLUDEPICTURE|INCLUDETEXT|DDEAUTO", re.I)
_ODT_BAD = re.compile(rb"<draw:image[^>]{0,500}?xlink:href\s*=\s*[\"'](?:https?|ftp|file|smb)|dde-connection|<text:section-source[^>]{0,300}?xlink:href\s*=\s*[\"'](?:https?|ftp|file|smb)", re.I)
_RTF_BAD = (b"\\objdata", b"\\objupdate", b"includepicture", b"includetext", b"ddeauto")


def find_soffice() -> str | None:
    env = os.environ.get("AQVERT_SOFFICE")
    if env and Path(env).exists():
        return env
    found = shutil.which("soffice") or shutil.which("libreoffice")
    if found:
        return found
    for p in (r"C:\Program Files\LibreOffice\program\soffice.exe", r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
              "/Applications/LibreOffice.app/Contents/MacOS/soffice"):
        if Path(p).exists():
            return p
    return None


def _scan(fh, pattern, limit: int = SCAN_LIMIT, overlap: int = 600) -> bool:
    """Cari pola di aliran data besar tanpa memuat semuanya ke memori. True jika ditemukan."""
    seen, tail = 0, b""
    while chunk := fh.read(MB):
        seen += len(chunk)
        if seen > limit:
            raise ConversionError("unpacked_too_large")
        data = tail + chunk
        if (pattern.search(data) if hasattr(pattern, "search") else any(p in data.lower() for p in pattern)):
            return True
        tail = data[-overlap:]
    return False


def _check_zip_document(src: Path, ext: str) -> None:
    try:
        zf = zipfile.ZipFile(src)
    except (zipfile.BadZipFile, OSError):
        raise ConversionError("invalid_file")
    with zf:
        infos = zf.infolist()
        if len(infos) > MAX_MEMBERS or sum(i.file_size for i in infos) > MAX_UNPACKED:
            raise ConversionError("unpacked_too_large")
        names = {i.filename for i in infos}
        if ext == "docx":
            if "word/document.xml" not in names:
                raise ConversionError("invalid_file")
            if any(n.lower().endswith("vbaproject.bin") for n in names):
                raise ConversionError("doc_unsafe")                       # berisi makro
            for n in names:
                if n.lower().endswith(".rels"):
                    with zf.open(n) as fh:
                        data = fh.read(5 * MB + 1)
                    if len(data) > 5 * MB:
                        raise ConversionError("invalid_file")
                    for tag in _REL.findall(data):
                        kind = re.search(rb"\bType\s*=\s*[\"']([^\"']+)[\"']", tag, re.I)
                        if re.search(rb"TargetMode\s*=\s*[\"']External[\"']", tag, re.I) and kind and \
                                kind.group(1).rsplit(b"/", 1)[-1].lower().decode("ascii", "ignore") in _FETCH_TYPES:
                            raise ConversionError("doc_unsafe")           # tautan keluar yang akan diambil
            with zf.open("word/document.xml") as fh:
                if _scan(fh, _DOCX_BAD):
                    raise ConversionError("doc_unsafe")
        else:  # odt
            if "content.xml" not in names or "mimetype" not in names:
                raise ConversionError("invalid_file")
            if not zf.read("mimetype")[:100].startswith(b"application/vnd.oasis.opendocument.text"):
                raise ConversionError("invalid_file")
            if any(n.startswith(("Basic/", "Scripts/")) for n in names):
                raise ConversionError("doc_unsafe")                       # berisi makro
            with zf.open("content.xml") as fh:
                if _scan(fh, _ODT_BAD):
                    raise ConversionError("doc_unsafe")


def check_document(src: Path, ext: str) -> None:
    """Periksa ISI file (bukan hanya ekstensi) sebelum diserahkan ke LibreOffice."""
    with open(src, "rb") as f:
        head = f.read(8192)
    if ext in ("docx", "odt"):
        _check_zip_document(src, ext)
    elif ext == "doc":
        if not head.startswith(_OLE_MAGIC):
            raise ConversionError("invalid_file")
    elif ext == "rtf":
        if not head.lstrip().startswith(b"{\\rtf"):
            raise ConversionError("invalid_file")
        with open(src, "rb") as fh:
            if _scan(fh, _RTF_BAD):
                raise ConversionError("doc_unsafe")
    elif ext == "txt":
        if b"\x00" in head:
            raise ConversionError("invalid_file")
    else:
        raise ConversionError("bad_extension")


def convert_document(src: Path, out_dir: Path, target: str, timeout: float) -> Path:
    ext = src.suffix.lstrip(".").lower()
    check_document(src, ext)
    soffice = find_soffice()
    if not soffice:
        raise ConversionError("dependency_missing")
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    profile = Path(tempfile.mkdtemp(prefix="lo-", dir=WORK_DIR))      # profil terpisah per konversi (aman dijalankan paralel)
    try:
        env = {**os.environ, "HOME": str(profile), "USERPROFILE": str(profile)}
        cmd = [soffice, "--headless", "--norestore", "--nolockcheck", "--nodefault", "--nologo", "--nofirststartwizard",
               f"-env:UserInstallation={profile.as_uri()}", "--convert-to", FILTERS[target], "--outdir", str(out_dir), str(src)]
        run_limited(cmd, timeout, env=env)
        produced = out_dir / f"{src.stem}.{target}"
        if not produced.exists() or produced.stat().st_size == 0:
            raise ConversionError("invalid_file")                    # gagal dibuka (rusak / dilindungi password)
        final = out_dir / f"result.{target}"
        produced.replace(final)
        if target == "txt":                               # LibreOffice menambah BOM (karakter tak terlihat) di awal teks UTF-8
            raw = final.read_bytes()
            if raw.startswith(b"\xef\xbb\xbf"):
                final.write_bytes(raw[3:])
        return final
    finally:
        shutil.rmtree(profile, ignore_errors=True)
