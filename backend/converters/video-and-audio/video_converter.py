from pathlib import Path

from ..base import Converter
from ..shared.media import VIDEO, VIDEO_IN, to_video


def convert(src: Path, out_dir: Path, target: str) -> Path:
    return to_video(src, out_dir, target, VIDEO["timeout"])


CONVERTER = Converter("video-converter", VIDEO_IN, ("mp4", "webm", "mkv", "mov"), "mp4", convert, **VIDEO)
