from pathlib import Path

from ..base import Converter
from ..shared.media import AUDIO, AUDIO_IN, to_audio


def convert(src: Path, out_dir: Path, target: str) -> Path:
    return to_audio(src, out_dir, "mp3", AUDIO["timeout"])


# Semua audio (kecuali yang sudah MP3) -> MP3
CONVERTER = Converter("mp3-converter", AUDIO_IN - {"mp3"}, ("mp3",), "mp3", convert, **AUDIO)
