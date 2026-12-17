"""Figure 1 of the six-page paper: each system minus the placed constant at the four Ningxia sites, pooled, and as a random-effects
mean. Reads saved results only. Run from the repo root after derive_conecct.py; writes research_paper/figures/R14_ningxia_sites.pdf."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
s = load("outputs/stage1_switch/stage1_switch_results.json")["F_ningxia_caries_lesion_agreement"]
pooled = load("research_paper/conecct/derived_2026-12-14.json")["ningxia_random_effects_minus_constant"]
SYS = (("classifier", "pipeline", "#E69F00", "s", -0.15, "crop classifier"), ("detector", "lesion-detector", "#0072B2", "o", 0.15, "lesion detector"))
rows = ["test1", "test2", "test3", "test4", "pooled"]
LIM = 60

plt.rcParams.update({"font.size": 7, "font.family": "DejaVu Sans", "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(3.45, 2.05))
for name, arm, colour, mark, dy, label in SYS:
    for y, r in enumerate(rows):
        d = s[r]["deltas"][f"arm3c: {arm}_minus_constant-molars"]
        ax.plot(d["ci95_pp"], [y + dy] * 2, color=colour, lw=1.3)
        ax.plot(d["delta_pp"], y + dy, mark, color=colour, ms=4, label=label if y == 0 else None)
    p, y = pooled[name], 5.2 + 0.8 * (name == "detector")
    lo, hi = p["prediction_interval"]
    ax.plot([max(lo, -LIM), min(hi, LIM)], [y, y], ":", color=colour, lw=1)
    ax.plot(p["ci95"], [y, y], color=colour, lw=2)
    ax.plot(p["mean_points"], y, "D", color=colour, mfc="white", ms=4.5)
arms = s["test1"]["arms"]["arm3c"]
ax.set_yticks([0, 1, 2, 3, 4, 5.2, 6.0])
ax.set_yticklabels([f"{r} ({s[r]['n_images']} images)" for r in rows[:4]] + ["all four, pooled"] +
                   [f"mean site, {n} ($I^2$ = {pooled[k]['i2_percent']:.0f}%)" for k, n in (("classifier", "classifier"), ("detector", "detector"))])
ax.axvline(0, color="black", lw=0.8); ax.axhline(4.6, color="0.8", lw=0.6)
ax.set_xlim(-LIM, LIM); ax.set_ylim(6.45, -0.5)
ax.set_xlabel("lesion agreement, system minus placed constant (points)")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="upper left", bbox_to_anchor=(-0.02, 1.16), ncol=2, frameon=False, handletextpad=0.3, columnspacing=1)
fig.savefig("research_paper/figures/R14_ningxia_sites.pdf", bbox_inches="tight", pad_inches=0.02)
