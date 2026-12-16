"""Three figures the six-page paper needs and no saved file holds, recomputed from saved predictions. Post hoc; no model runs.
Writes research_paper/conecct/derived_2026-12-14.json. Run from the repo root.
 1. precision on first and second molars only (the constant names no third molar, the two systems do)
 2. the interval of "classifier minus constant" on F1 under the previous tooth detector, on the same machine as the paper
 3. the interval of "estimate minus age-and-sex" MAE for BRAR patients between 15% and 33% loss
Added after the review panel (round v003_1), also post hoc:
 4. lesion agreement at equal flag volume, and lesions found per flagged tooth, for each pair of systems and cohort
 6. the share of carious teeth on the constant's list, and by tooth type
 7. checks asked for by the second review: equal volume by site and for the single-corpus detector, and CariesXrays without repeats
 5. the random-effects figures of the classifier's lead across the four Ningxia sites, as the paper gives for the detector
Gates: published counts, the paper's +4.27 [+1.58, +7.05], the saved band errors, every pooled difference of Table 3 and the
detector's published random-effects figures must reproduce, or it stops."""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np

S1 = Path("outputs/stage1_switch")
M = {"16", "17", "26", "27", "36", "37", "46", "47"}
N_BOOT, SEED = 10_000, 42
load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
preds = lambda p: {k: set(map(str, v)) for k, v in load(p)["predictions"].items()}

gt = defaultdict(set)
for row in load(S1 / "B_dentex_arm3c/stage2_rows_head.json"):
    if any("çürük" in f for f in row["findings"]):      # caries and deep caries
        gt[row["image"]].add(str(row["gt_fdi"]))
clf_prev = preds(S1 / "D_fdiset_gate_m11/arm_pipeline.json")
clf = preds(S1 / "D_fdiset_gate_arm3c/arm_pipeline.json")
det = preds(S1 / "D_fdiset_lesion-detector_arm3c/arm_pipeline_lesion_detector.json")
found = load("research_paper/audit_runs/dentex_rerun_windows_2026-11-23.json")["detected"]
S = sorted(clf)
assert len(S) == 164 and sum(len(gt[s]) for s in S) == 477
const, const_det = {s: M for s in S}, {s: M & set(found[s]) for s in S}

def counts(p):
    return np.array([(len(gt[s] & p[s]), len(p[s]), len(gt[s])) for s in S])
def f1(a):
    return 2 * a[..., 0].sum(-1) / (a[..., 1].sum(-1) + a[..., 2].sum(-1))
idx = np.random.default_rng(SEED).integers(0, len(S), (N_BOOT, len(S)))
def diff(p, q):
    a, b = counts(p), counts(q)
    lo, hi = np.percentile(100 * (f1(a[idx]) - f1(b[idx])), [2.5, 97.5])
    return [round(float(x), 2) for x in (100 * (f1(a) - f1(b)), lo, hi)]
gate = diff(clf, const)
assert all(abs(x - y) <= 0.15 for x, y in zip(gate, (4.27, 1.58, 7.05))), gate

molars = {}
for name, p in (("crop classifier", clf), ("lesion detector", det), ("constant on detected molars", const_det)):
    hit, n = sum(len(gt[s] & p[s] & M) for s in S), sum(len(p[s] & M) for s in S)
    molars[name] = {"carious": hit, "flagged": n, "precision": round(hit / n, 4)}
assert molars["constant on detected molars"]["carious"] == 277 and molars["constant on detected molars"]["flagged"] == 1069

BRAR = load("outputs/brar_bone_loss/test_rows.json")["rows"]
y, est, prior = (np.array([r[k] for r in BRAR]) for k in ("y", "pred_42", "pred_age_sex"))
mid = (y >= 0.15) & (y <= 0.33)
assert (len(y), int(mid.sum()), int((y > 0.33).sum())) == (197, 81, 77)
e, q = np.abs(est - y)[mid], np.abs(prior - y)[mid]
assert (round(e.mean(), 3), round(q.mean(), 3)) == (0.084, 0.067)
j = np.random.default_rng(SEED).integers(0, len(e), (N_BOOT, len(e)))
lo, hi = np.percentile((e - q)[j].mean(1), [2.5, 97.5])

# 4. Saved runs hold counts per image, not which teeth were flagged, so the system with more flags is cut to the other's volume by
# dropping flags at random: its expected agreement is agreement x (fewer flags / more flags). Dropping at random is harsher than
# dropping the least confident (classifier) or the least carious (constant), so it understates whichever system is cut.
ARMS = {"classifier": "pipeline", "constant": "constant-molars", "detector": "lesion-detector"}
def per_image(cohort, arm):
    if cohort == "DENTEX":
        return {r["image"]: (r["n_matched"], r["n_lesions"], r["n_predicted_positive"]) for r in load(S1 / f"C_dentex_{arm}_arm3c/lesion_localization.json")["per_image"]}
    if cohort == "CariesXrays":
        return {r["image"]: (r["covered"], r["lesions"], r["flagged"]) for r in load(S1 / f"E_cariesxrays_{arm}_arm3c/cariesxrays_external_{arm}.json")["per_image"]}
    return {(r["split"], r["image"]): (r["n_covered"], r["n_lesions"], r["n_predicted_positive"])
            for r in load(S1 / f"F_ningxia_caries_{arm}_arm3c/ningxia_external.json")["per_image"]}
def compare(x, y):            # totals (hits, lesions, flags) on the last axis
    ax, ay, r = x[..., 0] / x[..., 1], y[..., 0] / y[..., 1], x[..., 2] / y[..., 2]
    return np.stack([100 * (ax - ay), 100 * (ax * np.minimum(1, 1 / r) - ay * np.minimum(1, r)), x[..., 0] / x[..., 2] - y[..., 0] / y[..., 2]])
PUBLISHED = {("DENTEX", "classifier", "constant"): 17.12, ("DENTEX", "detector", "constant"): -3.55, ("CariesXrays", "classifier", "constant"): -22.42,
             ("CariesXrays", "detector", "constant"): 15.38, ("Ningxia", "classifier", "constant"): 0.89, ("Ningxia", "detector", "constant"): 9.28}
volume = {}
for cohort in ("DENTEX", "CariesXrays", "Ningxia"):
    raw = {a: per_image(cohort, f) for a, f in ARMS.items()}
    keys = sorted(raw["constant"])
    assert all(sorted(v) == keys for v in raw.values())
    x = {a: np.array([v[k] for k in keys], float) for a, v in raw.items()}
    b = np.random.default_rng(SEED).integers(0, len(keys), (N_BOOT, len(keys)))
    boot = {a: np.concatenate([v[b[i:i + 500]].sum(1) for i in range(0, N_BOOT, 500)]) for a, v in x.items()}
    volume[cohort] = {"lesions_per_flag": {a: round(float(v[:, 0].sum() / v[:, 2].sum()), 3) for a, v in x.items()}}
    for m, n in (("classifier", "constant"), ("detector", "constant")):
        point, ci = compare(x[m].sum(0), x[n].sum(0)), np.percentile(compare(boot[m], boot[n]), [2.5, 97.5], axis=1).T
        assert abs(point[0] - PUBLISHED[cohort, m, n]) < 0.006, (cohort, m, n, point[0])
        volume[cohort][f"{m}_minus_{n}"] = {k: [round(float(v), d) for v in (point[i], *ci[i])] for i, (k, d) in
                                            enumerate((("agreement_points", 2), ("agreement_points_at_equal_volume", 2), ("lesions_per_flag", 3)))}

# 5. as scripts/eval/ningxia_random_effects.py: per-site SE = interval width / 3.92, DerSimonian-Laird, t(k-2) prediction interval
def pooled(arm):
    s = load(S1 / "stage1_switch_results.json")["F_ningxia_caries_lesion_agreement"]
    d = [s[f"test{i}"]["deltas"][f"arm3c: {arm}_minus_constant-molars"] for i in (1, 2, 3, 4)]
    y, se = np.array([v["delta_pp"] for v in d]), np.array([(v["ci95_pp"][1] - v["ci95_pp"][0]) / 3.92 for v in d])
    w = se ** -2.0; fixed = (w * y).sum() / w.sum(); q = (w * (y - fixed) ** 2).sum()
    tau2 = max(0.0, (q - 3) / (w.sum() - (w ** 2).sum() / w.sum())); v = 1 / (se ** 2 + tau2)
    mean, sd = (v * y).sum() / v.sum(), v.sum() ** -0.5; half = 4.302653 * (tau2 + sd ** 2) ** 0.5
    return {"mean_points": round(float(mean), 2), "ci95": [round(float(mean - 1.96 * sd), 2), round(float(mean + 1.96 * sd), 2)],
            "i2_percent": round(float(100 * max(0, (q - 3) / q)), 1), "prediction_interval": [round(float(mean - half), 2), round(float(mean + half), 2)]}
sites = {"classifier": pooled("pipeline"), "detector": pooled("lesion-detector")}
assert abs(sites["detector"]["mean_points"] - 9.61) < 0.02 and abs(sites["detector"]["i2_percent"] - 81.0) < 0.2, sites

# 6. what tooth codes can cost the constant, and the share of carious teeth by type among the classifier's test crops
listed = sum(len(gt[s] & M) for s in S)
pc = load("outputs/caries_position_bias/caries_position_bias_test.json")["per_tooth_type"]
codes = {"dentex_carious_teeth": 477, "on_the_list": listed, "on_the_list_percent": round(100 * listed / 477, 1),
         "dentex_placed_constant_agreement": round(load(S1 / "C_dentex_constant-molars_arm3c/lesion_localization.json")["lesion_localization_agreement"], 2),
         "carious_percent_by_type": {k: round(100 * v["n_positive"] / v["n"], 1) for k, v in pc.items()}}

# 7. equal volume at each Ningxia site; the detector trained on CariesXrays alone, and the adopted one, against the constant under the
# previous tooth detector; CariesXrays without the four scored images that repeat a training image
def at_volume(x, y, keys):
    x, y = (np.array([v[k] for k in keys], float) for v in (x, y))
    b = np.random.default_rng(SEED).integers(0, len(keys), (N_BOOT, len(keys)))
    boot = [np.concatenate([v[b[i:i + 500]].sum(1) for i in range(0, N_BOOT, 500)]) for v in (x, y)]
    point, ci = compare(x.sum(0), y.sum(0)), np.percentile(compare(*boot), [2.5, 97.5], axis=1).T
    return {"flags_per_image": [round(float(v[:, 2].mean()), 2) for v in (x, y)], "lesions_per_flag": [round(float(v[:, 0].sum() / v[:, 2].sum()), 2) for v in (x, y)],
            "points": [round(float(v), 2) for v in (point[0], *ci[0])], "points_at_equal_volume": [round(float(v), 2) for v in (point[1], *ci[1])]}
def earlier(folder):
    f, = Path("outputs/lever_b_eval", folder).glob("*.json")
    return {(r["split"], r["image"]): (r["n_covered"], r["n_lesions"], r["n_predicted_positive"]) for r in load(f)["per_image"]}
clf_n, con_n = per_image("Ningxia", "pipeline"), per_image("Ningxia", "constant-molars")
old = earlier("ningxia_constant")
more = {"classifier_minus_constant_by_site": {f"test{i}": at_volume(clf_n, con_n, sorted(k for k in con_n if k[0] == f"test{i}")) for i in (1, 2, 3, 4)},
        "previous_tooth_detector_ningxia": {"cariesxrays_only_minus_constant": at_volume(earlier("ningxia_lesion_b_single"), old, sorted(old)),
                                            "adopted_minus_constant": at_volume(earlier("ningxia_lesion_b_pooled"), old, sorted(old))}}
assert more["previous_tooth_detector_ningxia"]["cariesxrays_only_minus_constant"]["points"] == [-15.89, -19.63, -12.12], more
repeats = {f"{s}.jpg" for s in load("research_paper/audit_runs/cariesxrays_repeats_2026-12-14.json")["validation_images_identical_to_a_training_image"]}
cx = {a: per_image("CariesXrays", f) for a, f in ARMS.items()}
kept = [k for k in sorted(cx["constant"]) if k not in repeats]
assert len(kept) == 1196
def earlier_dx(folder):
    f, = Path("outputs/lever_b_eval", folder).glob("*.json")
    return {r["image"]: (r["n_matched"], r["n_lesions"], r["n_predicted_positive"]) for r in load(f)["per_image"]}
dx = earlier_dx("dentex_constant")
more["previous_tooth_detector_dentex"] = {"cariesxrays_only_minus_constant": at_volume(earlier_dx("dentex_lesion_b_single"), dx, sorted(dx))}
tufts = load(S1 / "stage1_switch_results.json")["O_constant_placement"]["tufts"]["arm3c"]
miscoded = sum(v for k, v in tufts["true_m_not_reached"].items() if k != "not detected")
assert (miscoded, tufts["true_m_reached"], tufts["true_m"]) == (80, 767, 939)
hits = np.array(list(con_n.values()), float).sum(0)
more["ningxia_constant_gain_at_the_tufts_miscoding_rate_points"] = round(float(100 * hits[0] / hits[1] * miscoded / tufts["true_m_reached"]), 1)
det_n = np.array(list(per_image("Ningxia", "lesion-detector").values()), float).sum(0)
more["ningxia_detector_lead_then_points"] = round(float(100 * (det_n[0] / det_n[1] - hits[0] / hits[1] * (1 + miscoded / tufts["true_m_reached"]))), 1)
more["cariesxrays_without_repeats"] = {"images": len(kept), **{f"{a}_minus_constant": at_volume(cx[a], cx["constant"], kept) for a in ("classifier", "detector")}}

out = {"note": "post hoc, from saved predictions; 10,000 resamples, seed 42, percentile intervals; image (1, 2) or patient (3) is the unit",
       "precision_on_first_and_second_molars": molars,
       "f1_classifier_minus_constant_previous_tooth_detector_points": diff(clf_prev, const),
       "f1_gate_current_detector_points": gate,
       "brar_15_to_33_percent_mae_estimate_minus_age_sex": [round(float(x), 3) for x in ((e - q).mean(), lo, hi)],
       "lesion_agreement_at_equal_flag_volume": volume, "ningxia_random_effects_minus_constant": sites, "tooth_codes_and_the_constant": codes, "checks_after_the_second_review": more}
Path("research_paper/conecct/derived_2026-12-14.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
