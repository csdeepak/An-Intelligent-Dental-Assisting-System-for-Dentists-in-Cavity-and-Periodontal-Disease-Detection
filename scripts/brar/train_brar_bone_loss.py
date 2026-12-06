#!/usr/bin/env python
"""BRAR Target B: worst-tooth radiographic bone loss estimated from the whole panoramic radiograph.

Pre-registration: outputs/brar_bone_loss/PRE_REGISTRATION.md. Audit plan AUDIT_PLAN.md (7fc30cb), audit
result audit_summary.json (b8a387d). The target, split, recipe, seeds, priors, rule and forbidden list
are fixed there.

The label is BRAR's "Bone resorption": the bone-loss-to-root-length ratio (0-1) at the patient's most
affected tooth, measured by periodontists (Xia et al., Scientific Data 2025). One radiograph per patient.
It is not a periodontitis diagnosis, stage or grade, and nothing here is per tooth or in the pipeline.

`split`, `check` and `train` never read a test image. Run with `python -I`, from the repo root:

    python -I scripts/brar/train_brar_bone_loss.py split             # writes the patient split once
    python -I scripts/brar/train_brar_bone_loss.py check             # H1-H5, before any training
    python -I scripts/brar/train_brar_bone_loss.py train --seed 42   # refuses to repeat a run
    python -I scripts/brar/train_brar_bone_loss.py score             # the one test pass; refuses twice
    python -I scripts/brar/train_brar_bone_loss.py report            # recompute from the saved rows
"""

import argparse
import copy
import csv
import hashlib
import json
import random
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch
from torch import nn

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts" / "eval"))
sys.path.insert(0, str(REPO_ROOT / "scripts" / "tufts"))
from bone_loss_heldout import N_BOOT, SEED                                              # noqa: E402
from bootstrap_ci import cluster_bootstrap                                              # noqa: E402
from train_bone_loss_v2 import (LR, MAX_EPOCHS, PATIENCE, SCHED_FACTOR, SCHED_PATIENCE,  # noqa: E402
                                WEIGHT_DECAY, to_batch)
from src.classifiers import IMAGENET_MEAN, IMAGENET_STD                                 # noqa: E402

DATA = REPO_ROOT / "data/brar/extracted"
META_MD5 = "146769878e2362fdca14922508d30fcd"      # md5 of meta_data.csv as audited (b8a387d)
MODELS = REPO_ROOT / "models/21_brar_worst_tooth_bone_loss"
OUT = REPO_ROOT / "outputs/brar_bone_loss"
SPLIT = OUT / "split.json"
PRE_REG = "outputs/brar_bone_loss/PRE_REGISTRATION.md"
SEEDS = (42, 43, 44)
SHIP = 42                                # the seed fixed in advance as the candidate
FRACTIONS = {"train": 0.7, "val": 0.1, "test": 0.2}
W, H = 1024, 512                         # letterbox canvas; BRAR radiographs are 1.9-2.1 : 1
BATCH = 16                               # the crop recipe's 32, halved for a ~10x larger input
ROTATE = 5                               # degrees; the crop recipe's 10, halved for a whole radiograph
BANDS = (0.15, 0.33)                     # radiographic descriptors of the AAP/EFP 2017 stages
LEVEL_CUTS = (0.25, 1.0)                 # BRAR (percent / age) levels, as released
REGISTERED = {"train": 692, "val": 99, "test": 197}   # patients per split, counted by `split` (24 Nov)
PRIORS = ("pred_median", "pred_age", "pred_age_sex")          # registered: the rule uses these
SECONDARY = ("pred_counts",)                                  # reported, never deciding
ARMS = tuple(f"pred_{s}" for s in SEEDS) + PRIORS + SECONDARY


def meta():
    """meta_data.csv -> one dict per patient. 'y' is the worst-tooth BL/RL ratio."""
    return [{"file": r["File name"], "age": int(r["Age"]), "sex": int(r["Gender"]),
             "y": float(r["Bone resorption"]), "level": int(r["Level"]),
             "missing": int(r["Number of missing teeth"]), "implant": int(r["Implant"]),
             "residual": int(r["Residual root"]), "pairs": int(r["Functional tooth logarithm"])}
            for r in csv.DictReader(open(DATA / "meta_data.csv"))]


def band(y):
    return 0 if y < BANDS[0] else 1 if y <= BANDS[1] else 2      # the audit's A9 bands, middle inclusive


def level_of(brar):
    """Released levels: 1 = BRAR < 0.25, 2 = 0.25-1.0, 3 = > 1.0 (audit A3: 988 of 988)."""
    brar = np.asarray(brar, dtype=float)
    return np.where(brar < LEVEL_CUTS[0], 1, np.where(brar <= LEVEL_CUTS[1], 2, 3))


def split_rows(name):
    s = json.loads(SPLIT.read_text())["split"]
    return [r for r in meta() if s[r["file"]] == name]


def letterbox(row):
    """-> uint8 grey [H, W]: the whole radiograph, aspect kept, centred, zero padding."""
    g = cv2.imread(str(DATA / f"level_{row['level']}" / row["file"]), cv2.IMREAD_GRAYSCALE)
    if g is None:
        raise SystemExit(f"{row['file']}: unreadable")
    h, w = g.shape
    s = min(W / w, H / h)
    nw, nh = int(round(w * s)), int(round(h * s))
    out = np.zeros((H, W), np.uint8)
    y0, x0 = (H - nh) // 2, (W - nw) // 2
    out[y0:y0 + nh, x0:x0 + nw] = cv2.resize(g, (nw, nh), interpolation=cv2.INTER_AREA)
    return out


def load(name):
    rs = split_rows(name)
    return np.stack([letterbox(r) for r in rs]), np.array([r["y"] for r in rs], np.float32), rs


def augment(img, rng):
    """The crop recipe's augmentation on a whole radiograph: flip, rotation within ROTATE degrees,
    brightness x[0.8, 1.2], contrast x[0.9, 1.1]. -> float32 in [0, 255]."""
    if rng.random() < 0.5:
        img = img[:, ::-1]
    m = cv2.getRotationMatrix2D((W / 2, H / 2), rng.uniform(-ROTATE, ROTATE), 1.0)
    f = cv2.warpAffine(np.ascontiguousarray(img), m, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)
    f *= rng.uniform(0.8, 1.2)
    mean = f.mean()
    return np.clip((f - mean) * rng.uniform(0.9, 1.1) + mean, 0, 255)


def build_model():
    from torchvision.models import ResNet18_Weights, resnet18
    model = resnet18(weights=ResNet18_Weights.IMAGENET1K_V1)
    model.fc = nn.Linear(model.fc.in_features, 1)                 # (B, 512) -> (B, 1): the ratio
    return model


def predict(model, x, device, mean, std):
    """uint8 [N, H, W] -> ratio predictions clipped to [0, 1]."""
    model.eval()
    out = []
    with torch.inference_mode():
        for i in range(0, len(x), BATCH):
            out.append(model(to_batch(list(x[i:i + BATCH]), device, mean, std)).squeeze(1).float().cpu())
    return np.clip(torch.cat(out).numpy(), 0.0, 1.0)


def fit(seed, xtr, ytr, xva, yva, max_epochs=MAX_EPOCHS, log=print):
    """One run of the registered recipe. -> (best state_dict on CPU, history)."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    mean = torch.tensor(IMAGENET_MEAN, device=device).view(1, 3, 1, 1)
    std = torch.tensor(IMAGENET_STD, device=device).view(1, 3, 1, 1)
    model = build_model().to(device)
    opt = torch.optim.Adam(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    sched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, mode="min", factor=SCHED_FACTOR,
                                                       patience=SCHED_PATIENCE)
    criterion = nn.L1Loss()

    best, best_state, stale, history = float("inf"), None, 0, []
    for epoch in range(1, max_epochs + 1):
        t0 = time.time()
        idx = rng.permutation(len(ytr))
        model.train()
        total = 0.0
        for i in range(0, len(idx), BATCH):
            b = idx[i:i + BATCH]
            x = to_batch([augment(xtr[j], rng) for j in b], device, mean, std)   # (B, 3, H, W)
            loss = criterion(model(x).squeeze(1), torch.from_numpy(ytr[b]).to(device))
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            total += loss.item() * len(b)
        mae = float(np.abs(predict(model, xva, device, mean, std) - yva).mean())
        sched.step(mae)
        history.append({"epoch": epoch, "train_l1": round(total / len(idx), 5), "val_mae": round(mae, 5),
                        "lr": opt.param_groups[0]["lr"], "seconds": round(time.time() - t0, 1)})
        log(f"  epoch {epoch:2d}  train L1 {total / len(idx):.4f}  val MAE {mae:.4f}  "
            f"lr {opt.param_groups[0]['lr']:.1e}  {time.time() - t0:.0f}s")
        if mae < best:
            best, stale = mae, 0
            best_state = copy.deepcopy({k: v.detach().cpu() for k, v in model.state_dict().items()})
        else:
            stale += 1
            if stale >= PATIENCE:
                break
    return best_state, {"device": str(device), "epochs": history, "best_val_mae": round(best, 5),
                        "best_epoch": min(history, key=lambda h: h["val_mae"])["epoch"]}


def priors(train_rows):
    """Image-blind arms fitted on train patients only, each -> f(rows) = ratio predictions in [0, 1].
    median: the training median. age, age_sex: median (quantile 0.5) regression. counts (secondary):
    age, sex and the release's tooth counts -- does an image model beat counting lost teeth?"""
    from sklearn.linear_model import QuantileRegressor
    y = np.array([r["y"] for r in train_rows])
    med = float(np.median(y))

    def qr(cols):
        m = QuantileRegressor(quantile=0.5, alpha=0.0, solver="highs").fit(
            np.array([[r[c] for c in cols] for r in train_rows], float), y)
        f = lambda rs: np.clip(m.predict(np.array([[r[c] for c in cols] for r in rs], float)), 0, 1)  # noqa: E731
        f.params = {"intercept": float(m.intercept_), **{c: float(v) for c, v in zip(cols, m.coef_)}}
        return f

    f_med = lambda rs: np.full(len(rs), med)                      # noqa: E731
    f_med.params = {"median": med}
    return {"pred_median": f_med, "pred_age": qr(["age"]), "pred_age_sex": qr(["age", "sex"]),
            "pred_counts": qr(["age", "sex", "missing", "implant", "residual", "pairs"])}


def partial_spearman(y, p, age):
    """Spearman of y and p with age's rank partialled out (Pearson of rank residuals)."""
    from scipy.stats import rankdata
    ry, rp, ra = (rankdata(v) for v in (y, p, age))
    A = np.c_[np.ones_like(ra), ra]
    res = lambda v: v - A @ np.linalg.lstsq(A, v, rcond=None)[0]  # noqa: E731
    return float(np.corrcoef(res(ry), res(rp))[0, 1])


def secondary(rs, pred):
    from scipy.stats import spearmanr
    from sklearn.metrics import cohen_kappa_score, f1_score
    y = np.array([r["y"] for r in rs])
    age = np.array([r["age"] for r in rs])
    lv_true, lv_pred = np.array([r["level"] for r in rs]), level_of(100 * pred / age)
    return {"spearman": round(float(spearmanr(y, pred)[0]), 4),
            "partial_spearman_given_age": round(partial_spearman(y, pred, age), 4),
            "band_kappa_quadratic": round(float(cohen_kappa_score([band(v) for v in y], [band(v) for v in pred],
                                                                  weights="quadratic")), 4),
            "derived_level_macro_f1": round(float(f1_score(lv_true, lv_pred, labels=[1, 2, 3], average="macro",
                                                           zero_division=0)), 4),
            "derived_level_accuracy": round(float((lv_true == lv_pred).mean()), 4)}


def make_split():
    """70/10/20 by patient, stratified on level x band, seed 42. Written once."""
    if SPLIT.exists():
        raise SystemExit(f"REFUSED: {SPLIT} exists; the split is made once")
    rows = meta()
    strata = {}
    for r in rows:
        strata.setdefault((r["level"], band(r["y"])), []).append(r["file"])
    rng = np.random.default_rng(SEED)
    out, counts = {}, {}
    for key in sorted(strata):
        files = [strata[key][i] for i in rng.permutation(len(strata[key]))]
        n = len(files)
        nt, nv = int(np.floor(FRACTIONS["test"] * n + 0.5)), int(np.floor(FRACTIONS["val"] * n + 0.5))
        for i, f in enumerate(files):
            out[f] = "test" if i < nt else "val" if i < nt + nv else "train"
        counts[f"level{key[0]}_band{key[1]}"] = {s: sum(out[f] == s for f in files) for s in FRACTIONS}
    OUT.mkdir(parents=True, exist_ok=True)
    SPLIT.write_text(json.dumps({"seed": SEED, "fractions": FRACTIONS, "stratified_on": "level x band",
                                 "bands": BANDS, "meta_md5": hashlib.md5((DATA / "meta_data.csv").read_bytes())
                                 .hexdigest(), "counts_by_stratum": counts,
                                 "counts": {s: sum(v == s for v in out.values()) for s in FRACTIONS},
                                 "split": dict(sorted(out.items()))}, indent=1) + "\n")
    print(json.dumps({k: v for k, v in json.loads(SPLIT.read_text()).items() if k != "split"}, indent=1))
    return 0


def check():
    ok, info = {}, {}
    rows = meta()
    md5 = hashlib.md5((DATA / "meta_data.csv").read_bytes()).hexdigest()
    s = json.loads(SPLIT.read_text())
    got = {k: sum(v == k for v in s["split"].values()) for k in FRACTIONS}
    files_ok = all((DATA / f"level_{r['level']}" / r["file"]).is_file() for r in rows)
    ok["H1"] = (md5 == META_MD5 == s["meta_md5"] and len(rows) == 988 and files_ok
                and set(s["split"]) == {r["file"] for r in rows} and got == REGISTERED)
    print(f"H1 data: meta md5 {md5}; {len(rows)} patients; images present {files_ok}; split covers every "
          f"patient once; counts {got} -> {'pass' if ok['H1'] else 'FAIL'}")

    t0 = time.time()
    xtr, ytr, rtr = load("train")                                 # never a test image
    xva, yva, rva = load("val")
    ok["H2"] = xtr.shape[1:] == (H, W) and xva.shape[1:] == (H, W) and xtr.dtype == np.uint8
    print(f"H2 images: {len(xtr)} train and {len(xva)} val radiographs letterboxed to {H}x{W} "
          f"in {time.time() - t0:.0f}s -> {'pass' if ok['H2'] else 'FAIL'}")

    toy = [{"age": a, "sex": a % 2, "missing": 0, "implant": 0, "residual": 0, "pairs": 14, "y": 0.005 * a,
            "level": 2}                                           # 100 x 0.005a / a = 0.5 -> level 2
           for a in range(20, 80)]
    p = priors(toy)
    ok["H3"] = (list(level_of([0.0, 0.2499, 0.25, 1.0, 1.0001])) == [1, 1, 2, 2, 3]
                and [band(v) for v in (0.0, 0.149, 0.15, 0.33, 0.331)] == [0, 0, 1, 1, 2]
                and abs(p["pred_age"].params["age"] - 0.005) < 1e-6 and abs(p["pred_median"](toy)[0] - 0.2475) < 1e-9
                and abs(partial_spearman(np.arange(10.), np.arange(10.) ** 2, np.ones(10) + np.arange(10) % 2) - 1)
                < 1e-9 and secondary(toy, np.array([r["y"] for r in toy]))["band_kappa_quadratic"] == 1.0)
    print(f"H3 level cuts, bands, priors and secondary metrics on hand-worked examples -> "
          f"{'pass' if ok['H3'] else 'FAIL'}")

    a8 = json.loads((OUT / "audit_summary.json").read_text())["A8"]
    ok["H4"] = not a8["md5_identical_pairs"] and not a8["close_under_both_pairs"]
    print(f"H4 near-duplicates: audit A8 compared all 988 radiographs pairwise (MD5; pHash <= 6 and "
          f"dHash <= 4): {a8['patients_in_pairs']} patients in a pair -> {'pass' if ok['H4'] else 'FAIL'}")

    t0 = time.time()
    keep = np.arange(64)
    state, h = fit(0, xtr[keep], ytr[keep], xva[:32], yva[:32], max_epochs=1, log=lambda m: None)
    ok["H5"] = state is not None
    info["h5_seconds_64_train_32_val"] = round(time.time() - t0, 1)
    info["h5_device"] = h["device"]
    print(f"H5 loop: one epoch on 64 train radiographs (batch {BATCH}, {h['device']}) ran in "
          f"{info['h5_seconds_64_train_32_val']}s -> {'pass' if ok['H5'] else 'FAIL'} (numbers discarded)")

    pr = priors(rtr)                                              # context only: validation, never test
    info["prior_val_mae"] = {k: round(float(np.abs(f(rva) - yva).mean()), 5) for k, f in pr.items()}
    info["prior_params"] = {k: f.params for k, f in pr.items()}
    print(f"context: prior MAE on validation {info['prior_val_mae']}")
    (OUT / "check_summary.json").write_text(json.dumps({"checks": ok, "counts": got, **info}, indent=2) + "\n")
    return 0 if all(ok.values()) and len(ok) == 5 else 1


def train(seed):
    weights, hist = MODELS / f"seed{seed}_best.pth", MODELS / f"seed{seed}_history.json"
    if seed not in SEEDS:
        raise SystemExit(f"REFUSED: the registered seeds are {SEEDS}")
    if weights.exists() or hist.exists():
        raise SystemExit(f"REFUSED: seed {seed} has been run; a run is not repeated")
    xtr, ytr, rtr = load("train")
    xva, yva, rva = load("val")
    if (len(rtr), len(rva)) != (REGISTERED["train"], REGISTERED["val"]):
        raise SystemExit("train or val is not the registered split")
    print(f"train {len(ytr)} radiographs   val {len(yva)} radiographs   input {H}x{W}")
    MODELS.mkdir(parents=True, exist_ok=True)
    state, h = fit(seed, xtr, ytr, xva, yva)
    torch.save({"model_state_dict": state, "target": "BRAR worst-tooth BL/RL ratio", "input_hw": [H, W]}, weights)
    h.update(seed=seed, sha256=hashlib.sha256(weights.read_bytes()).hexdigest(), pre_registration=PRE_REG,
             torch=torch.__version__, label="BRAR 'Bone resorption': worst-tooth BL/RL ratio, 0-1",
             split="outputs/brar_bone_loss/split.json", train_patients=len(ytr), val_patients=len(yva),
             recipe={"init": "ImageNet ResNet18, fc 512 -> 1", "input": f"whole radiograph letterboxed to {H}x{W}",
                     "lr": LR, "weight_decay": WEIGHT_DECAY, "batch": BATCH, "max_epochs": MAX_EPOCHS,
                     "patience": PATIENCE, "loss": "L1", "rotation_deg": ROTATE,
                     "scheduler": f"ReduceLROnPlateau(min val MAE, {SCHED_FACTOR}, {SCHED_PATIENCE})"})
    hist.write_text(json.dumps(h, indent=2) + "\n")
    print(f"seed {seed}: best validation MAE {h['best_val_mae']} at epoch {h['best_epoch']} of "
          f"{len(h['epochs'])} -> {weights.name}  sha256 {h['sha256'][:12]}")
    return 0


def score():
    rows_file = OUT / "test_rows.json"
    if rows_file.exists():
        raise SystemExit(f"REFUSED: {rows_file} exists; the test pass is made once")
    hist = {s: json.loads((MODELS / f"seed{s}_history.json").read_text()) for s in SEEDS}
    x, y, rs = load("test")
    if len(rs) != REGISTERED["test"]:
        raise SystemExit("test is not the registered split")
    cpu = torch.device("cpu")
    mean, std = torch.tensor(IMAGENET_MEAN).view(1, 3, 1, 1), torch.tensor(IMAGENET_STD).view(1, 3, 1, 1)
    preds = {}
    for s in SEEDS:
        path = MODELS / f"seed{s}_best.pth"
        if hashlib.sha256(path.read_bytes()).hexdigest() != hist[s]["sha256"]:
            raise SystemExit(f"{path} is not the checkpoint its record names")
        model = build_model()
        model.load_state_dict(torch.load(path, map_location=cpu, weights_only=True)["model_state_dict"])
        preds[f"pred_{s}"] = predict(model, x, cpu, mean, std)
    pr = priors(split_rows("train"))
    preds.update({k: f(rs) for k, f in pr.items()})
    heights = {r["file"]: cv2.imread(str(DATA / f"level_{r['level']}" / r["file"]), cv2.IMREAD_GRAYSCALE).shape[0]
               for r in rs}
    out = [{**r, "image_height": heights[r["file"]], **{k: round(float(v[i]), 6) for k, v in preds.items()}}
           for i, r in enumerate(rs)]
    rows_file.write_text(json.dumps({"pre_registration": PRE_REG, "prior_params": {k: f.params for k, f in pr.items()},
                                     "rows": out}) + "\n")
    print(f"{len(out)} rows -> {rows_file.name}")
    return report()


def report():
    saved = json.loads((OUT / "test_rows.json").read_text())
    rs = saved["rows"]
    clusters = [[r] for r in rs]                                  # one radiograph per patient
    flat = lambda cs: [c[0] for c in cs]                          # noqa: E731
    mae_of = lambda arm: (lambda cs: float(np.mean([abs(r[arm] - r["y"]) for r in flat(cs)])))  # noqa: E731
    res = {"pre_registration": PRE_REG, "patients": len(rs),
           "method": f"patient bootstrap, {N_BOOT} resamples, seed {SEED}, percentile; paired differences on "
                     "the same resamples", "label": "BRAR worst-tooth BL/RL ratio (0-1)",
           "prior_params": saved["prior_params"], "arms": {}}
    for arm in ARMS:
        pt, lo, hi, _ = cluster_bootstrap(clusters, mae_of(arm), N_BOOT, np.random.default_rng(SEED))
        res["arms"][arm] = {"mae": round(pt, 5), "mae_ci95": [round(lo, 5), round(hi, 5)],
                            **secondary(rs, np.array([r[arm] for r in rs]))}
    lv = np.array([r["level"] for r in rs])
    train_levels = [r["level"] for r in split_rows("train")]
    maj = max((1, 2, 3), key=train_levels.count)
    res["level_majority_arm"] = {"level": maj, "accuracy": round(float((lv == maj).mean()), 4)}
    for s in SEEDS:
        for other in PRIORS + SECONDARY:
            diff = lambda cs, a=f"pred_{s}", o=other: mae_of(a)(cs) - mae_of(o)(cs)  # noqa: E731
            pt, lo, hi, _ = cluster_bootstrap(clusters, diff, N_BOOT, np.random.default_rng(SEED))
            res[f"seed{s}_minus_{other[5:]}"] = {"mae_difference": round(pt, 5), "ci95": [round(lo, 5), round(hi, 5)],
                                               "upper_below_zero": bool(hi < 0)}
    res["by_image_height_seed42_vs_age_sex"] = {
        str(h): {"patients": len(g), "mae_seed42": round(float(np.mean([abs(r["pred_42"] - r["y"]) for r in g])), 5),
                 "mae_age_sex": round(float(np.mean([abs(r["pred_age_sex"] - r["y"]) for r in g])), 5)}
        for h in sorted({r["image_height"] for r in rs}) for g in [[r for r in rs if r["image_height"] == h]]}
    res["eligible"] = all(res[f"seed{SHIP}_minus_{p[5:]}"]["upper_below_zero"] for p in PRIORS)
    (OUT / "test_summary.json").write_text(json.dumps(res, indent=2) + "\n")
    for arm, a in res["arms"].items():
        print(f"  {arm:14s} MAE {a['mae']:.4f} {a['mae_ci95']}  rho {a['spearman']}  "
              f"partial rho|age {a['partial_spearman_given_age']}  kappa {a['band_kappa_quadratic']}  "
              f"level F1 {a['derived_level_macro_f1']}")
    for k, v in res.items():
        if k.startswith("seed"):
            print(f"  {k}: {v}")
    print(f"eligible: {res['eligible']}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("split", "check", "train", "score", "report"))
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    sys.exit(train(a.seed) if a.step == "train" else
             {"split": make_split, "check": check, "score": score, "report": report}[a.step]())
