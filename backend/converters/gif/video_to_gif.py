from pathlib import Path

from ..base import Converter
from ..shared.media import GIF_OPTIONS, VIDEO_IN_MORE, VIDEO_TO_GIF, to_gif


def convert(src: Path, out_dir: Path, target: str, width: int = 480, fps: int = 12, duration: int = 10) -> Path:
    return to_gif(src, out_dir, VIDEO_TO_GIF["timeout"], width, fps, duration)


CONVERTER = Converter("video-to-gif", VIDEO_IN_MORE, ("gif",), "gif", convert,
                      options=GIF_OPTIONS, **VIDEO_TO_GIF)
