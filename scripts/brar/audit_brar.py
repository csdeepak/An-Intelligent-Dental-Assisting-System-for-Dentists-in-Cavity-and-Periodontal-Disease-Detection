#!/usr/bin/env python
"""BRAR audit, read-only. The rules are fixed in outputs/brar_bone_loss/AUDIT_PLAN.md (7fc30cb).

Nothing from the zip is executed; tables are read as data, images as pixels and metadata.
Run with `python -I`, paths as arguments:

    python -I scripts/brar/audit_brar.py listing data/brar/raw/brar_dataset_v3.zip
    python -I scripts/brar/audit_brar.py extract data/brar/raw/brar_dataset_v3.zip data/brar/extracted
    python -I scripts/brar/audit_brar.py audit data/brar/extracted outputs/brar_bone_loss/audit_summary.json \
        --sheets data/brar/audit_sheets [--a7 pass|fail --a7-note "..."]

A7's visual check is made by a person looking at the five contact sheets; until --a7 is given the
verdict reads PENDING. The sheets hold patient images, so they go under data/brar (git-ignored),
never under outputs/ (whitelisted, so *.png there would be tracked).
"""

import argparse
import stat
import sys
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

# AUDIT_PLAN.md section 1: entries that stop the audit.
BAD_EXT = {".exe", ".sh", ".bat", ".cmd", ".ps1", ".py", ".js", ".command", ".app", ".dll",
           ".so", ".dylib", ".jar", ".vbs", ".docm", ".xlsm", ".pptm", ".lnk", ".scr", ".msi"}
MAX_UNCOMPRESSED = 5 * 2**30  # a 468 MB zip of radiographs; anything far larger is not this dataset


def problems(info: zipfile.ZipInfo) -> list[str]:
    p = PurePosixPath(info.filename.replace("\\", "/"))
    out = []
    if p.is_absolute() or info.filename[:1] in "/\\" or (len(info.filename) > 1 and info.filename[1] == ":"):
        out.append("absolute path")
    if ".." in p.parts:
        out.append("'..' component")
    if stat.S_ISLNK(info.external_attr >> 16):
        out.append("symlink entry")
    if p.suffix.lower() in BAD_EXT:
        out.append(f"executable/script type {p.suffix}")
    return out


def listing(zpath: Path) -> list[zipfile.ZipInfo]:
    with zipfile.ZipFile(zpath) as z:
        infos = z.infolist()
    files = [i for i in infos if not i.is_dir()]
    bad = [(i.filename, problems(i)) for i in infos if problems(i)]
    total = sum(i.file_size for i in files)
    ext = Counter(PurePosixPath(i.filename).suffix.lower() or "(none)" for i in files)
    top = Counter(PurePosixPath(i.filename).parts[0] for i in files)
    print(f"{zpath.name}: {len(infos)} entries, {len(files)} files, {total / 2**20:.1f} MB uncompressed")
    print("extensions:", dict(ext.most_common()))
    print("top-level:", dict(top.most_common(10)))
    dirs = Counter(str(PurePosixPath(i.filename).parent) for i in files)
    print("folders (files per folder):")
    for d, n in sorted(dirs.items()):
        print(f"  {n:6d}  {d}")
    small = [i.filename for i in files if PurePosixPath(i.filename).suffix.lower()
             not in {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".dcm"}]
    print("non-image files:", small[:50])
    if total > MAX_UNCOMPRESSED:
        bad.append((str(zpath), [f"uncompressed size {total / 2**30:.1f} GB"]))
    for name, why in bad:
        print("STOP:", name, "--", "; ".join(why))
    print("SAFE" if not bad else f"UNSAFE: {len(bad)} entries")
    return infos if not bad else []


def extract(zpath: Path, out: Path) -> None:
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} exists and is not empty; refusing to extract over it")
    infos = listing(zpath)
    if not infos:
        sys.exit("unsafe zip; not extracted (AUDIT_PLAN.md section 1)")
    out.mkdir(parents=True, exist_ok=True)
    root = out.resolve()
    with zipfile.ZipFile(zpath) as z:
        for i in infos:
            target = (out / i.filename).resolve()
            assert target == root or root in target.parents, i.filename
            z.extract(i, out)
    print(f"extracted {sum(not i.is_dir() for i in infos)} files to {out}")


def level_of(brar):
    """Article / codebook bins: 1 = BRAR < 0.25, 2 = 0.25-1.0, 3 = > 1.0."""
    import numpy as np
    return np.where(brar < 0.25, 1, np.where(brar <= 1.0, 2, 3))


def audit(root: Path, out: Path, sheets: Path, a7: str, a7_note: str) -> None:
    import hashlib
    import json
    import random
    import numpy as np
    import pandas as pd
    from PIL import Image
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "eval"))
    from dentex_near_duplicates import hashes  # pHash + dHash, the repo's H4 helper

    s, stops = {"source": "data/brar/extracted (Figshare 30155974 v3 zip, md5 4df0368a88f23f403958e6b371057f11)",
                "plan": "outputs/brar_bone_loss/AUDIT_PLAN.md (7fc30cb)"}, []
    meta = pd.read_csv(root / "meta_data.csv")
    s["columns"] = list(meta.columns)
    imgs = {p.name: p for p in sorted(root.glob("level_*/*"))}
    folder = {n: int(p.parent.name.split("_")[1]) for n, p in imgs.items()}
    fn, age, sex = meta["File name"], meta["Age"], meta["Gender"]
    ratio, brar, lvl = meta["Bone resorption"], meta["Bone resorption Age"], meta["Level"]

    # A1 counts and join
    n = len(meta)
    joins = fn.map(lambda f: f in imgs)
    s["A1"] = {"patient_rows": n, "images": len(imgs), "article_patients": 1104,
               "rows_joining_one_image": int(joins.sum()), "duplicate_file_names": int(fn.duplicated().sum()),
               "images_without_row": len(set(imgs) - set(fn))}
    if (n - joins.sum()) + fn.duplicated().sum() > 0.01 * n:
        stops.append("A1")

    # A2 patient fields
    bad_age = ~age.between(18, 99) | (age != age.round())
    # The codebook says "M"/"F"; the release codes Gender 0/1 with no key. The first run (24 Nov,
    # outputs/brar_bone_loss/audit_run1_stdout.log) stopped here because this line expected {1, 2} -- a guess of this
    # script's, not a rule of the plan. A2 now asks for one of exactly two codes, none missing.
    two_codes = sex.dropna().nunique() == 2
    bad_sex = sex.isna() | ~sex.isin(sex.dropna().unique()[:2]) if two_codes else pd.Series(True, index=sex.index)
    s["A2"] = {"age_out_of_range_or_noninteger": int(bad_age.sum()), "gender_values": sex.value_counts().to_dict(),
               "gender_note": "coded 0/1 in the release, M/F in the codebook; which is which is not stated",
               "age_min_median_max": [int(age.min()), float(age.median()), int(age.max())]}
    if bad_age.sum() + bad_sex.sum() > 0.01 * n:
        stops.append("A2")

    # A3 identities (per-tooth bl_mm / rl_mm are not in the release, so only the patient-level ones apply)
    pct = np.isclose(brar, 100 * ratio / age, rtol=1e-6, atol=1e-8)
    frac = np.isclose(brar, ratio / age, rtol=1e-6, atol=1e-8)
    lv_ok = lvl.to_numpy() == level_of(brar.to_numpy())
    fold_ok = fn.map(folder).to_numpy() == lvl.to_numpy()
    s["A3"] = {"brar_eq_100_ratio_over_age": int(pct.sum()), "brar_eq_ratio_over_age": int(frac.sum()),
               "level_eq_binned_brar": int(lv_ok.sum()), "folder_eq_level": int(fold_ok.sum()),
               "brar_on_a_cut_point": int(np.isin(brar.round(9), [0.25, 1.0]).sum()), "rows": n,
               "per_tooth_identities": "not applicable: no per-tooth columns released"}
    if n - max(pct.sum(), frac.sum()) > 0.01 * n or n - lv_ok.sum() > 0.01 * n or n - fold_ok.sum() > 0.01 * n:
        stops.append("A3")

    # A4 scale
    scale = "percent (BRAR = 100 x ratio / age)" if pct.sum() > frac.sum() else "fraction" if frac.sum() else "undecided"
    s["A4"] = {"ratio_min_max": [float(ratio.min()), float(ratio.max())], "brar_scale": scale}
    if scale == "undecided":
        stops.append("A4")

    # A5 per-tooth values
    s["A5"] = {"tooth_level_columns": [c for c in meta.columns if "tooth" in c.lower()],
               "teeth_with_bl_mm_per_patient": 0,
               "note": "the release has one row per patient; no tooth_id, bl_mm, rl_mm or per-tooth ratio"}

    # A6 missing target
    s["A6"] = {"ratio_missing": int(ratio.isna().sum())}
    if ratio.isna().sum() > 0.10 * n:
        stops.append("A6")

    # A7 metadata of every image; visual check of 30 (seed 42) recorded by the auditor via --a7
    text_tags, sizes, modes, comments, height = {}, {}, {}, 0, {}
    for name, p in imgs.items():
        with Image.open(p) as im:
            sizes[im.size] = sizes.get(im.size, 0) + 1
            height[name] = im.size[1]
            modes[im.mode] = modes.get(im.mode, 0) + 1
            comments += bool(im.info.get("comment"))
            for k, v in im.getexif().items():
                text_tags[k] = text_tags.get(k, 0) + 1
    pick = random.Random(42).sample(sorted(imgs), 30)
    sheets.mkdir(parents=True, exist_ok=True)
    for k in range(5):
        tiles = [Image.open(imgs[f]).convert("L").resize((1000, 500)) for f in pick[6 * k: 6 * k + 6]]
        sheet = Image.new("L", (2000, 1500))
        for j, t in enumerate(tiles):
            sheet.paste(t, ((j % 2) * 1000, (j // 2) * 500))
        sheet.save(sheets / f"a7_sheet_{k}.png")
    s["A7"] = {"exif_tag_counts": {str(k): v for k, v in text_tags.items()}, "jpeg_comments": comments,
               "visual_sample_seed42": pick, "visual_result": a7, "visual_note": a7_note}
    if a7 == "fail":
        stops.append("A7")

    # A8 near-duplicates: MD5 copies; pairs with pHash <= 6 and dHash <= 4 (train_caries_severity_v2 H4)
    names = sorted(imgs)
    h = [hashes(imgs[f]) for f in names]
    ph = np.array([x[1] for x in h]); dh = np.array([x[2] for x in h])
    d_ph = (ph[:, None, :] != ph[None, :, :]).sum(-1); d_dh = (dh[:, None, :] != dh[None, :, :]).sum(-1)
    iu = np.triu_indices(len(names), 1)
    md5 = [(names[i], names[j]) for i, j in zip(*iu) if h[i][0] == h[j][0]]
    both = [(names[i], names[j], int(d_ph[i, j]), int(d_dh[i, j])) for i, j in zip(*iu)
            if d_ph[i, j] <= 6 and d_dh[i, j] <= 4]
    in_pairs = {x for p in md5 + both for x in p[:2]}
    s["A8"] = {"md5_identical_pairs": md5, "close_under_both_pairs": both, "patients_in_pairs": len(in_pairs)}
    if len(in_pairs) > 0.01 * n:
        stops.append("A8")

    # A9 descriptive, for disclosure
    nz = ratio[ratio > 0]
    s["A9"] = {"ratio_zero": int((ratio == 0).sum()), "ratio_one": int((ratio == 1).sum()),
               "mean_age_by_level": {int(k): round(float(v), 2) for k, v in age.groupby(lvl).mean().items()},
               "nonzero_ratio_percentiles_1_5_10_25_50_75_95": [round(float(nz.quantile(q)), 4) for q in
                                                               (.01, .05, .10, .25, .50, .75, .95)],
               "level_counts": {int(k): int(v) for k, v in lvl.value_counts().sort_index().items()},
               "ratio_zero_by_level": {int(k): int(v) for k, v in lvl[ratio == 0].value_counts().sort_index().items()},
               "aap_like_bands_lt15_15to33_gt33": [int((ratio < .15).sum()), int(ratio.between(.15, .33).sum()),
                                                   int((ratio > .33).sum())],
               "diagnosis_or_ethics_fields": [c for c in meta.columns if any(w in c.lower() for w in
                                                                              ("diag", "ethic", "site", "hospital"))]}
    # A10 image format
    s["A10"] = {"sizes": {f"{w}x{hh}": v for (w, hh), v in sorted(sizes.items(), key=lambda x: -x[1])},
                "modes": modes, "extensions": sorted({p.suffix.lower() for p in imgs.values()}),
                # export format vs label: a model could read the format (A7 note), so record how it splits
                "level_by_image_height": {int(h): {int(k): int(v) for k, v in lvl[fn.map(height) == h].value_counts()
                                                   .sort_index().items()} for h in sorted(set(height.values()))},
                "ratio_zero_by_image_height": {int(h): int(((fn.map(height) == h) & (ratio == 0)).sum())
                                               for h in sorted(set(height.values()))}}

    s["stops"] = stops
    s["verdict"] = ("STOP: " + ", ".join(stops)) if stops else ("PENDING A7 visual check" if a7 == "pending" else "PASS")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(s, indent=1, default=str) + "\n")
    print(json.dumps({k: v for k, v in s.items() if k not in ("A7", "A8")}, indent=1, default=str))
    print("A7", {k: v for k, v in s["A7"].items() if k != "visual_sample_seed42"})
    print("A8", {"md5_identical_pairs": len(md5), "close_under_both_pairs": both, "patients_in_pairs": len(in_pairs)})


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("listing"); a.add_argument("zip", type=Path)
    b = sub.add_parser("extract"); b.add_argument("zip", type=Path); b.add_argument("out", type=Path)
    c = sub.add_parser("audit"); c.add_argument("root", type=Path); c.add_argument("out", type=Path)
    c.add_argument("--sheets", type=Path, required=True, help="where A7 contact sheets go (git-ignored)")
    c.add_argument("--a7", choices=["pending", "pass", "fail"], default="pending")
    c.add_argument("--a7-note", default="")
    args = ap.parse_args()
    if args.cmd == "listing":
        sys.exit(0 if listing(args.zip) else 1)
    if args.cmd == "extract":
        extract(args.zip, args.out)
    else:
        audit(args.root, args.out, args.sheets, args.a7, args.a7_note)


if __name__ == "__main__":
    main()
