# Pre-registration — BRAR Target B: worst-tooth radiographic bone loss from the whole panoramic radiograph

Written 24 November 2026, after the audit (`audit_summary.json`, `b8a387d`) and before any model
has been trained under this protocol. **The commit that adds this file, together with
`scripts/brar/train_brar_bone_loss.py`, `split.json` and `check_summary.json`, is the record of
when.** Training and the one test pass in §5 also need the decision owner's go, given after the
commit. Nothing is trained before that commit.

It follows `AUDIT_PLAN.md` (`7fc30cb`), written before the data was opened. Nothing here loosens
it.

## 0. Compact

| | |
|---|---|
| **Goal** | Test whether a model reading only the panoramic radiograph estimates the bone loss at a patient's worst tooth better than age and sex do |
| **Why** | The project's Stage 4 is an abnormality flag trained on Tufts masks, not a periodontal label (`PAPER_MATERIAL.md` §8.28, §8.33). "A periodontal claim needs a periodontal label." BRAR is the only open periodontal label on panoramic radiographs this project may train on. The Ningxia periodontitis split is locked |
| **Decision owner** | The user. On 24 Nov 2026 they asked to "progress with BRAR", approved the download, and said "Yes, pre-register". A three-seat council chose the target (3 of 3) |
| **What the label is** | BRAR's "Bone resorption": bone loss divided by root length (CEJ to crest over CEJ to apex), at the patient's most affected tooth, interproximal sites only. Measured on the radiograph by periodontists (three junior, two senior adjudicating; kappa 0.88 on 50 images, per the article). A fraction from 0 to 1 |
| **What it is not** | Not a periodontitis diagnosis, AAP/EFP Stage or Grade (those need clinical attachment loss, tooth loss, complexity and risk factors). Not per tooth. Not the BRAR level, which divides by age (secondary only, §5) |
| **Default change** | **None, under any outcome.** This is a paper and capstone-report experiment. It adds no pipeline stage, report field or demo output, and it is not "Stage 4 retrained" |

## 1. Data

- **Release:** Figshare `10.6084/m9.figshare.30155974` v3, CC BY 4.0. Zip MD5
  `4df0368a88f23f403958e6b371057f11`; `meta_data.csv` MD5 `146769878e2362fdca14922508d30fcd`.
  Local copy in the main checkout's `data/brar/extracted/`, git-ignored.
- **Patients:** 988, one radiograph each. The article reports 1,104; 116 are not in the release.
  The audit found no missing label, no duplicate and no burned-in text (`audit_summary.json`).
  **No exclusions.** The 143 exact zeros and the 17 ratios of exactly 1.0 stay in.
- **Split** (`split.json`, made by the script's `split` step on 24 Nov):
  - patient level, 70 / 10 / 20, seed 42;
  - stratified on released level (1–3) × band (< 0.15 / 0.15–0.33 / > 0.33);
  - within each stratum, a seeded permutation, with test and validation sizes rounded half up.

  | Split | Patients | Role |
  |---|---|---|
  | train | 692 | fit, and fit the priors |
  | val | 99 | select the epoch |
  | test | 197 | **the one test pass** |

  Test bands < 0.15 / 0.15–0.33 / > 0.33: 39 / 81 / 77. Test levels 1 / 2 / 3: 34 / 112 / 51.
  Per-stratum counts are in `split.json`.

## 2. Recipe

The recipe of the Stage-4a, 4b and 3b retrains (`scripts/tufts/train_bone_loss_v2.py`), adapted
to one regression output on a whole radiograph. The adaptations are fixed now and were not
tuned. The only runs before this commit were H5's discarded epoch on 64 training images.

| | |
|---|---|
| Model | ResNet18, ImageNet weights, fc 512 → 1 |
| Input | The whole radiograph read in grey and letterboxed to **1024 × 512**: aspect kept, centred, zero padding, `INTER_AREA`. The grey is repeated to three channels with ImageNet normalisation (`to_batch`, as in training and scoring) |
| Optimiser | Adam, lr 1e-4, weight decay 1e-4, **batch 16** (32 in the crop recipe, halved for a roughly 10× larger input) |
| Loss | **L1** on the ratio. Validation and test predictions are clipped to [0, 1] |
| Augmentation | Horizontal flip; rotation within **±5°** (the crop recipe's 10°, halved for a whole radiograph); brightness ×[0.8, 1.2]; contrast ×[0.9, 1.1] |
| Schedule | ReduceLROnPlateau on validation MAE (0.5, patience 5); early stop after 10 epochs without gain; at most 50 epochs |
| Checkpoint | Best validation MAE |
| Seeds | **42, 43, 44**, each run once. **Seed 42 is fixed now as the candidate**; 43 and 44 show the spread |
| Device | MPS (Apple M4 Pro, not bit-reproducible), else CPU. Test scoring on CPU |
| Never given to the model | Age, sex, or any column of `meta_data.csv` |

## 3. What has already been seen

- **Label distributions,** from the audit (A9, before the split): levels, bands, zeros and
  percentiles. The band edges were fixed in `AUDIT_PLAN.md` before the download.
- **Thirty radiographs** (seed 42 sample, any split) were viewed for burned-in text, without
  labels. Every radiograph was opened for metadata, size and hashing.
- **The split counts** in §1.
- **The priors' MAE on validation** (`check_summary.json`), as context: median 0.182, age 0.154,
  age and sex 0.155, the counts arm 0.153. These are validation figures; no prior has been
  scored on test.
- **No model has predicted on any BRAR radiograph,** except H5's one discarded epoch on 64
  training and 32 validation images.

## 4. Harness checks, before any training

`python -I scripts/brar/train_brar_bone_loss.py check`, run on 24 Nov 2026. All five pass
(`check_summary.json`, `check_stdout.log`).

- **H1, data and split.** `meta_data.csv` is the audited file (MD5 above); 988 patients; every
  image is present; the split covers every patient exactly once; its counts are 692 / 99 / 197.
- **H2, images.** Every train and validation image letterboxes to 512 × 1024 uint8. No test
  image is read.
- **H3, hand-worked examples.** Level cut points and band edges at their boundaries; a median
  regression recovering a known slope; the training median; partial Spearman; band kappa.
- **H4, near-duplicates.** The audit's A8 compared all 988 radiographs pairwise (MD5, and pHash
  ≤ 6 with dHash ≤ 4) and found none, so no pair can cross the split. A second radiograph of the
  same patient is not detectable this way. BRAR has one per patient.
- **H5, loop.** One epoch on 64 training radiographs, at batch 16 on MPS, runs (numbers
  discarded).

## 5. Evaluation — the test split, once

`python -I scripts/brar/train_brar_bone_loss.py score`, after all three seeds are trained. It
refuses a second run.

**Arms**, each predicting the ratio for the 197 test patients:

| Arm | What it is | Role |
|---|---|---|
| seed 42, 43, 44 | The three runs | 42 is the candidate |
| Median | The training median, for everyone | registered prior |
| Age | Median regression of the ratio on age, fitted on train | registered prior |
| Age + sex | Median regression on age and sex (coded 0 / 1), fitted on train | registered prior |
| Counts | Median regression on age, sex, missing teeth, implants, residual roots and functional pairs (the release's tooth counts), fitted on train | **secondary, never deciding**: does the image model do more than count lost teeth? |

All priors are image-blind and clipped to [0, 1].

**Primary metric:** mean absolute error of the ratio over the test patients, with a patient
bootstrap interval (10,000 resamples, seed 42, percentile). Each radiograph is one patient. The
paired difference, seed minus prior, is computed on the same resamples, for every seed against
every prior.

**Secondary, never deciding:**

- Spearman's rho, prediction against truth.
- **Partial Spearman given age:** rank residuals on age's rank. Is the model reading age?
- Quadratic-weighted kappa on the bands.
- **The derived BRAR level:** the predicted ratio × 100 ÷ the recorded age, binned at 0.25 and
  1.0. Macro-F1 and accuracy for every arm, plus the accuracy of the majority training level.
  The level is never predicted from the image directly.
- **MAE by image height,** which is also by export format: one format carries a visible footer
  (audit A7). Seed 42 against age and sex.

## 6. The rule, fixed now

- **Eligible** if, on the test split, **seed 42's MAE minus each of the three registered
  priors** (median, age, age + sex) has a 95% interval whose **upper bound is below zero**.
- Seeds 43 and 44 are reported whatever happens. If either one's MAE point estimate is above any
  registered prior's, this is said beside the result.
- The counts arm does not enter the rule. If seed 42 does not beat it, this is said beside the
  result.
- **Eligible** permits the §8 eligible wording in the capstone report and a journal version. It
  changes no default, adds nothing to the pipeline, and is not a clinical validation.
- **Not eligible** is reported as a negative result in the §8 wording. There is no rerun, and no
  other seed, metric, resolution or recipe.

## 7. What this does not do

- No Ningxia data.
- No change of target, split, recipe, input size, seed, metric, prior or rule after this commit.
- No choice between seeds after the test.
- No ensemble.
- No age, sex or table column given to the model.
- No per-tooth model, and no per-tooth claim.
- No pipeline stage, report-schema field or demo output.
- No comparison with the article's published 63.3% three-class accuracy, which used a different
  split and task.
- No number in the six-page conference cut (council, 3 of 3).

## 8. How the result is to be worded, fixed now

**Eligible:**

> "On 197 held-out patients from one hospital and one device (BRAR, Xia et al. 2025), a ResNet18
> reading only the panoramic radiograph estimated radiographic bone loss at the most affected
> tooth (as a fraction of root length) with MAE X [lo, hi], against Y [lo, hi] for a median
> regression on age and sex (difference D [lo, hi]). Two further runs gave … The label is
> radiographic and patient-level; it is not a periodontitis diagnosis, stage or grade."

**Not eligible:**

> "On 197 held-out patients from one hospital and one device (BRAR), a ResNet18 reading only the
> panoramic radiograph did not estimate worst-tooth radiographic bone loss better than [the prior
> it failed against] (MAE X [lo, hi] vs Y [lo, hi]; difference D [lo, hi])."

This is the paper's image-blind argument on a second disease. It does not blame the data, and it
does not reach for another seed or metric.

**Never, under any outcome:**

- "detects", "diagnoses", "stages" or "grades" periodontitis;
- "AAP Stage" or "AAP Grade" for the model;
- "severity";
- "per-tooth";
- "validated", "generalises" or "clinical";
- "Stage 4 detects bone loss";
- "beats the published 63.3%".

Stage 4a stays an abnormality flag whatever this shows.

**Every write-up discloses:**

- one hospital and one device;
- 988 of the article's 1,104 patients released;
- 143 patients entered as exactly 0;
- the export-format footer.

## 9. Forbidden

- Re-running `score`, or training a seed twice.
- Reading a test image in `split`, `check` or `train`.
- Changing §1–§8 after the commit.
- Any Ningxia data.

## 10. Outputs and logging

- **Weights:** `models/21_brar_worst_tooth_bone_loss/seed{42,43,44}_best.pth`. All local, none in
  git (`.gitignore`): this is not a pipeline model.
- **Training records:** `seed*_history.json`, tracked, each with its sha256.
- **Outputs:** `outputs/brar_bone_loss/` holds:
  - `split.json` and `check_summary.json`;
  - `train_seed*.log`;
  - `test_rows.json` and `test_summary.json`;
  - `score_stdout.log`.
- **Docs:** one `RESULTS_LOG` entry for the training and the test pass, plus:
  - `model_metrics.md`, a BRAR table marked "not a pipeline model";
  - `PAPER_MATERIAL.md` §8;
  - `transfer.md`;
  - a `run_summary.txt` in the model folder.

## 11. Amendment, 7 December 2026: placement only, made after the test pass

§9 forbids changing §1–§8 after the commit, so their text above stays as committed. This section
is the whole amendment.

- **What changes.** The last line of §7, "No number in the six-page conference cut (council, 3 of
  3)", no longer holds. The six-page conference version may report:
  - the registered result, in the §8 eligible wording;
  - the analysis in `posthoc_2026-12-06.json`, labelled as post hoc and exploratory.
- **When and by whom.** 7 December 2026, by the decision owner. The 6 December publication
  council recommended it 2 to 1 (`docs/results/RESULTS_LOG.md` 2026-12-06). The test pass
  (`e2e1c52`, 24 November) came first, so this was decided knowing the result.
- **Why.** The department guidelines of 6 December 2026 allow one reimbursed paper per team and
  forbid sending the same work to two venues at once. A separate BRAR paper under review beside
  the conference paper would overlap with it. Without the result, the bone-loss half of the six
  pages carries only negative results.
- **What does not change.** Everything else stays fixed:
  - the target, split, recipe, seeds, metric, priors and the §6 rule, and its outcome;
  - the §8 wording and its "never" list;
  - §9 and §10.

  Nothing is re-run. Seed 42 stays the reported model, and the model stays outside the pipeline.
- **Disclosure.** Any write-up that uses the six-page placement says the placement was changed
  after the test, and points here.
