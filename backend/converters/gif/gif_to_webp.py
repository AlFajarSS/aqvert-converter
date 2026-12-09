from pathlib import Path

from ..base import Converter
from ..shared.media import GIF, gif_to_webp


def convert(src: Path, out_dir: Path, target: str) -> Path:
    return gif_to_webp(src, out_dir, GIF["timeout"])


CONVERTER = Converter("gif-to-webp", frozenset({"gif"}), ("webp",), "webp", convert, **GIF)
