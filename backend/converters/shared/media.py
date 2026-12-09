"""Bantuan bersama untuk fitur video & audio: pemanggil FFmpeg yang aman + pengaturan codec."""
import shutil
import subprocess
from pathlib import Path

from ..base import MB, ConversionError, Option

# Batas tiap jenis (dipakai lewat  Converter(..., **VIDEO)  /  **AUDIO)
VIDEO = dict(max_bytes=1024 * MB, timeout=600)
AUDIO = dict(max_bytes=1024 * MB, timeout=300)

VIDEO_IN = frozenset({"mp4", "mov", "mkv", "webm", "avi"})
VIDEO_IN_MORE = VIDEO_IN | {"flv", "wmv", "m4v", "3gp"}
AUDIO_IN = frozenset({"mp3", "wav", "ogg", "m4a", "aac", "flac", "opus"})

# Format input DIPAKSA sesuai ekstensi. File yang menyamar (mis. playlist teks bernama .mp4) jadi ditolak.
INPUT_FORMAT = {"mp4": "mov", "mov": "mov", "m4v": "mov", "3gp": "mov", "m4a": "mov",
                "mkv": "matroska", "webm": "matroska", "avi": "avi", "flv": "flv", "wmv": "asf",
                "mp3": "mp3", "wav": "wav", "ogg": "ogg", "opus": "ogg", "flac": "flac", "aac": "aac"}

_H264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k"]
VIDEO_CODECS = {
    "mp4": _H264 + ["-movflags", "+faststart"],
    "mov": _H264 + ["-movflags", "+faststart"],
    "mkv": _H264,
    "webm": ["-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0", "-row-mt", "1", "-cpu-used", "4",
             "-c:a", "libopus", "-b:a", "128k"],
}
AUDIO_CODECS = {
    "mp3": ["-codec:a", "libmp3lame", "-q:a", "2"],
    "wav": ["-codec:a", "pcm_s16le"],
    "ogg": ["-codec:a", "libvorbis", "-q:a", "5"],
    "m4a": ["-codec:a", "aac", "-b:a", "192k"],
    "flac": ["-codec:a", "flac"],
}


def run_ffmpeg(args: list, timeout: int, out: Path) -> None:
    """Jalankan FFmpeg dengan aman: tanpa shell, ada batas waktu, hanya boleh membaca file lokal."""
    exe = shutil.which("ffmpeg")
    if not exe:
        raise ConversionError("dependency_missing")
    cmd = [exe, "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
           "-protocol_whitelist", "file", *args]
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise ConversionError("timeout")
    except subprocess.CalledProcessError:
        raise ConversionError("invalid_file")
    if not out.exists() or out.stat().st_size == 0:
        raise ConversionError("convert_failed")


def _input(src: Path) -> list:
    return ["-f", INPUT_FORMAT[src.suffix.lstrip(".").lower()], "-i", str(src)]


def to_video(src: Path, out_dir: Path, target: str, timeout: int) -> Path:
    out = out_dir / f"result.{target}"
    run_ffmpeg([*_input(src), "-map", "0:v:0", "-map", "0:a:0?",        # video pertama + audio (jika ada)
                "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",              # lebar/tinggi harus genap
                *VIDEO_CODECS[target], str(out)], timeout - 10, out)     # FFmpeg berhenti lebih awal dari server
    return out


def to_audio(src: Path, out_dir: Path, target: str, timeout: int) -> Path:
    out = out_dir / f"result.{target}"
    run_ffmpeg([*_input(src), "-vn", "-map", "0:a:0", *AUDIO_CODECS[target], str(out)], timeout - 10, out)
    return out


# ---------- GIF ----------
INPUT_FORMAT["gif"] = "gif"
GIF = dict(max_bytes=100 * MB, timeout=180)             # input berupa GIF
VIDEO_TO_GIF = dict(max_bytes=200 * MB, timeout=300)    # input video, hasil GIF

# Pilihan yang bisa diatur pengguna untuk Video ke GIF (HARUS sama dengan options di frontend/src/features.js)
GIF_OPTIONS = (
    Option("width", (240, 320, 480, 640), 480),      # lebar maksimal (px)
    Option("fps", (5, 8, 10, 12, 15), 12),           # gambar per detik
    Option("duration", (3, 5, 10, 15, 30), 10),      # durasi (detik) dihitung dari awal video
)
GIF_MAX_OUTPUT = 100 * MB      # hasil GIF lebih besar dari ini dianggap gagal (mencegah disk penuh)


def to_gif(src: Path, out_dir: Path, timeout: int, width: int = 480, fps: int = 12, duration: int = 10) -> Path:
    out = out_dir / "result.gif"
    vf = (f"fps={int(fps)},scale='min({int(width)},iw)':-2:flags=lanczos,split[a][b];"
          "[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=5")
    run_ffmpeg([*_input(src), "-map", "0:v:0", "-an", "-t", str(int(duration)), "-fs", str(GIF_MAX_OUTPUT),
                "-vf", vf, "-loop", "0", str(out)], timeout - 10, out)
    if out.stat().st_size >= GIF_MAX_OUTPUT:
        raise ConversionError("output_too_large")
    return out


def gif_to_webp(src: Path, out_dir: Path, timeout: int) -> Path:
    out = out_dir / "result.webp"
    run_ffmpeg([*_input(src), "-map", "0:v:0", "-an", "-c:v", "libwebp", "-lossless", "0",
                "-q:v", "75", "-loop", "0", str(out)], timeout - 10, out)
    return out
