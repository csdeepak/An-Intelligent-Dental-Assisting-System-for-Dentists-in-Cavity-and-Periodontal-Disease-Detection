"""Post-hoc, descriptive analyses of the BRAR Target-B test rows (6 Dec 2026). NOT pre-registered.

Reads only the frozen outputs/brar_bone_loss/test_rows.json (no image, no model); writes
outputs/brar_bone_loss/posthoc_2026-12-06.json and refuses to overwrite it. Nothing here enters
the registered rule; it answers "in what sense does the ratio estimate separate bone loss?"

    python -I scripts/brar/posthoc_brar_bands.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, rankdata
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
from train_brar_bone_loss import (N_BOOT, OUT, SEED, band, cluster_bootstrap,  # noqa: E402
                                  level_of)

ROWS = OUT / "test_rows.json"
DEST = OUT / "posthoc_2026-12-06.json"
ARMS = ("pred_42", "pred_age_sex")


def confusion(truth, pred, labels):
    m = np.zeros((len(labels), len(labels)), int)
    for t, p in zip(truth, pred):
        m[labels.index(t), labels.index(p)] += 1
    return m


def mcnemar(a_right, b_right):
    """Exact McNemar: patients only arm a gets right vs only arm b."""
    n01, n10 = int((a_right & ~b_right).sum()), int((~a_right & b_right).sum())
    return {"only_first": n01, "only_second": n10, "exact_p": round(binomtest(n01, n01 + n10).pvalue, 4)}


def main():
    if DEST.exists():
        sys.exit(f"{DEST} exists; refusing to overwrite")
    rows = json.loads(ROWS.read_text())["rows"]
    g = lambda k: np.array([r[k] for r in rows], float)
    y, age, height, lv = g("y"), g("age"), g("image_height"), g("level").astype(int)
    out = {"note": "post hoc, descriptive, not pre-registered; source " + ROWS.name, "patients": len(rows)}

    # The age arm is a monotone function of age, so its partial Spearman given age is undefined.
    ra = rankdata(age)
    rp = rankdata(g("pred_age"))
    resid = rp - np.polyval(np.polyfit(ra, rp, 1), ra)
    out["age_arm_rank_residual_max"] = float(np.abs(resid).max())

    yb = np.array([band(v) for v in y])
    assert tuple(np.bincount(yb)) == (39, 81, 77), "test bands differ from the registered split"
    bands, levels = {}, {}
    for arm in ARMS:
        p = g(arm)
        pb = np.array([band(v) for v in p])
        pl = level_of(p * 100 / age)
        bands[arm] = {"confusion_rows_truth": confusion(yb, pb, [0, 1, 2]).tolist(),
                      "correct": int((pb == yb).sum()),
                      "mae_by_band": [round(float(np.abs(p - y)[yb == k].mean()), 4) for k in range(3)],
                      "bias_by_band": [round(float((p - y)[yb == k].mean()), 4) for k in range(3)]}
        levels[arm] = {"confusion_rows_truth": confusion(lv, pl, [1, 2, 3]).tolist(),
                       "correct": int((pl == lv).sum())}
        out.setdefault("auc", {})[arm] = {
            "advanced_gt_0.33": round(roc_auc_score(y > 0.33, p), 4),
            "any_ge_0.15": round(roc_auc_score(y >= 0.15, p), 4)}
    out["bands"], out["derived_level"] = bands, levels

    p42, pas = g("pred_42"), g("pred_age_sex")
    out["band_mcnemar_seed42_vs_age_sex"] = mcnemar(
        np.array([band(v) for v in p42]) == yb, np.array([band(v) for v in pas]) == yb)
    out["level_mcnemar_seed42_vs_majority_level2"] = mcnemar(level_of(p42 * 100 / age) == lv, lv == 2)

    clusters = [(y[i], p42[i], pas[i]) for i in range(len(y))]
    for name, thr in (("advanced_gt_0.33", lambda v: v > 0.33), ("any_ge_0.15", lambda v: v >= 0.15)):
        def diff(cs, thr=thr):
            t = np.array([thr(c[0]) for c in cs])
            if t.all() or not t.any():
                return None
            return (roc_auc_score(t, [c[1] for c in cs]) - roc_auc_score(t, [c[2] for c in cs]))
        pt, lo, hi, n = cluster_bootstrap(clusters, diff, N_BOOT, np.random.default_rng(SEED))
        out.setdefault("auc_difference_seed42_minus_age_sex", {})[name] = {
            "point": round(pt, 4), "ci95": [round(lo, 4), round(hi, 4)], "valid_resamples": n}

    zero = y == 0
    out["label_zero"] = {"patients": int(zero.sum()), "mean_pred_seed42": round(float(p42[zero].mean()), 4),
                         "min_pred_seed42": round(float(p42[zero].min()), 4)}
    out["by_image_height"] = {str(int(h)): {"patients": int((height == h).sum()),
                                            "advanced_gt_0.33": int((y[height == h] > 0.33).sum()),
                                            "label_mean": round(float(y[height == h].mean()), 4),
                                            "label_sd": round(float(y[height == h].std()), 4)}
                              for h in sorted(set(height))}
    DEST.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
