# SATWORK DEX Screener banner (SW-1001)

Two banner variations for the SATWORK ($SAT) token page on DEX Screener, built from the satwork.fun visual identity: the near-black background, Bitcoin orange, Inter and JetBrains Mono, and the official logo from the site header.

**Variation A**: logo lockup over the four settlement steps shown on satwork.fun (task created, contributor matched, work submitted, BTC released).

![Variation A](png/satwork-banner-a-1500x500.png)

**Variation B**: the satwork.fun hero headline next to the logo at display size.

![Variation B](png/satwork-banner-b-1500x500.png)

How both read at the size DEX Screener serves (600x200) and at 360x120, roughly the width a phone gives the header:

![Review sheet](preview/review-sheet.png)

## Files

| File | What it is |
| --- | --- |
| `png/satwork-banner-{a,b}-1500x500.png` | Upload file (3:1) |
| `png/satwork-banner-{a,b}-3000x1000.png` | 2x master for later crops |
| `png/satwork-banner-{a,b}-600x200.png` | The size DEX Screener serves |
| `source/satwork-banner-{a,b}.svg` | Editable source with live text and named layers |
| `fonts/` | Inter and JetBrains Mono (SIL Open Font License) |
| `build_banners.py`, `render.cjs`, `make_exports.py` | Rebuild the sources and PNGs |

## Size

DEX Screener token headers are 3:1. On 15 Dec 2026 its public token-profiles API listed 30 profiles, every header URL asked the CDN for `width=600&height=200&fit=crop`, and the 12 headers downloaded were all 600x200. An upload that is not 3:1 gets center-cropped, so upload the 1500x500 file.

All text and the logo sit inside the frame with at least 100 px of margin on the sides, so nothing important is lost if a client crops a few pixels.

## Brand values used

| Role | Value | Source |
| --- | --- | --- |
| Background | `#080808` | `--background: 0 0% 3.1%` in the satwork.fun stylesheet |
| Text | `#EFEEEB` | `--foreground: 40 10% 93%` |
| Muted text | `#938F8A` | `--muted-foreground: 30 4% 56%` |
| Accent | `#F7931A` | `--primary: 33 93% 54%` |
| Logo gradient | `#F7931A` to `#F2C14E` | Header logo SVG on satwork.fun |
| Display type | Inter 600, -0.04em tracking | Hero headline on satwork.fun |
| Wordmark | Inter 600, 0.12em tracking | Header wordmark on satwork.fun |
| Labels | JetBrains Mono 500 | Mono labels on satwork.fun |

The logo is the site's own 20x20 vector (rounded square and the S stroke) scaled up without changes. The faint grid is the hairline grid from the satwork.fun hero, faded out toward the edges.

## Editing

Open `source/satwork-banner-a.svg` or `-b.svg` in Figma (drag the file onto the canvas), Illustrator or Inkscape. Text stays editable as long as Inter and JetBrains Mono are installed, and both are free in `fonts/` and on Google Fonts. Each SVG also embeds a subset of both fonts, so it renders correctly in any browser without installing anything.

Layer groups: `background` (with `grid`), `lockup` (`icon`, `wordmark`), `settlement-rail`, `step-labels` in A; `background`, `headline`, `meta`, `icon` in B. The grid is drawn as plain line segments and the logo as plain shapes, with no patterns, masks or `<use>` references, so design tools import them as normal layers.

## Rebuild

```sh
python3 build_banners.py          # writes source/*.svg (needs fonttools + brotli)
node render.cjs                   # PNGs at 1x and 2x with headless Chromium (Playwright)
python3 make_exports.py           # 600x200 copies and preview/review-sheet.png (Pillow)
```

Layout values are in `build_banners.py`: sizes, positions and colors are named at the top of each banner function.

## License

Made for SATWORK bounty SW-1001. On acceptance the design is SATWORK's to use, modify and publish. Inter and JetBrains Mono are under the SIL Open Font License 1.1 (see `fonts/OFL-*.txt`).
