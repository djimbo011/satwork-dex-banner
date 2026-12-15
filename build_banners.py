#!/usr/bin/env python3
"""Build the SATWORK DEX Screener banners as editable SVG sources.

Writes source/satwork-banner-a.svg and source/satwork-banner-b.svg. Text stays
live (Inter and JetBrains Mono, the two families satwork.fun uses), and each SVG
embeds a subset of both fonts so it renders the same in any browser. The icon
is the vector logo from the satwork.fun site header, used unmodified.

Run render.cjs afterwards to export the PNG files.
"""
from __future__ import annotations

import base64
import io
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
OUT = ROOT / "source"

WIDTH, HEIGHT = 1500, 500  # DEX Screener header ratio is 3:1

# Brand values read from the satwork.fun stylesheet and header markup.
BG = "#080808"            # --background: 0 0% 3.1%
TEXT = "#EFEEEB"          # --foreground: 40 10% 93%
MUTED = "#938F8A"         # --muted-foreground: 30 4% 56%
HAIRLINE = "#262626"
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


def grid(element_id: str, step: int, opacity: float, cx: float, cy: float, radius: float) -> str:
    """Hairline grid (the satwork.fun hero texture) that fades out from (cx, cy).

    Drawn as plain line segments, one per cell edge, each with its own opacity,
    so it survives import into Figma, Illustrator or Inkscape.
    """
    segments = []

    def add(x1, y1, x2, y2):
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        falloff = max(0.0, 1 - ((mx - cx) ** 2 + ((my - cy) * 1.6) ** 2) ** 0.5 / radius)
        alpha = opacity * falloff ** 1.5
        if alpha >= 0.004:
            segments.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke-opacity="{alpha:.3f}"/>')

    for x in range(0, WIDTH + 1, step):
        for y in range(0, HEIGHT, step):
            add(x + 0.5, y, x + 0.5, min(y + step, HEIGHT))
    for y in range(0, HEIGHT + 1, step):
        for x in range(0, WIDTH, step):
            add(x, y + 0.5, min(x + step, WIDTH), y + 0.5)
    return f'<g id="{element_id}" stroke="#FFFFFF" stroke-width="1">' + "".join(segments) + "</g>"


def svg_document(title: str, defs: str, body: str, texts: list[str], mono_texts: list[str]) -> str:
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
    {defs}
  </defs>
{body}
</svg>
"""


def banner_a() -> str:
    """Logo lockup over the four settlement steps from the satwork.fun hero."""
    icon_size = 152
    word_size = 104
    lockup_y = 200                     # vertical centre of the lockup
    gap = 44
    word_width = 581.5                 # measured in Chromium, without trailing tracking
    icon_x = (WIDTH - (icon_size + gap + word_width)) / 2
    word_x = icon_x + icon_size + gap
    cap_height = 0.727 * word_size     # Inter cap height
    baseline = lockup_y + cap_height / 2

    rail_y = 372
    steps = [("01", "Task created"), ("02", "Contributor matched"),
             ("03", "Work submitted"), ("04", "BTC released")]
    node_xs = [300, 600, 900, 1200]
    node = 20

    defs = ""
    texture = grid("grid", 40, 0.07, WIDTH / 2, 210, 820)

    rail = [f'<line x1="0" y1="{rail_y}" x2="{WIDTH}" y2="{rail_y}" stroke="{HAIRLINE}" stroke-width="2"/>',
            f'<line x1="{node_xs[0]}" y1="{rail_y}" x2="{node_xs[-1]}" y2="{rail_y}" stroke="{ORANGE}" stroke-width="3" stroke-linecap="round"/>']
    labels = []
    for (num, name), x in zip(steps, node_xs):
        last = num == "04"
        rail.append(f'<rect x="{x - node / 2}" y="{rail_y - node / 2}" width="{node}" height="{node}" rx="5" '
                    f'fill="{ORANGE if last else BG}" stroke="{ORANGE}" stroke-width="3"/>')
        labels.append(f'<text x="{x}" y="{rail_y + 44}" text-anchor="middle" class="mono" font-size="18" font-weight="500" '
                      f'fill="{ORANGE if last else MUTED}">{num}</text>')
        labels.append(f'<text x="{x}" y="{rail_y + 72}" text-anchor="middle" class="mono" font-size="18" font-weight="500" '
                      f'fill="{TEXT if last else MUTED}">{name}</text>')

    body = f"""  <g id="background">
    <rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>
    {texture}
  </g>
  <g id="lockup">
    {icon("icon", icon_x, lockup_y - icon_size / 2, icon_size)}
    <text id="wordmark" x="{word_x:.2f}" y="{baseline:.1f}" class="sans" font-size="{word_size}" font-weight="600" letter-spacing="{0.12 * word_size:.2f}" fill="{TEXT}">SATWORK</text>
  </g>
  <g id="settlement-rail">
    {chr(10).join('    ' + r for r in rail).strip()}
  </g>
  <g id="step-labels">
    {chr(10).join('    ' + t for t in labels).strip()}
  </g>"""
    texts = ["SATWORK"]
    mono_texts = [n + s for n, s in steps]
    return svg_document("SATWORK DEX Screener banner, variation A (lockup + settlement steps)", defs, body, texts, mono_texts)


def banner_b() -> str:
    """The satwork.fun hero headline with the logo at display size."""
    left = 112
    head_size = 84
    tracking = -0.04 * head_size
    head_base_1 = 198
    head_base_2 = head_base_1 + 88
    meta_base = head_base_2 + 76

    icon_size = 272
    icon_cx, icon_cy = 1224, 250

    defs = ""
    texture = grid("grid", 40, 0.08, icon_cx, icon_cy, 520)

    body = f"""  <g id="background">
    <rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>
    {texture}
  </g>
  <g id="headline">
    <text x="{left}" y="{head_base_1}" class="sans" font-size="{head_size}" font-weight="600" letter-spacing="{tracking:.2f}" fill="{TEXT}">The future of work is</text>
    <text x="{left}" y="{head_base_2}" class="sans" font-size="{head_size}" font-weight="600" letter-spacing="{tracking:.2f}" fill="{TEXT}">denominated in <tspan fill="{ORANGE}">Bitcoin</tspan></text>
  </g>
  <g id="meta">
    <text x="{left + 2}" y="{meta_base}" class="sans" font-size="28" font-weight="600" letter-spacing="3.36" fill="{TEXT}">SATWORK</text>
    <text x="{left + 180}" y="{meta_base - 1}" class="mono" font-size="20" font-weight="500" fill="{MUTED}">$SAT · satwork.fun</text>
  </g>
  {icon("icon", icon_cx - icon_size / 2, icon_cy - icon_size / 2, icon_size)}"""
    texts = ["The future of work is", "denominated in Bitcoin", "SATWORK"]
    mono_texts = ["$SAT · satwork.fun"]
    return svg_document("SATWORK DEX Screener banner, variation B (hero headline)", defs, body, texts, mono_texts)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, build in (("satwork-banner-a.svg", banner_a), ("satwork-banner-b.svg", banner_b)):
        path = OUT / name
        path.write_text(build(), encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
