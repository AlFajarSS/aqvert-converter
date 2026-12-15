"""Jalankan dari folder backend:  python -m pytest -q"""
import pytest
from PIL import Image

from converters import REGISTRY
from converters.base import ConversionError
from converters.image.svg_converter import validate_svg

SVG = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 200"><rect width="400" height="200" fill="red"/></svg>'


def run(fid, src, tmp_path, target=None):
    conv = REGISTRY[fid]
    out = tmp_path / "out"
    out.mkdir(exist_ok=True)
    return conv.func(src, out, target or conv.default_target)


@pytest.fixture
def files(tmp_path):
    Image.new("RGBA", (120, 80), (255, 0, 0, 100)).save(tmp_path / "a.png")
    Image.new("RGBA", (120, 80), (0, 0, 255, 100)).save(tmp_path / "a.webp", "WEBP")
    Image.new("RGB", (120, 80), (0, 200, 0)).save(tmp_path / "a.jfif", "JPEG")
    (tmp_path / "fake.png").write_bytes(b"bukan gambar")
    return tmp_path


def test_registry_has_all_features():
    assert set(REGISTRY) == {"image-converter", "png-to-svg", "webp-to-jpg", "webp-to-png",
                             "jfif-to-png", "heic-to-jpg", "heic-to-png", "svg-converter",
                             "video-converter", "mp4-converter", "mov-to-mp4", "video-to-mp3", "mp4-to-mp3",
                             "audio-converter", "mp3-converter", "mp3-to-ogg",
                             "video-to-gif", "gif-to-mp4", "gif-to-webp", "pdf-converter", "document-converter"}


def test_parse_options():
    from converters.base import parse_options
    gif = REGISTRY["video-to-gif"]
    assert parse_options(gif, None) == {"width": 480, "fps": 12, "duration": 10}
    assert parse_options(gif, '{"width": 240}')["width"] == 240
    for bad in ('{"width": 999}', '{"fps": true}', '{"x": 1}', "[1]", "bukan json", '{"width": "480"}'):
        with pytest.raises(ConversionError) as e:
            parse_options(gif, bad)
        assert e.value.code == "bad_option"
    assert parse_options(REGISTRY["png-to-svg"], None) == {}       # fitur tanpa pilihan
    with pytest.raises(ConversionError):
        parse_options(REGISTRY["png-to-svg"], '{"width": 1}')


def test_all_features_load_without_error():
    from converters import FAILED
    assert not FAILED, FAILED


def test_category_comes_from_folder_name():
    assert REGISTRY["png-to-svg"].category == "image"
    assert REGISTRY["mp3-to-ogg"].category == "video-and-audio"
    assert REGISTRY["mp3-to-ogg"].max_bytes == 1024 * 1024 * 1024
    assert REGISTRY["png-to-svg"].max_bytes == 200 * 1024 * 1024


@pytest.mark.parametrize("target,fmt", [("png", "PNG"), ("jpg", "JPEG"), ("webp", "WEBP"), ("gif", "GIF")])
def test_image_converter(files, target, fmt):
    assert Image.open(run("image-converter", files / "a.png", files, target)).format == fmt


def test_webp_to_png_keeps_alpha(files):
    im = Image.open(run("webp-to-png", files / "a.webp", files))
    assert im.format == "PNG" and im.mode == "RGBA"


def test_webp_to_jpg(files):
    assert Image.open(run("webp-to-jpg", files / "a.webp", files)).format == "JPEG"


def test_jfif_to_png(files):
    assert Image.open(run("jfif-to-png", files / "a.jfif", files)).format == "PNG"


def test_png_to_svg(files):
    assert b"<svg" in run("png-to-svg", files / "a.png", files).read_bytes()


@pytest.mark.parametrize("fid,name,code", [
    ("png-to-svg", "fake.png", "invalid_image"), ("webp-to-jpg", "a.png", "wrong_format"),
    ("webp-to-png", "a.png", "wrong_format"), ("jfif-to-png", "a.webp", "wrong_format")])
def test_rejects_bad_files(files, fid, name, code):
    with pytest.raises(ConversionError) as e:
        run(fid, files / name, files)
    assert e.value.code == code


def test_svg_validation():
    assert validate_svg(SVG) == (400.0, 200.0)
    for bad in (b"<svg xmlns='http://www.w3.org/2000/svg'><script>1</script></svg>",
                b"<!DOCTYPE svg [<!ENTITY a 'x'>]><svg xmlns='http://www.w3.org/2000/svg'>&a;</svg>",
                b"<svg xmlns='http://www.w3.org/2000/svg'><image href='http://evil/x.png'/></svg>"):
        with pytest.raises(ConversionError) as e:
            validate_svg(bad)
        assert e.value.code == "svg_unsafe"


def test_svg_render(tmp_path):
    try:
        import cairosvg  # noqa: F401
    except Exception:
        pytest.skip("cairosvg/Cairo tidak terpasang")
    (tmp_path / "a.svg").write_bytes(SVG)
    assert Image.open(run("svg-converter", tmp_path / "a.svg", tmp_path)).size == (2048, 1024)


def test_heic_needs_library(tmp_path):
    try:
        import pillow_heif  # noqa: F401
        pytest.skip("pillow-heif terpasang")
    except ImportError:
        (tmp_path / "a.heic").write_bytes(b"x" * 50)
        with pytest.raises(ConversionError) as e:
            run("heic-to-jpg", tmp_path / "a.heic", tmp_path)
        assert e.value.code == "dependency_missing"
