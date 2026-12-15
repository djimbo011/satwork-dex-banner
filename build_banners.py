#!/usr/bin/env python3
"""Build the SATWORK DEX Screener banners as editable SVG sources.

Each banner is three named layers, so it stays editable in Figma, Illustrator
or Inkscape:

  background  flat satwork black
  artwork     a one-ink dither of a classical sculpture, embedded as a PNG in
              which every dither cell is an exact square (see art/dither.py)
  type        live text in Inter and JetBrains Mono, the two families
              satwork.fun uses, plus the official logo as vector paths

The sculptures are photographs from The Metropolitan Museum of Art's Open
Access collection (public domain, CC0). Sources are listed in art/SOURCES.md.

Run render.cjs afterwards to export the PNG files.
"""
from __future__ import annotations

import base64
import io
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "art"))
from dither import Placement, Tone, hex_color, render  # noqa: E402

FONTS = ROOT / "fonts"
OUT = ROOT / "source"

WIDTH, HEIGHT = 1500, 500   # DEX Screener header ratio is 3:1
GRID = (750, 250)           # dither cells: 2 px each at 1500x500, 4 px at 3000x1000
CELL = 4                    # pixels per cell in the embedded artwork layer (3000x1000)

# Brand values read from the satwork.fun stylesheet and header markup.
BG = "#080808"            # --background: 0 0% 3.1%
TEXT = "#EFEEEB"          # --foreground: 40 10% 93%
MUTED = "#938F8A"         # --muted-foreground: 30 4% 56%
ORANGE = "#F7931A"        # --primary: 33 93% 54%
GOLD = "#F2C14E"          # second stop of the header logo gradient

# Official logo, copied from the <svg viewBox="0 0 20 20"> in the satwork.fun
# site header. It is placed inline (no <symbol>/<use>) so design tools import it.
ICON_GRADIENT = f"""
    <linearGradient id="satwork-lg" x1="0" x2="1" y1="0" y2="1">
      <stop offset="0" stop-color="{ORANGE}"/>
      <stop offset="1" stop-color="{GOLD}"/>
    </linearGradient>"""


def icon(element_id: str, x: float, y: float, size: float) -> str:
    """The official 20x20 logo scaled to `size` px with its top-left corner at (x, y)."""
    k = size / 20
    return (f'<g id="{element_id}" transform="translate({x:.2f} {y:.2f}) scale({k:.4f})">'
            f'<rect x="0.5" y="0.5" width="19" height="19" rx="4" fill="none" stroke="url(#satwork-lg)"/>'
            f'<path d="M6 7h6.5a1.75 1.75 0 010 3.5H7.5a1.75 1.75 0 000 3.5H14" stroke="url(#satwork-lg)" '
            f'stroke-width="1.6" fill="none" stroke-linecap="round"/></g>')


def font_face(family: str, path: Path, text: str, weight_range: str) -> str:
    """Subset a variable font to the glyphs in `text` and return an @font-face rule."""
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["kern", "liga", "calt"]
    options.notdef_outline = True
    font = TTFont(path)
    subsetter = subset.Subsetter(options)
    subsetter.populate(text=text)
    subsetter.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return (f"@font-face{{font-family:'{family}';font-weight:{weight_range};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2');}}")


def artwork(name: str, cutout: str, place: Placement, tone: Tone) -> str:
    """Dither a cutout, save the layer next to the SVG and return it as an <image> element."""
    _, layer = render(ROOT / "art" / "cutouts" / cutout, GRID, place, tone, CELL, hex_color(ORANGE))
    buf = io.BytesIO()
    layer.save(buf, format="PNG", optimize=True)
    (OUT / f"{name}-artwork.png").write_bytes(buf.getvalue())
    data = base64.b64encode(buf.getvalue()).decode()
    return (f'<image id="artwork" x="0" y="0" width="{WIDTH}" height="{HEIGHT}" preserveAspectRatio="none" '
            f'style="image-rendering:pixelated" href="data:image/png;base64,{data}"/>')


def svg_document(title: str, art: str, body: str, texts: list[str], mono_texts: list[str]) -> str:
    inter = font_face("Inter", FONTS / "Inter-var.ttf", "".join(texts) + " ", "100 900")
    mono = font_face("JetBrains Mono", FONTS / "JetBrainsMono-var.ttf", "".join(mono_texts) + " ", "100 800")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">
  <title>{title}</title>
  <defs>
    <style>
      {inter}
      {mono}
      .sans {{ font-family: 'Inter', sans-serif; }}
      .mono {{ font-family: 'JetBrains Mono', monospace; }}
    </style>{ICON_GRADIENT}
  </defs>
  <rect id="background" width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>
  {art}
  <g id="type">
{body}
  </g>
</svg>
"""


def banner_a() -> str:
    """Hermes, god of markets and messengers, facing the logo lockup."""
    left = 112
    icon_size = 96
    word_size = 88
    row_y = 200                          # vertical centre of the icon and wordmark row
    word_x = left + icon_size + 32
    cap_height = 0.727 * word_size       # Inter cap height
    word_base = row_y + cap_height / 2
    line_base = word_base + 80
    meta_base = line_base + 52

    art = artwork("satwork-banner-a", "hermes.png", Placement(left=548, top=20, height=304),
                  Tone(gamma=1.2, detail=1.6, detail_radius=3))
    body = f"""    {icon("icon", left, row_y - icon_size / 2, icon_size)}
    <text id="wordmark" x="{word_x}" y="{word_base:.1f}" class="sans" font-size="{word_size}" font-weight="600" letter-spacing="{0.12 * word_size:.2f}" fill="{TEXT}">SATWORK</text>
    <text id="line" x="{left}" y="{line_base:.1f}" class="sans" font-size="40" font-weight="500" letter-spacing="-0.4" fill="{TEXT}">Work that pays in BTC</text>
    <text id="meta" x="{left + 2}" y="{meta_base:.1f}" class="mono" font-size="24" font-weight="500" fill="{MUTED}">$SAT · satwork.fun</text>"""
    return svg_document("SATWORK DEX Screener banner, variation A (Hermes)", art, body,
                        ["SATWORK", "Work that pays in BTC"], ["$SAT · satwork.fun"])


def banner_b() -> str:
    """A marble hand holding a scroll, next to the satwork.fun hero line."""
    left = 720
    head_size = 64
    tracking = -0.03 * head_size
    head_base_1 = 190
    head_base_2 = head_base_1 + 76
    row_y = 352                          # centre of the small logo lockup
    icon_size = 52
    word_size = 32
    word_x = left + icon_size + 18
    word_base = row_y + 0.727 * word_size / 2

    art = artwork("satwork-banner-b", "hand.png", Placement(left=14, top=30, height=192),
                  Tone(gamma=1.2, detail=1.6, detail_radius=3))
    body = f"""    <text id="headline-1" x="{left}" y="{head_base_1}" class="sans" font-size="{head_size}" font-weight="600" letter-spacing="{tracking:.2f}" fill="{TEXT}">The future of work is</text>
    <text id="headline-2" x="{left}" y="{head_base_2}" class="sans" font-size="{head_size}" font-weight="600" letter-spacing="{tracking:.2f}" fill="{TEXT}">denominated in <tspan fill="{ORANGE}">Bitcoin</tspan></text>
    {icon("icon", left, row_y - icon_size / 2, icon_size)}
    <text id="wordmark" x="{word_x}" y="{word_base:.1f}" class="sans" font-size="{word_size}" font-weight="600" letter-spacing="{0.12 * word_size:.2f}" fill="{TEXT}">SATWORK</text>
    <text id="meta" x="{word_x + 212}" y="{word_base - 1:.1f}" class="mono" font-size="22" font-weight="500" fill="{MUTED}">$SAT · satwork.fun</text>"""
    return svg_document("SATWORK DEX Screener banner, variation B (hand with scroll)", art, body,
                        ["The future of work is", "denominated in Bitcoin", "SATWORK"], ["$SAT · satwork.fun"])


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, build in (("satwork-banner-a", banner_a), ("satwork-banner-b", banner_b)):
        path = OUT / f"{name}.svg"
        path.write_text(build(), encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
