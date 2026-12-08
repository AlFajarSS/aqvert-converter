from pathlib import Path

from ..base import Converter
from ..shared.media import VIDEO, VIDEO_IN_MORE, to_audio


def convert(src: Path, out_dir: Path, target: str) -> Path:
    return to_audio(src, out_dir, "mp3", VIDEO["timeout"])


CONVERTER = Converter("video-to-mp3", VIDEO_IN_MORE, ("mp3",), "mp3", convert, **VIDEO)
