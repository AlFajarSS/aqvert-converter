from pathlib import Path

from ..base import MB, Converter
from ..shared.office import convert_document

TIMEOUT = 180   # detik


def convert(src: Path, out_dir: Path, target: str) -> Path:
    return convert_document(src, out_dir, target, TIMEOUT - 10)


# 200 MB (bukan 1 GB): LibreOffice memuat seluruh dokumen ke memori, dan DOCX/ODT adalah arsip ZIP (risiko zip bomb)
CONVERTER = Converter("document-converter", frozenset({"docx", "doc", "odt", "rtf", "txt"}),
                      ("pdf", "docx", "odt", "rtf", "txt"), "pdf", convert, max_bytes=200 * MB, timeout=TIMEOUT)
