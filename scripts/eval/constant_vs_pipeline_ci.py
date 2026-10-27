#!/usr/bin/env python
"""Constant-minus-pipeline paired cluster bootstrap on the three caries cohorts (main.tex Table cohorts).

The manuscript's central comparison -- image-blind eight-molar constant vs the gate-based pipeline,
tooth-level lesion agreement -- quoted three paired intervals (DENTEX +4.6, Ningxia -0.9,
CariesXrays +25.2) that were computed ad hoc and never saved: RESULTS_LOG records 5,000 resamples
for the first two and nothing for the third. This script regenerates all three from the per-image
records the three eval scripts already saved, with the project's standard bootstrap, and writes
them to one artefact so the claim is traceable.

Reuses `paired_bootstrap` / `cluster_bootstrap` / `ratio` from `bootstrap_ci.py` -- the same
10,000-resample, seed-42, resample-IMAGES-not-teeth cluster bootstrap as every other headline
interval. Per-image key names differ by producer (`lesion_localization.py` writes
`n_lesions`/`n_matched`, `ningxia_external.py` `n_lesions`/`n_covered`, `cariesxrays_external.py`
`lesions`/`covered`); they are normalised here, as in `lever_b_bootstrap.py`.

Sources are the cohorts as Table cohorts reports them: DENTEX 148 lesion-bearing images of the
164 leak-free set; Ningxia caries, 337 images across four hospitals; CariesXrays, the seed-42
random 1,500-image draw (NOT Lever B's 1,200-image held-out split).

Usage:
    python scripts/eval/constant_vs_pipeline_ci.py
"""

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "eval"))
from bootstrap_ci import cluster_bootstrap, paired_bootstrap, ratio  # noqa: E402

DEF_OUT = REPO_ROOT / "outputs" / "constant_vs_pipeline_ci" / "constant_vs_pipeline_ci.json"

# cohort -> {arm: (json path, per_image lesion-count key, per_image matched-count key)}
SOURCES = {
    "dentex": {
        "pipeline": (REPO_ROOT / "outputs/lesion_loc_pipeline/lesion_localization.json",
                     "n_lesions", "n_matched"),
        "constant-molars": (REPO_ROOT / "outputs/lesion_loc_constant-molars/lesion_localization.json",
                            "n_lesions", "n_matched"),
    },
    "ningxia": {
        "pipeline": (REPO_ROOT / "outputs/ningxia_pipeline/ningxia_external.json",
                     "n_lesions", "n_covered"),
        "constant-molars": (REPO_ROOT / "outputs/ningxia_constant-molars/ningxia_external.json",
                            "n_lesions", "n_covered"),
    },
    "cariesxrays": {
        "pipeline": (REPO_ROOT / "outputs/cariesxrays_external_rand/cariesxrays_external_pipeline.json",
                     "lesions", "covered"),
        "constant-molars": (REPO_ROOT / "outputs/cariesxrays_external_rand/cariesxrays_external_constant-molars.json",
                            "lesions", "covered"),
    },
}


def load_normalised(path, lkey, mkey):
    """per_image rows -> {image_id: {n_lesions, n_matched}}. Ningxia filenames repeat across
    hospitals (test1/1.png, test2/1.png), so the id is (category, split, image) where present."""
    rows = json.loads(Path(path).read_text(encoding="utf-8"))["per_image"]
    out = {}
    for r in rows:
        img_id = "/".join(str(r[k]) for k in ("category", "split", "image") if k in r)
        assert img_id not in out, f"duplicate image id {img_id} in {path}"
        out[img_id] = {"n_lesions": r[lkey], "n_matched": r[mkey]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", type=Path, default=DEF_OUT)
    args = ap.parse_args()

    import numpy as np
    stat = ratio("n_matched", "n_lesions")
    results = {"n_boot": args.n_boot, "seed": args.seed,
               "method": "paired cluster bootstrap over IMAGES (percentile 95% CI), reused from "
                         "bootstrap_ci.py; delta = constant-molars minus pipeline",
               "metric": "tooth-level lesion agreement (lesions matched / lesions)",
               "cohorts": {}}

    for cohort, arms in SOURCES.items():
        pipe = load_normalised(*arms["pipeline"])
        const = load_normalised(*arms["constant-molars"])
        assert pipe.keys() == const.keys(), f"{cohort}: arms scored different images"
        ids = sorted(pipe)
        for i in ids:
            assert pipe[i]["n_lesions"] == const[i]["n_lesions"], f"{cohort}/{i}: lesion counts differ"
        a = [pipe[i] for i in ids]
        b = [const[i] for i in ids]

        rng = np.random.default_rng(args.seed)
        point, lo, hi, frac_le0 = paired_bootstrap(a, b, stat, args.n_boot, rng)
        arm_res = {}
        for name, payload in (("pipeline", a), ("constant-molars", b)):
            p, clo, chi, _ = cluster_bootstrap(payload, stat, args.n_boot, np.random.default_rng(args.seed))
            arm_res[name] = {"lesion_agreement": round(p, 4), "ci95": [round(clo, 4), round(chi, 4)]}
        results["cohorts"][cohort] = {
            "n_images": len(ids),
            "n_lesions": sum(x["n_lesions"] for x in a),
            "sources": {k: str(v[0].relative_to(REPO_ROOT)).replace("\\", "/") for k, v in arms.items()},
            "arms": arm_res,
            "constant_minus_pipeline": {"delta_pp": round(100 * point, 2),
                                        "ci95_pp": [round(100 * lo, 2), round(100 * hi, 2)],
                                        "excludes_zero": bool(lo > 0 or hi < 0),
                                        "frac_resamples_le_0": round(frac_le0, 4)},
        }
        d = results["cohorts"][cohort]["constant_minus_pipeline"]
        print(f"{cohort:12s} n_img={len(ids):5d}  pipeline {arm_res['pipeline']['lesion_agreement']:.4f}  "
              f"constant {arm_res['constant-molars']['lesion_agreement']:.4f}  "
              f"delta {d['delta_pp']:+.2f} pp [{d['ci95_pp'][0]:+.2f}, {d['ci95_pp'][1]:+.2f}]")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
    print(f"\nwrote {args.out}")


if __name__ == "__main__":
    main()
