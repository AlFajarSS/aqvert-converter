"""Tes fitur GIF. Dilewati otomatis jika FFmpeg tidak terpasang."""
import shutil
import subprocess

import pytest
from PIL import Image

from converters import REGISTRY
from converters.base import ConversionError

pytestmark = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="FFmpeg tidak terpasang")


def _ff(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def _run(tmp_path, fid, name):
    conv = REGISTRY[fid]
    out = tmp_path / f"out_{fid}_{name}"
    out.mkdir()
    return conv.func(tmp_path / name, out, conv.default_target)


@pytest.fixture
def media(tmp_path):
    _ff("-f", "lavfi", "-i", "testsrc=duration=2:size=320x240:rate=10", "-pix_fmt", "yuv420p", str(tmp_path / "v.mp4"))
    _ff("-f", "lavfi", "-i", "testsrc=duration=40:size=160x120:rate=10", "-pix_fmt", "yuv420p", str(tmp_path / "long.mp4"))
    frames = [Image.new("RGB", (101, 75), (i * 40, 255 - i * 40, 128)) for i in range(6)]   # ukuran ganjil
    frames[0].save(tmp_path / "anim.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    return tmp_path


def test_video_to_gif(media):
    im = Image.open(_run(media, "video-to-gif", "v.mp4"))
    assert im.format == "GIF" and im.n_frames > 1


def test_video_to_gif_default_options(media):
    im = Image.open(_run(media, "video-to-gif", "long.mp4"))       # bawaan: 10 detik, 12 fps
    assert 115 <= im.n_frames <= 125


def test_video_to_gif_options_change_the_result(media):
    conv = REGISTRY["video-to-gif"]
    out = media / "out_opts"
    out.mkdir()
    im = Image.open(conv.func(media / "v.mp4", out, "gif", width=240, fps=5, duration=1))
    assert im.size[0] == 240 and 4 <= im.n_frames <= 6


def test_gif_result_that_is_too_large_is_rejected(media, monkeypatch):
    monkeypatch.setattr("converters.shared.media.GIF_MAX_OUTPUT", 20_000)
    with pytest.raises(ConversionError) as e:
        _run(media, "video-to-gif", "long.mp4")
    assert e.value.code == "output_too_large"


def test_gif_to_mp4_and_webp(media):
    assert _run(media, "gif-to-mp4", "anim.gif").stat().st_size > 0
    assert Image.open(_run(media, "gif-to-webp", "anim.gif")).n_frames == 6


def test_fake_gif_is_rejected(media):
    (media / "fake.gif").write_bytes(b"bukan gif")
    for fid in ("gif-to-mp4", "gif-to-webp"):
        with pytest.raises(ConversionError) as e:
            _run(media, fid, "fake.gif")
        assert e.value.code == "invalid_file"
