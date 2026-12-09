from pathlib import Path

from ..base import Converter
from ..shared.media import GIF, to_video


def convert(src: Path, out_dir: Path, target: str) -> Path:
    return to_video(src, out_dir, "mp4", GIF["timeout"])


CONVERTER = Converter("gif-to-mp4", frozenset({"gif"}), ("mp4",), "mp4", convert, **GIF)
