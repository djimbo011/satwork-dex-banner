#!/usr/bin/env python3
"""One-ink ordered dither for the banner artwork.

Takes a cutout photo (RGBA, subject on a transparent background), places it on a
grid of cells the size of the banner, and decides for every cell whether it gets
ink or stays empty. The decision is a Bayer 8x8 threshold, the same ordered
pattern used in print-style dither visuals, so the result reads as a single
colour printed on black.

The output is two files:
  <name>-cells.png   one pixel per cell, 1-bit (white = ink); handy for checks
  <name>.png         the ink layer at banner resolution, orange on transparent,
                     every cell an exact square of `--cell` pixels
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def bayer_matrix(size: int) -> np.ndarray:
    """Normalised Bayer threshold matrix (values strictly between 0 and 1)."""
    m = np.zeros((1, 1))
    while m.shape[0] < size:
        m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    return (m + 0.5) / m.size


@dataclass(frozen=True)
class Placement:
    """Where the subject sits on the cell grid."""
    left: float          # cell x of the subject's bounding box
    top: float           # cell y of the subject's bounding box
    height: float        # subject height in cells (width follows the aspect ratio)
    flip: bool = False


@dataclass(frozen=True)
class Tone:
    gamma: float = 1.0          # >1 darkens mid-tones, <1 lifts them
    low: float = 2.0            # percentile mapped to no ink
    high: float = 99.0          # percentile mapped to full ink
    detail: float = 1.2         # local contrast boost (unsharp amount)
    detail_radius: float = 3.0  # in cells
    drop_neutral: float = 0.0   # remove grey/white leftovers below this saturation (0 = off)


def subject_on_grid(cutout: Image.Image, grid: tuple[int, int], place: Placement, supersample: int = 2):
    """Return (luminance, alpha) arrays on the cell grid, `supersample` times finer."""
    rgba = cutout.convert("RGBA")
    bbox = rgba.getchannel("A").getbbox()
    rgba = rgba.crop(bbox)
    if place.flip:
        rgba = rgba.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    scale = place.height * supersample / rgba.height
    size = (max(1, round(rgba.width * scale)), max(1, round(rgba.height * scale)))
    small = rgba.resize(size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (grid[0] * supersample, grid[1] * supersample), (0, 0, 0, 0))
    canvas.alpha_composite(small, (round(place.left * supersample), round(place.top * supersample)))
    return canvas


def tone_map(canvas: Image.Image, tone: Tone, supersample: int) -> tuple[np.ndarray, np.ndarray]:
    rgb = np.asarray(canvas.convert("RGB"), dtype=np.float64) / 255
    alpha = np.asarray(canvas.getchannel("A"), dtype=np.float64) / 255
    if tone.drop_neutral > 0:
        saturation = rgb.max(axis=2) - rgb.min(axis=2)
        alpha = np.where((saturation < tone.drop_neutral) & (rgb.max(axis=2) > 0.55), 0.0, alpha)
    luma = rgb @ np.array([0.2126, 0.7152, 0.0722])
    # Local contrast: unsharp mask on the luminance, radius in cells.
    if tone.detail > 0:
        image = Image.fromarray(np.uint8(np.clip(luma, 0, 1) * 255))
        blurred = np.asarray(image.filter(ImageFilter.GaussianBlur(tone.detail_radius * supersample)), dtype=np.float64) / 255
        luma = luma + tone.detail * (luma - blurred)
    inside = alpha > 0.5
    lo, hi = np.percentile(luma[inside], [tone.low, tone.high]) if inside.any() else (0.0, 1.0)
    level = np.clip((luma - lo) / max(hi - lo, 1e-6), 0, 1) ** tone.gamma
    return level * alpha, alpha


def downsample(values: np.ndarray, factor: int) -> np.ndarray:
    h, w = values.shape[0] // factor, values.shape[1] // factor
    return values[: h * factor, : w * factor].reshape(h, factor, w, factor).mean(axis=(1, 3))


def dither(level: np.ndarray, alpha: np.ndarray, matrix: np.ndarray) -> np.ndarray:
    reps = (level.shape[0] // matrix.shape[0] + 1, level.shape[1] // matrix.shape[1] + 1)
    threshold = np.tile(matrix, reps)[: level.shape[0], : level.shape[1]]
    return (level > threshold) & (alpha > 0.5)


def ink_layer(cells: np.ndarray, cell: int, color: tuple[int, int, int]) -> Image.Image:
    """Two-colour palette image: index 0 transparent, index 1 ink. Each cell is `cell` px square."""
    big = np.kron(cells.astype(np.uint8), np.ones((cell, cell), dtype=np.uint8))
    layer = Image.fromarray(big, "P")
    layer.putpalette([0, 0, 0, *color])
    layer.info["transparency"] = 0
    return layer


def render(cutout: Path, grid: tuple[int, int], place: Placement, tone: Tone, cell: int,
           ink: tuple[int, int, int], supersample: int = 2) -> tuple[np.ndarray, Image.Image]:
    """Dither `cutout` onto the grid. Returns the cell mask and the ink layer image."""
    canvas = subject_on_grid(Image.open(cutout), grid, place, supersample)
    level, alpha = tone_map(canvas, tone, supersample)
    cells = dither(downsample(level, supersample), downsample(alpha, supersample), bayer_matrix(8))
    return cells, ink_layer(cells, cell, ink)


def hex_color(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cutout", type=Path)
    p.add_argument("out", type=Path, help="output path without extension")
    p.add_argument("--grid", default="750x250", help="cells across x down (default 750x250)")
    p.add_argument("--cell", type=int, default=4, help="pixels per cell in the big PNG (default 4)")
    p.add_argument("--left", type=float, required=True)
    p.add_argument("--top", type=float, required=True)
    p.add_argument("--height", type=float, required=True)
    p.add_argument("--flip", action="store_true")
    p.add_argument("--gamma", type=float, default=1.0)
    p.add_argument("--low", type=float, default=2.0)
    p.add_argument("--high", type=float, default=99.0)
    p.add_argument("--detail", type=float, default=1.2)
    p.add_argument("--detail-radius", type=float, default=3.0)
    p.add_argument("--drop-neutral", type=float, default=0.0)
    p.add_argument("--ink", default="#F7931A")
    a = p.parse_args()

    grid = tuple(int(v) for v in a.grid.lower().split("x"))
    cells, layer = render(a.cutout, grid, Placement(a.left, a.top, a.height, a.flip),
                          Tone(a.gamma, a.low, a.high, a.detail, a.detail_radius, a.drop_neutral),
                          a.cell, hex_color(a.ink))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.uint8(cells) * 255).convert("1").save(a.out.parent / f"{a.out.name}-cells.png")
    layer.save(a.out.parent / f"{a.out.name}.png", optimize=True)
    print(f"{a.out.name}: {grid[0]}x{grid[1]} cells, {cells.mean() * 100:.1f}% inked")


if __name__ == "__main__":
    main()
