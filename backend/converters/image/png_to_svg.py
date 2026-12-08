"""PNG -> SVG. Pakai vtracer bila terpasang, kalau tidak pakai fallback murni Pillow."""
from pathlib import Path

from ..base import Converter, ConversionError, open_image


def _fallback_svg(img) -> str:
    w, h = img.size
    scale = min(1.0, 160 / max(w, h))
    small = img.convert("RGBA").resize((max(1, round(w * scale)), max(1, round(h * scale))))
    sw, sh = small.size
    rgb = small.convert("RGB").quantize(24).convert("RGB").load()
    alpha = small.getchannel("A").load()
    rects = []
    for y in range(sh):
        x = 0
        while x < sw:
            if alpha[x, y] < 128:
                x += 1
                continue
            c, x0 = rgb[x, y], x
            while x < sw and alpha[x, y] >= 128 and rgb[x, y] == c:
                x += 1
            rects.append(f'<rect x="{x0}" y="{y}" width="{x - x0}" height="1" fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sw} {sh}" width="{w}" height="{h}" '
            f'shape-rendering="crispEdges">{"".join(rects)}</svg>')


def convert(src: Path, out_dir: Path, target: str) -> Path:
    img = open_image(src, {"PNG"})
    out = out_dir / "result.svg"
    try:
        import vtracer  # type: ignore
        vtracer.convert_image_to_svg_py(str(src), str(out), colormode="color")
        if out.exists() and out.stat().st_size > 0:
            return out
    except Exception:
        pass  # lanjut ke fallback
    try:
        out.write_text(_fallback_svg(img), encoding="utf-8")
    except Exception:
        raise ConversionError("convert_failed")
    return out


CONVERTER = Converter("png-to-svg", frozenset({"png"}), ("svg",), "svg", convert)
