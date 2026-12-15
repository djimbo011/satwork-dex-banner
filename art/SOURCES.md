# Artwork sources

Both sculptures come from The Metropolitan Museum of Art's Open Access program. The Met releases these images as public domain under Creative Commons Zero (CC0), so they can be used, changed and published without permission or fees.

| Used in | Object | Date | Accession | Credit line | Object page | Image |
| --- | --- | --- | --- | --- | --- | --- |
| Variation A | Marble statue of Hermes (head, side view) | 1st or 2nd century CE | 56.234.15 | Gift of The Hearst Foundation, 1956 | https://www.metmuseum.org/art/collection/search/254925 | DP253647 |
| Variation B | Marble left hand holding a scroll | 1st or 2nd century CE | 21.88.10 | Rogers Fund, 1921 | https://www.metmuseum.org/art/collection/search/251036 | DP231306 |

## How the artwork was made

1. The original photographs were downloaded from the Met collection API (`isPublicDomain: true`).
2. The background was removed with Adobe Photoshop's subject cutout. The results are in `cutouts/`, trimmed and scaled to 1000 px on the long side.
3. `dither.py` places each cutout on a grid of 750 x 250 cells (the banner at 2 px per cell) and decides cell by cell whether it gets ink. It uses an 8x8 Bayer threshold, after a light local-contrast boost and a gamma curve, so the result is one ink colour with no tints or gradients.
4. `build_banners.py` runs step 3 for both banners and embeds the ink layer in the SVG at 4 px per cell (3000 x 1000), so it stays sharp at 2x.

To try other settings, run the tool by hand, for example:

```sh
python3 art/dither.py art/cutouts/hermes.png out/hermes --left 548 --top 20 --height 304 --gamma 1.2 --detail 1.6
```
