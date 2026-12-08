from pathlib import Path

from ..base import Converter
from ..shared.media import AUDIO, to_audio


def convert(src: Path, out_dir: Path, target: str) -> Path:
    return to_audio(src, out_dir, "ogg", AUDIO["timeout"])


CONVERTER = Converter("mp3-to-ogg", frozenset({"mp3"}), ("ogg",), "ogg", convert, **AUDIO)
