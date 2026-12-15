# SATWORK DEX Screener banner (SW-1001)

Two banner variations for the SATWORK ($SAT) token page on DEX Screener. Both use the satwork.fun identity: the near-black background, Bitcoin orange, Inter and JetBrains Mono, and the official logo from the site header. Each one adds a classical sculpture printed as a one-ink dither in Bitcoin orange.

**Variation A, Hermes.** Hermes was the Greek god of markets, trade and messengers. His marble head faces the logo lockup and the line "Work that pays in BTC", which comes from the marketplace description on satwork.fun.

![Variation A](png/satwork-banner-a-1500x500.png)

**Variation B, a hand holding a scroll.** A marble hand grips a rolled scroll, a task taken on. Next to it is the satwork.fun hero line "The future of work is denominated in Bitcoin".

![Variation B](png/satwork-banner-b-1500x500.png)

How both read at the size DEX Screener serves (600x200) and at 360x120, roughly the width a phone gives the header:

![Review sheet](preview/review-sheet.png)

The first round of designs (logo over the settlement steps, and the hero headline with a large logo) is kept in `earlier/`.

## Files

| File | What it is |
| --- | --- |
| `png/satwork-banner-{a,b}-1500x500.png` | Upload file (3:1) |
| `png/satwork-banner-{a,b}-3000x1000.png` | 2x master for later crops |
| `png/satwork-banner-{a,b}-600x200.png` | The size DEX Screener serves |
| `source/satwork-banner-{a,b}.svg` | Editable source with live text, the vector logo and the artwork layer |
| `source/satwork-banner-{a,b}-artwork.png` | The artwork layer on its own (transparent background) |
| `art/` | Dither tool, sculpture cutouts and their sources |
| `fonts/` | Inter and JetBrains Mono (SIL Open Font License) |
| `build_banners.py`, `render.cjs`, `make_exports.py` | Rebuild the sources and PNGs |
| `earlier/` | First-round designs |

## Size

DEX Screener token headers are 3:1. On 15 Dec 2026 its public token-profiles API listed 30 profiles, every header URL asked the CDN for `width=600&height=200&fit=crop`, and the 12 headers downloaded were all 600x200. An upload that is not 3:1 gets center-cropped, so upload the 1500x500 file.

The text and the logo keep at least 112 px from the left edge and 150 px from the right edge.

## Artwork

The sculptures are photographs from The Metropolitan Museum of Art's Open Access collection, released into the public domain (CC0). `art/SOURCES.md` lists the objects, accession numbers and credit lines.

The dither works like a single-colour print. The banner is divided into 750 x 250 cells, 2 px each at 1500x500. Each cell either gets ink or stays black, decided by an 8x8 Bayer threshold after a light contrast curve. There are no tints, gradients or glows, only Bitcoin orange `#F7931A` on satwork black `#080808`. At the 600x200 size the cells blend into a fine grain and the sculpture reads as a tonal image.

## Brand values used

| Role | Value | Source |
| --- | --- | --- |
| Background | `#080808` | `--background: 0 0% 3.1%` in the satwork.fun stylesheet |
| Text | `#EFEEEB` | `--foreground: 40 10% 93%` |
| Muted text | `#938F8A` | `--muted-foreground: 30 4% 56%` |
| Accent and ink | `#F7931A` | `--primary: 33 93% 54%` |
| Logo gradient | `#F7931A` to `#F2C14E` | Header logo SVG on satwork.fun |
| Headline | Inter 600, -0.03em tracking | Hero headline on satwork.fun, which uses -0.04em at a larger size |
| Wordmark | Inter 600, 0.12em tracking | Header wordmark on satwork.fun |
| Labels | JetBrains Mono 500 | Mono labels on satwork.fun |

The logo is the site's own 20x20 vector (rounded square and the S stroke) scaled up without changes.

## Editing

Open `source/satwork-banner-a.svg` or `-b.svg` in Figma (drag the file onto the canvas), Illustrator or Inkscape. Text stays editable as long as Inter and JetBrains Mono are installed. Both are free in `fonts/` and on Google Fonts. Each SVG also embeds a subset of both fonts, so it renders correctly in any browser without installing anything.

Layers: `background`, `artwork` and `type`. In A, `type` holds `icon`, `wordmark`, `line` and `meta`. In B it holds `headline-1`, `headline-2`, `icon`, `wordmark` and `meta`. The artwork is a PNG at 3000 x 1000 with 4 px per cell, so it stays sharp at 2x. To recolour or swap it, replace the layer with `source/*-artwork.png` or a new run of `art/dither.py`.

## Rebuild

```sh
python3 build_banners.py          # dithers the artwork and writes source/*.svg (numpy, Pillow, fonttools, brotli)
node render.cjs                   # PNGs at 1x and 2x with headless Chromium (Playwright)
python3 make_exports.py           # 600x200 copies and preview/review-sheet.png
```

Layout values live in `build_banners.py`. Each banner function names its sizes and positions at the top, and the artwork placement and tone settings are in its `artwork(...)` call.

## License

Made for SATWORK bounty SW-1001. On acceptance the design is SATWORK's to use, modify and publish. The sculpture photographs are public domain (CC0) from The Metropolitan Museum of Art. Inter and JetBrains Mono are under the SIL Open Font License 1.1 (see `fonts/OFL-*.txt`).
