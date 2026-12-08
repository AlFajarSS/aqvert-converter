from pathlib import Path

from ..base import Converter
from ..shared.media import VIDEO, VIDEO_IN_MORE, to_video


def convert(src: Path, out_dir: Path, target: str) -> Path:
    return to_video(src, out_dir, "mp4", VIDEO["timeout"])


# Semua video (kecuali yang sudah MP4) -> MP4
CONVERTER = Converter("mp4-converter", VIDEO_IN_MORE - {"mp4"}, ("mp4",), "mp4", convert, **VIDEO)
