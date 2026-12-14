"""Split two three-panel Phase 2 charts into their panels, so the report can print each panel larger
(coordinator's corrections, Dec 2026: text in figures readable when printed).

The Phase 2 images are rasters, so their text can only be made larger by printing them larger. Each
of these is three charts side by side under one super-title; printed whole at text width, the axis text
comes out at about 5 pt. Cut at the blank columns between the charts, each chart can be printed at half
the text width, about twice its former size. Nothing is redrawn: each output file is a crop of the
original, and the super-title moves into the report's caption.

    python -I tools/split_panels.py      (run from report/phase3; writes figures/phase2/*_{a,b,c}.*)
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1] / "figures" / "phase2"
FILES = ["p2_4_02_overlap_distribution.jpg", "p2_6_01_boneloss_training.jpg"]
TITLE_ROWS = 29          # the super-title (rows 0-18) and the blank band under it end by row 29


def blank_runs(mask, min_len):
    runs, start = [], None
    for i, v in enumerate(list(mask) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= min_len:
                runs.append((start, i))
            start = None
    return runs


def main():
    for name in FILES:
        img = Image.open(HERE / name)
        ink = np.asarray(img.convert("L")) < 200
        body = ink[TITLE_ROWS:]
        runs = blank_runs(body.mean(0) < 0.002, 10)
        w = ink.shape[1]
        # the widest blank band in each of the two regions where the charts meet
        gaps = [max((g for g in runs if lo * w < (g[0] + g[1]) / 2 < hi * w), key=lambda g: g[1] - g[0])
                for lo, hi in ((0.2, 0.5), (0.5, 0.8))]
        cuts = [0] + [(a + b) // 2 for a, b in gaps] + [w]
        for k, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
            out = HERE / f"{Path(name).stem}_{'abc'[k]}{Path(name).suffix}"
            img.crop((x0, TITLE_ROWS, x1, ink.shape[0])).save(out, quality=95)
            print(out.name, (x0, x1))


if __name__ == "__main__":
    main()
