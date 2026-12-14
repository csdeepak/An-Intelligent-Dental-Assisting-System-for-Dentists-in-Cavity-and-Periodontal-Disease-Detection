#!/usr/bin/env python
"""
Report-sized versions of the paper's figures R01-R08 (Phase 3 report, coordinator's corrections of
Dec 2026: "increase the font size so that all text in the figures is readable when printed"; "arrange
Figure 10.6 in two rows and enlarge it").

The paper draws these figures for an IEEE page, 7.16 in wide, with 3.6-6.8 pt text. Placed in the
report they printed at 3-6 pt. This script draws the SAME figures with the SAME code and the SAME saved
data: it imports `scripts/figures/make_draft_figures.py` and `scripts/figures/make_opg_figures.py`, runs
their figure functions (with every assertion they make against the saved evaluation files), and changes
only the canvas size, the panel arrangement and the type size. Nothing is recomputed differently.

Type rule: every text prints at no less than FLOOR pt (labels drawn on a radiograph: FLOOR_IMG pt; panel
titles: FLOOR_TITLE pt); text that already printed larger keeps its printed size. Each figure is drawn
at the width the report places it, so the PDF prints at 100 %.

  R01  Fig. 1.1   5.75 in (0.86 textwidth)
  R02  Fig. 7.3   0.69 textwidth, one panel per row, two parts for a two-page figure
  R03  Fig. 10.14 full width
  R04  Fig. 10.4  2 x 2 instead of 1 x 4
  R05  Fig. 8.x   0.94 textwidth, taller
  R06  Fig. 7.2   landscape page (sidewaysfigure)
  R07  Fig. 10.11 0.69 textwidth
  R08  Fig. 10.6  2 x 2 instead of 1 x 4, full width

Output: report/phase3/figures/report/. R01-R03 show DENTEX pixels and are not committed
(report/phase3/.gitignore); the report falls back to the paper's version when they are absent.

    py -3.13 report/phase3/tools/make_report_figures.py            # all
    py -3.13 report/phase3/tools/make_report_figures.py R05 R08    # some
"""

import sys
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
OUTR = HERE.parents[1] / "figures" / "report"
sys.path.insert(0, str(REPO / "scripts" / "figures"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.text import Text  # noqa: E402
from matplotlib.transforms import Bbox  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})

import make_draft_figures as mdf  # noqa: E402
import make_opg_figures as mof  # noqa: E402

TEXTWIDTH = 6.693   # 17.0 cm
TEXTHEIGHT = 9.04   # 257 mm - head (48 pt) - foot (28 pt): the long side of a landscape figure page
FLOOR, FLOOR_IMG, FLOOR_TITLE = 8.0, 7.0, 9.0


def lift(fig, scale_old, floor=FLOOR, floor_img=FLOOR_IMG, floor_title=FLOOR_TITLE):
    """Resize every text so that it prints at >= its floor; `scale_old` is the print scale the paper
    version had in the report (its printed size / its drawn size). The new canvas prints at 100 %."""
    fig.canvas.draw()                                   # creates the tick labels
    titles = set()
    for ax in fig.axes:
        titles |= {ax.title, ax._left_title, ax._right_title}
    for t in fig.findobj(Text):
        if not t.get_text().strip():
            continue
        printed = t.get_fontsize() * scale_old
        ax = t.axes
        if t in titles:
            fl = floor_title
        elif ax is not None and ax.images and t.get_bbox_patch() is not None:
            fl = floor_img                              # a label drawn on the radiograph
        else:
            fl = floor
        t.set_fontsize(max(printed, fl))


@contextmanager
def drawn(name, figsize, scale_old, grid=None, back=None, finish=None, remap=None, **floors):
    """Run one of the paper's figure functions with the canvas, grid and type replaced. `remap`
    replaces Figure.add_gridspec: it receives the original method and returns the stand-in."""
    orig_sub, orig_fig, orig_save = plt.subplots, plt.figure, Figure.savefig
    orig_gs = Figure.add_gridspec

    def subplots(*a, **k):
        k["figsize"] = figsize
        if grid:
            k.pop("gridspec_kw", None)
            fig, axs = orig_sub(*grid, **k)
            return fig, np.asarray(axs).reshape(back)
        return orig_sub(*a, **k)

    def figure(*a, **k):
        k["figsize"] = figsize
        return orig_fig(*a, **k)

    def savefig(self, *a, **k):
        lift(self, scale_old, **floors)
        if finish:
            finish(self, name, orig_save)
        else:
            orig_save(self, OUTR / name)
        print("wrote", name)

    plt.subplots, plt.figure, Figure.savefig = subplots, figure, savefig
    if remap:
        Figure.add_gridspec = remap(orig_gs)
    try:
        yield
    finally:
        plt.subplots, plt.figure, Figure.savefig = orig_sub, orig_fig, orig_save
        Figure.add_gridspec = orig_gs
        plt.close("all")


def constrained(pad=0.04):
    def f(fig, name, save):
        fig.set_layout_engine("constrained", h_pad=pad, w_pad=pad)
        save(fig, OUTR / name)
    return f


def legend_items(fig):
    old = fig.legends[0]
    items = (old.legend_handles, [t.get_text() for t in old.get_texts()])
    old.remove()
    return items


def aspect(ax):
    (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
    return abs(y1 - y0) / abs(x1 - x0)


# ---------------------------------------------------------------- finishing layouts
def stagger(ax, h):
    """Panel (b) prints one confidence per tooth at each box's top-left corner; at a legible size,
    neighbours collide. Every second label in each arch moves one line down, inside its own box.
    The values and the boxes are unchanged."""
    labels = [t for t in ax.texts if t.get_bbox_patch() is not None]
    if not labels:
        return
    y0, y1 = ax.get_ylim()
    per_inch = abs(y0 - y1) / h
    mid = sorted(t.get_position()[1] for t in labels)[len(labels) // 2]
    for arch in ([t for t in labels if t.get_position()[1] < mid],
                 [t for t in labels if t.get_position()[1] >= mid]):
        for i, t in enumerate(sorted(arch, key=lambda t: t.get_position()[0])):
            if i % 2:
                x, y = t.get_position()
                t.set_position((x, y + 1.25 * t.get_fontsize() / 72 * per_inch))


def finish_r02(fig, name, save):
    """One panel per row, saved as two PDFs for a two-page figure: (a)-(c), which carries the full
    caption, and (d)-(f) under the legend (its colours belong to (d)-(f); (b)-(c) are tooth boxes)."""
    axs = fig.axes[:6]
    handles, labels = legend_items(fig)
    W = fig.get_figwidth()
    T, L = 0.27, 0.62
    hs = [W * aspect(a) for a in axs]
    part1, part2 = sum(T + h for h in hs[:3]), L + sum(T + h for h in hs[3:])
    H = part1 + part2
    fig.set_size_inches(W, H)
    y = H
    for i, (ax, h) in enumerate(zip(axs, hs)):
        if i == 3:
            fig.legend(handles, labels, loc="center", ncol=2, frameon=False, fontsize=FLOOR,
                       bbox_to_anchor=(0.5, (y - L / 2) / H), handlelength=2.0)
            y -= L
        y -= T + h
        ax.set_position([0, y / H, 1, h / H])
    stagger(axs[1], h=hs[1])
    stem = name[:-4]
    # Each half hides the other half's panels, so neither PDF embeds pixels it does not show.
    for part, keep, box in ((1, 0, Bbox.from_extents(0, H - part1, W, H)),
                            (2, 1, Bbox.from_extents(0, 0, W, part2))):
        for i, ax in enumerate(axs):
            ax.set_visible(i // 3 == keep)
        save(fig, OUTR / f"{stem}_part{part}.pdf", dpi=300, bbox_inches=box)


def finish_r03(fig, name, save):
    """Three rows of two panels, titles above, legend below; full text width."""
    axs = fig.axes[:6]
    handles, labels = legend_items(fig)
    W = fig.get_figwidth()
    T, L, G = 0.30, 0.48, 0.06
    pw = (W - G) / 2
    hs = [pw * aspect(axs[2 * r]) for r in range(3)]
    H = L + sum(T + h for h in hs)
    fig.set_size_inches(W, H)
    y = H
    for r, h in enumerate(hs):
        y -= T + h
        axs[2 * r].set_position([0, y / H, pw / W, h / H])
        axs[2 * r + 1].set_position([(pw + G) / W, y / H, pw / W, h / H])
    fig.legend(handles, labels, loc="center", ncol=2, frameon=False, fontsize=FLOOR,
               bbox_to_anchor=(0.5, (L / 2) / H), handlelength=2.0)
    save(fig, OUTR / name, dpi=300)


def remap_r05(orig):
    """The paper's R05 grid is 2 x 2: arches in column 0, the top-k curve across column 1. Here the
    arches and the curve are stacked, each at full width."""
    class Stacked:
        def __init__(self, gs):
            self.gs = gs

        def __getitem__(self, key):
            row, col = key
            return self.gs[row, 0] if col == 0 else self.gs[2, 0]

    def add_gridspec(fig, *a, **k):
        return Stacked(orig(fig, 3, 1, height_ratios=[1, 1, 1.35]))
    return add_gridspec


def finish_r05(fig, name, save):
    upper = fig.axes[0]
    for ax in fig.axes[:2]:
        ax.set_ylim(0, 0.78)
    leg = upper.get_legend()
    leg.set_loc("upper right")
    leg.set_bbox_to_anchor((1.0, 1.0), transform=upper.transAxes)
    fig.set_layout_engine("constrained", h_pad=0.06, w_pad=0.04)
    save(fig, OUTR / name)


def finish_r07(fig, name, save):
    handles, labels = legend_items(fig)
    fig.legend(handles, labels, loc="outside lower center", ncol=1, frameon=False, fontsize=FLOOR)
    fig.set_layout_engine("constrained", h_pad=0.04, w_pad=0.04)
    save(fig, OUTR / name)


def finish_r06(refs):
    """The paper's architecture figure points at the paper's own Fig. 4 and Sec. IV; the report's
    are passed in from the report build (main.aux), so the figure names the report's numbers."""
    def f(fig, name, save):
        for t in fig.findobj(Text):
            s = t.get_text()
            for old, new in refs.items():
                s = s.replace(old, new)
            t.set_text(s)
        save(fig, OUTR / name)
    return f


def report_refs():
    """Figure and section numbers of the report, read from its last build."""
    import re
    aux = (HERE.parents[1] / "build" / "main.aux").read_text(encoding="utf-8", errors="replace")
    num = {k: v for k, v in re.findall(r"newlabel\{([^}]+)\}\{\{([^}]*)\}", aux)}
    return {"Fig. 4:": f"Fig. {num['fig:walkthrough']}:", "(Fig. 4f)": f"(Fig. {num['fig:walkthrough']}f)",
            "(Sec. IV)": f"(Sec. {num['sec:lld-report']})"}


def finish_r01(fig, name, save):
    fig.subplots_adjust(left=0.005, right=0.995, top=0.995, bottom=0.10)
    save(fig, OUTR / name, dpi=300)


def finish_r08(fig, name, save):
    """Panel (a)'s log axis: plain tick labels (1, 10, 100, 1,000) instead of powers of ten, whose
    superscripts would print at 6 pt."""
    from matplotlib.ticker import FuncFormatter
    fig.axes[0].xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    fig.set_layout_engine("constrained", h_pad=0.06, w_pad=0.06)
    save(fig, OUTR / name)


def finish_r04(fig, name, save):
    leg = fig.legends[0]
    leg.set_ncols(3)
    fig.tight_layout(pad=0.4, h_pad=1.0, w_pad=1.0, rect=(0, 0.10, 1, 1))
    save(fig, OUTR / name)


# ---------------------------------------------------------------- the figures
def opg_figures(which):
    from run_inference import load_models
    picks = mof.pick_images()
    models, device, paths = load_models()
    done = {}
    for key, p in picks.items():
        img, rep, raw = mof.run(models, device, paths, p["image"])
        flagged = sum(t["caries"]["finding"] != "no_caries" for t in rep["teeth"])
        assert flagged == p["n_predicted_positive"], (p["image"], flagged)
        exp = mof.expert_caries(p["image"])
        assert len(exp) == p["n_lesions"], p["image"]
        done[key] = (img, rep, raw, exp, p)
    if "R01" in which:
        img, rep, raw, exp, p = done["full"]
        w = 0.86 * TEXTWIDTH
        with drawn("R01_opg_primer.pdf", (w, w * 1.95 / 3.5), w / 3.5, finish=finish_r01):
            mof.fig_primer(img, rep, exp, None)
    if "R02" in which:
        img, rep, raw, exp, p = done["walk"]
        w = 0.69 * TEXTWIDTH
        with drawn("R02_walkthrough.pdf", (w, 12.0), 0.94 * TEXTWIDTH / 7.16, grid=(6, 1),
                   back=(3, 2), finish=finish_r02, floor_img=6.5):
            mof.fig_walkthrough(img, rep, raw, exp, None)
    if "R03" in which:
        cases = [("(a)",) + done["full"], ("(b)",) + done["walk"], ("(c)",) + done["none"]]
        with drawn("R03_outcomes.pdf", (TEXTWIDTH, 6.0), 0.86 * TEXTWIDTH / 7.16, finish=finish_r03,
                   floor_title=8.0):
            mof.fig_outcomes(cases, None)


def main(argv):
    which = set(argv) or {f"R0{i}" for i in range(1, 9)}
    OUTR.mkdir(parents=True, exist_ok=True)
    if which & {"R01", "R02", "R03"}:
        opg_figures(which)
    if "R04" in which:
        with drawn("R04_training.pdf", (TEXTWIDTH, 5.0), TEXTWIDTH / 7.16, grid=(2, 2), back=(4,),
                   finish=finish_r04):
            mof.fig_training(None)
    if "R05" in which:
        w = 0.94 * TEXTWIDTH
        with drawn("R05_positional_prior.pdf", (w, 6.4), w / 7.16, finish=finish_r05,
                   remap=remap_r05):
            mdf.fig_prior(plt)
    if "R06" in which:
        with drawn("R06_architecture.pdf", (TEXTHEIGHT - 0.05, 4.1), TEXTWIDTH / 7.16, floor=8.0,
                   finish=finish_r06(report_refs())):
            mdf.fig_architecture(plt)
    if "R07" in which:
        w = 0.69 * TEXTWIDTH
        with drawn("R07_paired_differences.pdf", (w, 5.1), 0.62 * TEXTWIDTH / 3.45,
                   finish=finish_r07):
            mdf.fig_forest(plt)
    if "R08" in which:
        with drawn("R08_numbering_reliability.pdf", (TEXTWIDTH, 5.6), TEXTWIDTH / 7.16, grid=(2, 2),
                   back=(4,), finish=finish_r08, floor=8.5, floor_title=9.5):
            mdf.fig_reliability(plt)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
