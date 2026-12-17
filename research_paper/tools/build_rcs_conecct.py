"""Build research_paper/conecct/.rcs/, the RCE audit trail of the six-page paper (paper_conecct.md).
Run from the repo root. Nothing outside research_paper/conecct/.rcs/ is written.

It reuses the long paper's evidence map (build_rcs.py, run with its output redirected) and adds what
the six pages carry and the long paper does not: the BRAR bone-loss test, the Stage-3b retrain, and a
support quote for every cited work. As in build_rcs.py, every value must occur in the file it is
bound to and every quote must occur verbatim in its saved source, or the build stops.
Live lookups are a separate step: verify_citations.py research_paper/conecct/.rcs --online.
"""
import json, re, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

R = Path(".")
RCS = R / "research_paper/conecct/.rcs"
TOOLS = R / "research_paper/tools"
QUOTE_FILE = "research_paper/literature/quotes_conecct_2026-12-14.json"

# 1. the shared evidence, claims and limitations
ns = {"__name__": "build_rcs"}
exec(compile((TOOLS / "build_rcs.py").read_text(encoding="utf-8").replace(
    'R / "research_paper/.rcs"', 'R / "research_paper/conecct/.rcs"'), "build_rcs.py", "exec"), ns)
E, C, L, nums_in_file = ns["E"], ns["C"], ns["L"], ns["nums_in_file"]
shared = len(E)
ev, claim, limit = ns["ev"], ns["claim"], ns["limit"]

# 2. evidence only the six pages use
BT, BP = "outputs/brar_bone_loss/test_summary.json", "outputs/brar_bone_loss/posthoc_2026-12-06.json"
PRE, LOG, PM = "outputs/brar_bone_loss/PRE_REGISTRATION.md", "docs/results/RESULTS_LOG.md", "docs/results/PAPER_MATERIAL.md"
e_bt = ev("result", "BRAR single registered test pass: three seeds and four image-blind arms on 197 patients, MAE with patient-bootstrap intervals, paired differences",
          BT, (197, 0.104, 0.093, 0.116, 0.097, 0.087, 0.108, 0.086, 0.109, 0.171, 0.149, 0.195, 0.137, 0.119, 0.155, 0.136, 0.154,
               0.140, 0.121, 0.159, 0.067, 0.088, 0.047, 0.032, 0.048, 0.017, 0.035, 0.051, 0.020, 0.79, 0.82, 0.81, 0.65, 0.66, 0.67, 0.60, 0.06))
e_bp = ev("result", "BRAR post-hoc analysis of the frozen test rows: AUC for advanced loss, bands, label-zero patients, by export format", BP,
          (0.898, 0.813, 0.084, 0.031, 0.833, 0.835, 134, 122, 0.16, 27, 0.150, 159, 64, 1316))
e_bfmt = ev("result", "BRAR gain by export format: 1316 px 0.107 against 0.146", LOG, (0.107, 0.146, 159, 77), strength="soft")
e_bpre = ev("method_detail", "BRAR protocol committed before training: target, split, recipe, priors, rule; section 11 amends only the placement, after the test", PRE,
            (692, 99, 197, 50))
e_baud = ev("result", "BRAR release audit: 988 of 1,104 patients, one row per patient, 143 entered as exactly 0", "outputs/brar_bone_loss/audit_summary.json", (988, 1104))
e_bzero = ev("observation", "143 patients entered as exactly 0 bone loss", PM, (143,), strength="soft")
e_3b = ev("result", "Stage-3b retrain, one registered test pass on 395 crops of annotated carious teeth", "outputs/caries_severity_v2/test_summary.json",
          (395, 98, 0.772, 0.711, 0.828, 0.483))
e_pat = ev("observation", "CariesXrays: 6,000 images from 5,380 patients, split by image", PM, (6000, 5380), strength="soft")
e_run = ev("result", "Default pipeline 1.70 s per image on CPU, macOS clone (Apple M4 Pro)", "outputs/stage1_switch/stage1_switch_results.log", (1.70,))
e_rev = ev("observation", "Authors' structured review: 117 papers, 49 task-relevant, 2 validate externally", "research_paper/literature_review.md", (117, 49), strength="soft")
e_q = ev("external_fact", "Verbatim passages behind every literature statement in the six pages", QUOTE_FILE,
         (117, 0.861, 516, 31, 54.1, 32.7, 5380, 1104, 0.88, 12, 18, 75, 86.1, 96.1))

e_prev = ev("result", "Under the previous tooth detector the crop-classifier pipeline did not lead the constant on DENTEX F1: constant minus pipeline +2.61 points [-0.64, +5.99], run on the other machine", LOG, (2.61, 0.64, 5.99))
e_3bs = ev("result", "Stage-3b retrain, the two further runs", "outputs/caries_severity_v2/test_summary.json", (0.745, 0.817))

# flags per image: the only numbers computed here, from the saved counts, and written beside the paper
sw = json.loads((R / "outputs/stage1_switch/stage1_switch_results.json").read_text(encoding="utf-8"))
FL = "research_paper/conecct/flags_per_image.json"
rows = {}
for name, sec, site in (("DENTEX", "C_dentex_lesion_agreement", "pooled"), ("CariesXrays", "E_cariesxrays_lesion_agreement", "pooled"),
                        ("Ningxia", "F_ningxia_caries_lesion_agreement", "pooled"), ("test1", "F_ningxia_caries_lesion_agreement", "test1"),
                        ("test2", "F_ningxia_caries_lesion_agreement", "test2"), ("test3", "F_ningxia_caries_lesion_agreement", "test3"),
                        ("test4", "F_ningxia_caries_lesion_agreement", "test4")):
    n = sw[sec][site]["n_images"]          # the images these counts cover: 148 with caries on DENTEX, not the 164 scored for F1
    arms = sw[sec][site]["arms"]["arm3c"]
    rows[name] = {"images": n} | {k: {"teeth_flagged": arms[a]["teeth_flagged"], "per_image": float((Decimal(arms[a]["teeth_flagged"]) / n).quantize(Decimal("0.01"), ROUND_HALF_UP))}
                                  for k, a in (("classifier", "pipeline"), ("constant", "constant-molars"), ("detector", "lesion-detector"))}
    rows[name]["classifier_over_constant_percent"] = round(100 * (arms["pipeline"]["teeth_flagged"] / arms["constant-molars"]["teeth_flagged"] - 1))
    rows[name]["detector_under_constant_percent"] = round(100 * (1 - arms["lesion-detector"]["teeth_flagged"] / arms["constant-molars"]["teeth_flagged"]))
    rows[name]["constant_over_classifier_percent"] = round(100 * (arms["constant-molars"]["teeth_flagged"] / arms["pipeline"]["teeth_flagged"] - 1))
assert sum(rows[t]["images"] for t in ("test1", "test2", "test3", "test4")) == 337
for a in ("classifier", "constant", "detector"):
    assert sum(rows[t][a]["teeth_flagged"] for t in ("test1", "test2", "test3", "test4")) == rows["Ningxia"][a]["teeth_flagged"]
(R / FL).write_text(json.dumps({"source": "outputs/stage1_switch/stage1_switch_results.json, arm3c", "rows": rows}, indent=1), encoding="utf-8")
e_fl = ev("result", "Teeth flagged per image, three arms, three cohorts and four sites, from saved counts", FL,
          tuple(r[a]["per_image"] for r in rows.values() for a in ("classifier", "constant", "detector")) + (46, 29, 39))

CX = "outputs/stage1_switch/E_cariesxrays_{0}_arm3c/cariesxrays_external_{0}.json"
e_mr = [ev("result", f"CariesXrays, {k}: share of flagged teeth that hit a lesion ({hit} of {n})", CX.format(k), (hit, n, v))
        for k, hit, n, v in (("constant-molars", 1688, 8457, 0.200), ("pipeline", 1090, 5808, 0.188))]

# added 14 Dec 2026 after the integrity check: facts the six pages had left out
e_bpool = ev("result", "Adopted lesion detector under the previous tooth detector: 0.684 CariesXrays, 0.455 DENTEX, 0.500 Ningxia", "outputs/lever_b_eval/acceptance_rule_B-pooled.json", (0.684, 0.455, 0.500))
e_arms = ev("result", "Three classifier repairs, average precision against a same-day control on 34 radiographs; none separable, two raise precision at 0.50", "outputs/caries_arms/arms_comparison.json",
            (863, 34, 4.88, 0.31, 9.93, 5.58, 5.49))
e_armplan = ev("method_detail", "Plan for the three repairs; per-type thresholds and more positives are listed there as already failed", "outputs/caries_arms/PRE_REGISTRATION.md")
e_qvol = ev("result", "Zero-shot models against a constant that names as many codes: +0.39 and +1.39 points, both level", "outputs/review_round1/constant_stability_and_curve.json",
            (464, 206, 0.39, 4.9, 5.63, 1.39, 2.06, 4.85))
e_dcon = ev("result", "Constant on detected molars: 277 of the 1,069 codes it names are carious", "research_paper/audit_runs/review_round_analyses.json", (1069, 25.9))
DV = "research_paper/conecct/derived_2026-12-14.json"
e_dv = ev("result", "Recomputed from saved predictions: precision on first and second molars; classifier minus constant under the previous tooth detector; BRAR error in the 15-33% band", DV,
          (249, 807, 30.9, 178, 377, 47.2, 277, 1069, 25.9, 1.95, 5.31, 1.25, 0.016, 0.001, 0.034))
# added 14 Dec 2026 after the review panel (round v003_1)
e_vol = ev("result", "Lesion agreement at equal flag volume and lesions found per flag, three cohorts; random-effects figures of the classifier's lead", DV,
           (0.267, 0.306, 0.473, 0.184, 0.201, 0.821, 0.196, 0.249, 3.51, 5.38, 1.61, 12.53, 16.53, 8.49, 8.01, 12.33, 92.8))
e_bound = ev("result", "Placed constant on DENTEX: 286 of 477 carious teeth are on its list (60.0%), it scores 0.630 by place", DV, (286, 477, 60.0, 0.63))
e_tufts = ev("result", "Placed constant on the Tufts test split: 767 of 939 first and second molars reached; of 172 missed, 92 not detected and 80 miscoded or without a code", LOG, (767, 939, 172, 92, 80))
e_after = ev("result", "Second-review checks: equal volume by site; the CariesXrays-only detector at equal volume on Ningxia; CariesXrays without four repeated images", DV,
             (1.28, 5.79, 3.85, 0.56, 0.21, 15.18, 12.58, 17.84, 23.47, 8.34, 3.38, 12.36, 15.37, 22.35))
e_rep = ev("observation", "Four of the 1,200 CariesXrays validation images are byte-identical to training images", "research_paper/audit_runs/cariesxrays_repeats_2026-12-14.json", (6000, 5992, 8, 4))
e_m11c = ev("result", "Classifier minus placed constant on pooled Ningxia under the previous tooth detector; the comparison was chosen after the matrix had been read", "outputs/stage1_switch/stage1_switch_results.json", (0.79, 3.27, 4.71))
e_late = ev("limitation_noted", "The classifier-against-constant comparison under the current tooth detector was chosen after the matrix had been read", LOG, strength="soft", notes="it was chosen after the matrix had been read")
e_rate = ev("result", "Scenario: at the Tufts miscoding rate (80 lost for 767 reached) the placed constant on Ningxia would gain 6.2 points, and the detector would lead by 3.1, before lesions earned through a miscoded neighbour", DV, (6.2, 3.1))
e_dxs = ev("result", "CariesXrays-only detector on DENTEX at equal volume against the placed constant: +2.42 [-0.07, +4.97]; 41 lesions on 108 flags", DV, (2.42, 0.07, 4.97, 0.38))
e_lr2 = ev("method_detail", "Numbering head: learning rate 1e-3, pretrained layers one tenth of it", "models/10_fdi_head_dentex_tufts_v2/run_summary.txt", (15,))
e_k50 = ev("method_detail", "BRAR: agreement 0.88 on 50 images", "outputs/brar_bone_loss/AUDIT_PLAN.md", (0.88, 50))
e_gain = ev("result", "All three methods gained 18 to 19 points on Ningxia when the tooth detector changed", "outputs/stage1_switch/stage1_switch_results.json", (19.25, 19.35, 18.46))
e_single = ev("result", "Lesion detector trained on CariesXrays alone, previous tooth detector: 0.240 on Ningxia, 15.89 points behind the placed constant, 1.28 flags per image", "outputs/lever_b_eval/acceptance_rule_B-single.json", (0.6938, 0.2399, 0.3988, 15.89, 19.63, 12.12, 1.279))
e_m11 = ev("result", "Adopted lesion detector minus placed constant on Ningxia under the previous tooth detector, this machine", "outputs/stage1_switch/stage1_switch_results.json", (10.07, 6.1, 14.0))
e_ptype = ev("result", "Caries classifier test crops by tooth type: 8 of 266 incisors and 83 of 247 molars carious", "outputs/caries_position_bias/caries_position_bias_test.json", (266, 8, 247, 83))
e_ptypepc = ev("result", "The same shares in percent", DV, (3.0, 33.6))
e_pthr = ev("result", "Per-type thresholds: F1 +0.006 [-0.034, +0.041]", LOG, (0.006, 0.034, 0.041))
e_v4ap = ev("result", "2.67 times the carious training crops: average precision -0.0015 [-0.0886, +0.0821]", "outputs/caries_v4/run_summary.txt", (0.0015, 0.0886, 0.0821, 723, 1928))
e_leak = ev("observation", "CariesXrays scored images: none byte-identical to Tufts, DENTEX, the Kaggle set or Ningxia", "outputs/stage1_switch/cariesxrays_1200_leak_check.json", (1000, 250, 685))
e_leakn = ev("observation", "Ningxia test images: none byte-identical to the Tufts or DENTEX corpora", LOG, (2912,), strength="soft")
e_rule = ev("method_detail", "Lesion-detector rule: separable lead over the constant and the classifier on two of three cohorts, flag rate at most 1.5 times the constant's", "outputs/lever_B_lesion_caries_path/PRE_REGISTRATION.md", (1.5,))
e_gates = ev("method_detail", "Tooth-detector rule: external caries agreement not to fall, Tufts box accuracy to be kept", "outputs/lever_A_multicorpus_detector_v2/PRE_REGISTRATION.md")
e_ep1 = ev("method_detail", "Tooth detector: 1024 pixels, at most 150 epochs, patience 30", "models/15_detector_multicorpus_leverA/run_summary.txt", (1024, 150))
e_ep3 = ev("method_detail", "Lesion detector: at most 120 epochs, stopped at 54", "models/16_lever_b_pooled/run_summary.txt", (120,))
e_ep9 = ev("method_detail", "Crop classifier and numbering head: 15 epochs", "models/09_caries_gate_v3/run_summary.txt", (15,))
e_3brule = ev("method_detail", "Stage-3b rule: seed 42's macro-F1 above each of three position priors", "outputs/caries_severity_v2/PRE_REGISTRATION.md", (395, 98))
e_tested = ev("observation", "Near-duplicate search: the 20 closest scored DENTEX images differ by eye from their neighbours", PM, (20,), strength="soft")
e_band = ev("result", "BRAR by band, from the frozen test rows: in the 15-33% band the estimate errs more than age and sex", BP, (0.084, 0.067))
e_4bs = ev("result", "Stage-4b, three runs: 0.294, 0.328, 0.382 against 0.334 for a position prior; seed 42 minus prior not separable", "models/19_bone_severity_overlap/run_summary.txt", (0.294, 0.328, 0.382, 0.334))
e_4ap = ev("result", "Stage-4a average precision 0.3504 against 0.2455 for a tooth-position prior, 48 test radiographs with a mask", "models/18_bone_loss_radiograph_split/run_summary.txt", (0.3504, 0.2455, 48))
e_gate = ev("method_detail", "Crop classifier trained on 4,750 crops; 6,616 crops from 260 DENTEX images in all", "models/09_caries_gate_v3/run_summary.txt", (4750, 6616, 260))
e_num = ev("method_detail", "Numbering head trained on DENTEX and Tufts crops", "models/10_fdi_head_dentex_tufts_v2/run_summary.txt", (30732, 35248))
e_tw = ev("method_detail", "The 650 DENTEX training images carry whole-tooth boxes, not lesion boxes; adoption passed on two of three cohorts, Ningxia among them", "models/16_lever_b_pooled/run_summary.txt", (650, 4800))
e_veto = ev("method_detail", "Ningxia agreement was Guard 1 in the tooth detector's adoption rule", LOG, strength="soft")

# verbatim limitations the authors recorded for the new material
def noted(q, path):
    if q not in (R / path).read_text(encoding="utf-8"):
        sys.exit(f"verbatim quote not found in {path}: {q!r}")
    return ev("limitation_noted", q, path, strength="soft", notes=q)
n_site = noted("**One hospital, one device, one test.**", PM)
n_fmt = noted("**The gain sits in one export format.**", PM)
n_read = noted("**The model reads more than age, but what it reads is not shown.**", PM)
n_place = noted("write-up that uses the six-page placement says the placement was changed", PRE)
n_pat = noted("A patient can sit on both sides", LOG) if "A patient can sit on both sides" in (R / LOG).read_text(encoding="utf-8") else noted("patient can sit on both sides of it", PM)
n_3b = noted("**Not a pipeline test.**", PM)

bad = [(it["id"], it["locator"]["path"], v) for it in E[shared:] for v in (it.get("value") or {}).get("values", [])
       if round(float(v), 6) not in nums_in_file(it["locator"]["path"])]
if bad:
    for b in bad: print("VALUE NOT IN FILE:", b)
    sys.exit(1)

# 3. claims only the six pages make
claim("C045", "On 197 held-out BRAR patients a ResNet18 reading only the radiograph estimated worst-tooth bone loss with MAE 0.104, against 0.136 for age and sex; every registered prior's difference is below zero.", "measured", [e_bt, e_bpre])
claim("C046", "Two further runs gave MAE 0.097; the reported seed, fixed in advance, is the weakest of three.", "measured", [e_bt])
claim("C047", "The estimate correlates with the label given age (0.60 against 0.06) and errs less than a regression that adds tooth counts; what it reads is not shown.", "measured", [e_bt])
claim("C048", "Post hoc: most of the gain lies in advanced loss (AUC 0.898 against 0.813); none at the 15% threshold, and no lower error than age and sex in the 15-33% band; bands 134 against 122, p = 0.16; it never estimated zero.", "measured", [e_bp, e_band, e_dv])
claim("C049", "The caries grade reached macro-F1 0.772 on annotated carious teeth, against 0.483 for a position prior.", "measured", [e_3b, e_3bs])
claim("C050", "BRAR's label, split, recipe, priors and rule were committed before training and the test split was scored once; only the result's placement in this paper was amended afterwards.", "observed", [e_bpre, e_baud])
claim("C051", "In the 49 task-relevant papers of the authors' review no image-blind baseline was noticed; the review sheet has no field for baselines, so this is a reading, not a coded result.", "interpretation", [e_rev])
claim("C052", "Radiographs have low sensitivity when early caries lesions are included (meta-analysis of 117 studies; no figure quoted, its corrigendum is unread).", "literature", [e_q])
claim("C053", "Prevalence differences alone let a pneumonia model score an AUC of 0.861; shortcuts pass benchmarks and fail elsewhere.", "literature", [e_q])
claim("C054", "An apical-lesion model fell from 54.1 to 32.7% F1 at a second centre.", "literature", [e_q])
claim("C055", "Question answering and language inference exposed input-blind scoring with rebalanced data and hypothesis-only baselines.", "literature", [e_q])
claim("C056", "The CariesXrays article gives 6,000 images from 5,380 patients and splits them 4,800 / 1,200 by image count.", "literature", [e_pat])
claim("C057", "One test applied to three outputs: a tooth-level caries score, caries localisation and a bone-loss estimate are each compared with the best answer that never sees the image.", "interpretation", [e_rev, e_bt])

claim("C058", "The crop classifier's development lead depends on the tooth detector: under the previous one it was 1.95 points behind the constant, not separable (2.61 in an earlier run on another machine).", "measured", [e_dv, e_prev, ns["e_s1"]])
claim("C059", "Agreement must be read beside flag volume: the classifier drew level on Ningxia with 29% more flags than the constant; on CariesXrays the constant flagged 46% more teeth and its flags hit lesions slightly more often (0.200 against 0.188).", "measured", [e_fl, *e_mr])

claim("C060", "The adopted lesion detector, the crop classifier and the numbering head trained on named corpora; half of the lesion detector's training samples carry whole-tooth boxes.", "observed", [e_tw, e_gate, e_num])
claim("C061", "Ningxia results entered both adoption rules: a guard for the tooth detector, one of three deciding cohorts for the lesion detector.", "observed", [e_tw, e_veto])
claim("C062", "Set against each other, the crop classifier leads the lesion detector on DENTEX and trails it on both external cohorts.", "measured", [ns["e_s1"]])
claim("C063", "Stage 4a ranks teeth better than a tooth-position prior; Stage 4b does not beat one in a separable way.", "measured", [e_4ap, e_4bs])
claim("C065", "At equal flag volume (random cut) the classifier is 3.51 points behind the placed constant on CariesXrays and 12.53 on Ningxia; per flag the lesion detector finds about twice the constant's lesions on Ningxia.", "measured", [e_vol, e_fl])
claim("C066", "On DENTEX 60.0% of carious teeth are first or second molars and the placed constant scores 0.630 by place.", "measured", [e_bound])
claim("C067", "A lesion detector trained on CariesXrays alone was 15.89 points behind the placed constant on Ningxia with 1.28 flags per image against 5.79, and 15.18 points ahead at equal volume.", "measured", [e_single, e_after])
claim("C074", "Four of the 1,200 CariesXrays validation images are byte-identical to training images; without them the differences hardly change.", "observed", [e_rep, e_after])
claim("C075", "Under the previous tooth detector the classifier was 0.79 points ahead of the placed constant on pooled Ningxia, not separable; the comparison was chosen after the main results had been read.", "measured", [e_m11c, e_late])
claim("C076", "At the miscoding rate measured on the Tufts test split the placed constant on Ningxia would gain about 6 points, before lesions it earns through a miscoded neighbour.", "derived", [e_rate, e_tufts])
claim("C068", "Under the previous tooth detector the adopted lesion detector led on Ningxia by 10.07 points; the change of detector raised all three methods by 18 to 19 points.", "measured", [e_m11, e_gain])
claim("C069", "Origin, patients, annotators and ethics approval of the cohorts as their articles give them.", "literature", [e_q, e_k50])
claim("C070", "Earlier systems measured bone loss on panoramic radiographs per tooth or per segment and were compared with radiologists or dentists.", "literature", [e_q])
claim("C071", "No scored Ningxia or CariesXrays image is byte-identical to a Tufts or DENTEX image.", "observed", [e_leak, e_leakn])
claim("C072", "Image sizes, training lengths and learning rates of the detectors and crop models.", "observed", [e_ep1, e_ep3, e_ep9, e_lr2])
claim("C073", "The classifier's difference from the placed constant has opposite signs at two Ningxia sites; heterogeneity across sites is about 93%.", "measured", [e_vol, ns["e_s1"]])
claim("C064", "At equal volume the two zero-shot models are level with a constant.", "measured", [e_qvol])
for c in C:                                # extra evidence for claims the shared builder makes
    if c["id"] == "C024":
        c["evidence"] = [e_arms, e_armplan, e_pthr, e_v4ap] + [x for x in c["evidence"] if x != ns["e_arms"]]
        c["statement"] = "Three classifier repairs tested against a same-day control gave no separable gain in average precision (two raised precision, one at a cost in recall); two earlier repairs had not helped."
    if c["id"] == "C008": c["evidence"] += [e_bpool]
    if c["id"] == "C013": c["evidence"] += [e_tufts]
    if c["id"] == "C065": c["evidence"] += [e_after]
    if c["id"] == "C008": c["evidence"] += [e_single, e_after, e_dxs]
    if c["id"] == "C014": c["evidence"] += [e_ptype, e_ptypepc]
    if c["id"] == "C015": c["evidence"] += [e_tested]
    if c["id"] == "C016": c["evidence"] += [e_rule]
    if c["id"] == "C017": c["evidence"] += [e_gates]
    if c["id"] == "C049": c["evidence"] += [e_3brule]
    if c["id"] == "C027":
        c["evidence"] = [e_dv] + c["evidence"]
        c["statement"] = "On DENTEX first and second molars the lesion detector's flags are carious more often (47.2%) than the classifier's (30.9%) or those of a constant on detected molars (25.9%)."
for x in E:                                # the shared record says five repairs under one test; the plan lists three (integrity check, 14 Dec 2026)
    if x["id"] == ns["e_arms"]: x["summary"] = "Average-precision gains of three classifier repairs against a same-day control; no interval excludes zero"

limit("L011", "Bone loss: one hospital, one device, one test; 988 of 1,104 patients released; 143 entered as exactly 0.", "author_stated", ["C045", "C046"], [n_site, e_bzero])
limit("L012", "The bone-loss gain sits almost entirely in one export format, which holds most advanced cases.", "author_stated", ["C045", "C048"], [n_fmt])
limit("L013", "What the bone-loss model reads in the image is not shown.", "author_stated", ["C047"], [n_read])
limit("L014", "The bone-loss result was placed in this paper after the test.", "author_stated", ["C050"], [n_place])
limit("L015", "A CariesXrays patient can sit on both sides of the lesion detector's split.", "author_stated", ["C023", "C056"], [n_pat])
limit("L016", "The caries grade was tested on annotated carious teeth, not on the teeth the pipeline flags.", "author_stated", ["C049"], [n_3b])
limit("L017", "Only the placed constant loses lesions to teeth that were found but miscoded or left without a code; on Ningxia and CariesXrays the size of this is unknown. Missed teeth cost all three methods.", "writer_derived", ["C004", "C022", "C023"], [e_tufts])
limit("L018", "None of the three caries articles reports agreement between annotators on caries.", "writer_derived", ["C003"], [e_q])
limit("L019", "External runs were saved as counts per image, so leaning on position and failing to transfer cannot be told apart there.", "writer_derived", ["C007", "C022"], [e_vol])
limit("L020", "Four Ningxia sites come from three hospitals, so at least two share one.", "writer_derived", ["C028"], [e_q])
for l in L:
    if l["id"] == "L008": l["evidence"] = l["evidence"] + [e_late]
    if l["id"] == "L010":
        l["statement"] = "No negative class, no healthy controls, mostly single runs, no reader study; a second machine flags differently on 12 of 164 images."
        l["evidence"] = [ns["e_main"], ns["e_rr"]]

# 4. sources: registry built by build_registry.py on this paper's citations, then real quotes
for sub in ("evidence", "claims", "story", "corpus", "plan", "audits/gates"):
    (RCS / sub).mkdir(parents=True, exist_ok=True)
dump = lambda o, p: (RCS / p).write_text(json.dumps(o, indent=1, ensure_ascii=False), encoding="utf-8")
dump({"project_root": "../..", "generated_at": "2026-12-14", "items": E}, "evidence/research_evidence.json")
where = {"outputs/caries_arms/arms_comparison.json": "Section IV-A", "outputs/caries_v4/run_summary.txt": "Section IV-A",
         "models/19_bone_severity_overlap/run_summary.txt": "Section IV-D, Table 1"}
neg = [{"evidence": it["id"], "decision": "reported_main", "where": where[it["locator"]["path"]]} if it["locator"]["path"] in where else
       {"evidence": it["id"], "decision": "reported_supplement", "where": "long version, research_paper/paper.md (the six pages make no calibration or few-shot claim)"}
       for it in E if it["kind"] == "negative_result"]
dump({"claims": C, "limitations": L, "negative_result_decisions": neg}, "claims/claim_evidence_map.json")

src = (TOOLS / "build_registry.py").read_text(encoding="utf-8")
src = src.replace("research_paper/paper.md", "research_paper/paper_conecct.md").replace("research_paper/.rcs", "research_paper/conecct/.rcs")
src = src.replace('lit = {"C040": ["tuzoff2019tooth"], "C041": ["krois2019deep", "chang2020deep"], "C042": ["tonetti2018staging"]}', "lit = {}")
src = src[:src.index("for d in cm[\"negative_result_decisions\"]")] + src[src.index('print(f"{len(sources)} sources'):]
exec(compile(src, "build_registry.py", "exec"), {"__name__": "build_registry"})

reg = json.loads((RCS / "corpus/source_registry.json").read_text(encoding="utf-8"))
quotes = json.loads((R / QUOTE_FILE).read_text(encoding="utf-8"))["quotes"]
old = {s["cite_key"]: s["verification"] for s in json.loads(
    (R / "research_paper/audit_runs/source_registry_conecct_verified_2026-12-14.json").read_text(encoding="utf-8"))["sources"]}
id_of = {}
for s in reg["sources"]:
    k = s["cite_key"]; id_of[k] = s["id"]
    if k in old: s["verification"] = old[k]
    if k in quotes:
        q = quotes[k]
        s["establishes"] = [{"statement": x["used_for"], "support_quote": x["quote"], "location": f"{q['location']} ({QUOTE_FILE})"} for x in (q, *q.get("more", []))]
        s["read_depth"] = q["depth"]
dump(reg, "corpus/source_registry.json")
missing = [k for k in id_of if k not in quotes]
if missing: sys.exit(f"no saved support quote for: {missing}")
lit = {"C069": ["hamamci2023dentex", "li2024multicenter", "chen2024cariesxrays", "xia2025brar"], "C070": ["chang2020deep", "krois2019deep"], "C053": ["zech2018variable", "geirhos2020shortcut"],
       "C054": ["kim2019design", "krois2021generalizability"], "C055": ["goyal2017making", "poliak2018hypothesis"], "C056": ["chen2024cariesxrays"]}
for c in C:
    if c["id"] in lit: c["sources"] = [id_of[k] for k in lit[c["id"]] if k in id_of]
# C040 (tooth numbering), C041 (periapical PBL work) C042 (staging) and C052 (sensitivity review) are claims of the long paper whose sources the six pages do not cite
C[:] = [c for c in C if c["id"] not in ("C040", "C041", "C042", "C052")]
dump({"claims": C, "limitations": L, "negative_result_decisions": neg}, "claims/claim_evidence_map.json")

# 5. story, plan and state are written by hand in research_paper/conecct/plan/ and copied in
for p in sorted((R / "research_paper/conecct/plan").glob("*")):
    dst = {"spine.md": "story", "story_graph.json": "story", "alternatives.md": "story", "rq_check.md": "story", "state.json": ".", "models.json": "."}.get(p.name, "plan")
    (RCS / dst / p.name).write_bytes(p.read_bytes())
print(f"six-page trail: evidence {len(E)} ({len(E) - shared} new), claims {len(C)}, limitations {len(L)}, sources {len(reg['sources'])}; every value and quote found")
