#!/usr/bin/env python3
"""Make the 600x200 copies and a review sheet from the rendered 3000x1000 masters."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
PNG = ROOT / "png"
names = ["satwork-banner-a", "satwork-banner-b"]

for name in names:
    master = Image.open(PNG / f"{name}-3000x1000.png").convert("RGB")
    master.resize((600, 200), Image.LANCZOS).save(PNG / f"{name}-600x200.png", optimize=True)

# Review sheet: full size view, the 600x200 copy and a 360 px wide copy
# (roughly the width of the token info column on dexscreener.com).
font = ImageFont.truetype(str(ROOT / "fonts" / "JetBrainsMono-var.ttf"), 22)
sheet = Image.new("RGB", (1580, 1640), "#141414")
d = ImageDraw.Draw(sheet)
y = 30
for name in names:
    d.text((40, y), f"{name}  1500x500", fill="#938F8A", font=font)
    y += 36
    sheet.paste(Image.open(PNG / f"{name}-1500x500.png").convert("RGB"), (40, y))
    y += 520
    small = Image.open(PNG / f"{name}-600x200.png").convert("RGB")
    tiny = Image.open(PNG / f"{name}-3000x1000.png").convert("RGB").resize((360, 120), Image.LANCZOS)
    d.text((40, y - 10), "600x200", fill="#938F8A", font=font)
    d.text((700, y - 10), "360x120", fill="#938F8A", font=font)
    sheet.paste(small, (40, y + 24))
    sheet.paste(tiny, (700, y + 24))
    y += 250
sheet.save(ROOT / "preview" / "review-sheet.png")
print("ok")
