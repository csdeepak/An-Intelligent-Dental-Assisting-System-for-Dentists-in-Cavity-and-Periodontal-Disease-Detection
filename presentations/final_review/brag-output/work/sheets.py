#!/usr/bin/env python
"""Contact sheets (2 x 2, half size) from a stills folder: python work/sheets.py <dir>"""
import sys
from pathlib import Path
from PIL import Image
d = Path(sys.argv[1]); fs = sorted(d.glob("t*.png"))
for g in range(0, len(fs), 4):
    sh = Image.new("RGB", (1930, 1090), "black")
    for i, f in enumerate(fs[g:g + 4]):
        sh.paste(Image.open(f).resize((960, 540), Image.LANCZOS), ((i % 2) * 970, (i // 2) * 550))
    sh.save(d / f"sheet{g // 4 + 1:02d}.jpg", quality=88)
print(len(fs), "stills")
