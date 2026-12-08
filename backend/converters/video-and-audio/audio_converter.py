from pathlib import Path

from ..base import Converter
from ..shared.media import AUDIO, AUDIO_IN, to_audio


def convert(src: Path, out_dir: Path, target: str) -> Path:
    return to_audio(src, out_dir, target, AUDIO["timeout"])


CONVERTER = Converter("audio-converter", AUDIO_IN, ("mp3", "wav", "ogg", "m4a", "flac"), "mp3", convert, **AUDIO)
