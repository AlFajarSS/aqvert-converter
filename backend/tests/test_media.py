"""Tes fitur video & audio. Dilewati otomatis jika FFmpeg tidak terpasang."""
import shutil
import subprocess

import pytest

from converters import REGISTRY
from converters.base import ConversionError

pytestmark = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="FFmpeg tidak terpasang")


def _ff(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def _run(tmp_path, fid, name, target=None):
    conv = REGISTRY[fid]
    out = tmp_path / f"out_{fid}_{name}_{target}"
    out.mkdir()
    return conv.func(tmp_path / name, out, target or conv.default_target)


@pytest.fixture
def media(tmp_path):
    _ff("-f", "lavfi", "-i", "testsrc=duration=1:size=160x120:rate=10", "-f", "lavfi", "-i", "sine=duration=1",
        "-shortest", "-pix_fmt", "yuv420p", str(tmp_path / "v.mp4"))
    _ff("-i", str(tmp_path / "v.mp4"), str(tmp_path / "v.mov"))
    _ff("-i", str(tmp_path / "v.mp4"), str(tmp_path / "v.mkv"))
    _ff("-f", "lavfi", "-i", "sine=duration=1", str(tmp_path / "a.wav"))
    _ff("-i", str(tmp_path / "a.wav"), str(tmp_path / "a.mp3"))
    _ff("-i", str(tmp_path / "a.wav"), str(tmp_path / "a.flac"))
    return tmp_path


def test_video_features(media):
    for target in ("mp4", "webm", "mkv", "mov"):
        assert _run(media, "video-converter", "v.mp4", target).stat().st_size > 0
    for fid, name in (("mp4-converter", "v.mov"), ("mp4-converter", "v.mkv"), ("mov-to-mp4", "v.mov"),
                      ("video-to-mp3", "v.mkv"), ("mp4-to-mp3", "v.mp4")):
        assert _run(media, fid, name).stat().st_size > 0


def test_audio_features(media):
    for target in ("mp3", "wav", "ogg", "m4a", "flac"):
        assert _run(media, "audio-converter", "a.wav", target).stat().st_size > 0
    for fid, name in (("mp3-converter", "a.flac"), ("mp3-converter", "a.wav"), ("mp3-to-ogg", "a.mp3")):
        assert _run(media, fid, name).stat().st_size > 0


def test_disguised_files_are_rejected(media):
    (media / "evil.mp4").write_text("#EXTM3U\n#EXT-X-TARGETDURATION:1\n#EXTINF:1,\nfile:///etc/passwd\n#EXT-X-ENDLIST\n")
    (media / "fake.mp4").write_bytes(b"bukan video")
    for name in ("evil.mp4", "fake.mp4"):
        with pytest.raises(ConversionError) as e:
            _run(media, "video-converter", name, "mp4")
        assert e.value.code == "invalid_file"


def test_video_without_audio_to_mp3(media):
    _ff("-f", "lavfi", "-i", "testsrc=duration=1:size=160x120:rate=10", "-pix_fmt", "yuv420p", str(media / "silent.mp4"))
    with pytest.raises(ConversionError) as e:
        _run(media, "video-to-mp3", "silent.mp4")
    assert e.value.code == "invalid_file"
