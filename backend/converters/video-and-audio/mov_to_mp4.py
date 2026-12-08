from pathlib import Path

from ..base import Converter
from ..shared.media import VIDEO, to_video


def convert(src: Path, out_dir: Path, target: str) -> Path:
    return to_video(src, out_dir, "mp4", VIDEO["timeout"])


CONVERTER = Converter("mov-to-mp4", frozenset({"mov"}), ("mp4",), "mp4", convert, **VIDEO)
