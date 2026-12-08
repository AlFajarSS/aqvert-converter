from pathlib import Path

from ..base import Converter
from ..shared.media import VIDEO, to_audio


def convert(src: Path, out_dir: Path, target: str) -> Path:
    return to_audio(src, out_dir, "mp3", VIDEO["timeout"])


CONVERTER = Converter("mp4-to-mp3", frozenset({"mp4"}), ("mp3",), "mp3", convert, **VIDEO)
