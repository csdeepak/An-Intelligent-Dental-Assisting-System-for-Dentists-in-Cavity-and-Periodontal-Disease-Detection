# BRAR — audit plan and decision rules, fixed before the data is opened

**Written 24 Nov 2026 and committed before the BRAR zip was downloaded.** It records what the
audit checks, when it stops, and which experiment each outcome leads to. It exists so that what
the audit shows cannot steer the choice of target afterwards. It is not the pre-registration of
a training run; that is written after the audit, only if the audit passes, and it may not loosen
anything here.

Decided by a three-seat council on 24 Nov 2026 (methodology, feasibility, clinical claims; 3 of 3
on the target), on the decision owner's request to "progress with BRAR". The decision owner
approved the download the same day.

## 0. The dataset, as known before opening

- Xia et al., "BRAR-anchored multimodal dataset of panoramic radiographs for periodontal bone
  resorption grading", *Scientific Data* 13:89 (15 Dec 2025), DOI 10.1038/s41597-025-06400-y.
  One hospital (Shanghai Stomatological Hospital, Fudan University), one device (DEXIS OC200D).
- Figshare 10.6084/m9.figshare.30155974 v3, CC BY 4.0. The zip is 467.6 MB.
- The article: 1,104 patients, 1,104 panoramic radiographs. Bone loss (BL, CEJ to alveolar crest)
  "for the tooth with the greatest loss"; root length (RL, CEJ to apex) of the same tooth;
  BRAR = (BL/RL)/age; grades 1 / 2 / 3 at BRAR < 0.25 / 0.25–1.0 / > 1.0. Three junior
  periodontists and two senior adjudicators; Cohen's kappa 0.88 on 50 images.
- The codebook (`BRAR_codebook_v1.0.xlsx`) lists per-tooth `bl_mm`, `rl_mm`, `bl_rl_ratio` and a
  patient-level `max_bl_rl_ratio` ("across all teeth"). The protocol PDF says BL was measured
  only on the worst tooth, and still carries template text ("[Your Institution]"). **The two
  disagree.** The article is the citable source.
- **Scale.** If `bl_rl_ratio` is a fraction, BRAR is at most 1/18 ≈ 0.056 and every patient is
  grade 1. The 0.25 / 1.0 cut points match the indirect-evidence rule of the 2017 AAP/EFP
  periodontitis *Grade* (% bone loss ÷ age; Tonetti et al. 2018), which needs the ratio in
  percent. On that reading the BRAR grade is a rate-of-progression index, not severity and not
  Stage.

## 1. How the files are handled

- Downloaded to the main checkout's `data/brar/raw/` (git-ignored as `data/brar`), symlinked into
  worktrees. MD5 checked against Figshare's `computed_md5` before extracting. **Stop** on a
  mismatch.
- The zip listing is read before extraction. **Stop** on an absolute path, a `..` component, a
  symlink entry, or any executable or script file (`.exe .sh .bat .ps1 .py .js .command .app`,
  or a macro-enabled Office file). Those would be data the audit does not need.
- Nothing from the zip is executed. Tables are read as data (pandas / openpyxl); images are read
  as pixels and metadata only. All Python that reads them runs with `python -I`.

## 2. What the audit checks

| # | Check | Stop if |
|---|---|---|
| A1 | Counts: images, patient rows, tooth rows; every patient joins to exactly one image | more than 1% of patients (11) do not join to exactly one image |
| A2 | `patient_id` unique; `age` 18–99; `sex` M/F | more than 1% of patients fail |
| A3 | Identities: `bl_rl_ratio` = `bl_mm`/`rl_mm`; `max_bl_rl_ratio` = maximum over that patient's teeth (where per-tooth values exist); `brar` = `max_bl_rl_ratio`/`age` (or ×100 on the percent reading); `severity_grade` = `brar` binned at 0.25 / 1.0. Tolerance: the rounding of the stored values | any identity fails on more than 1% of the rows it applies to |
| A4 | Scale of the ratio: fraction or percent, decided from A3 and the value range | it cannot be decided |
| A5 | Teeth per patient carrying `bl_mm`; which tooth (FDI) was measured | — (it decides the branch, §3) |
| A6 | `max_bl_rl_ratio` missing | more than 10% of patients |
| A7 | Burned-in text or drawn annotation: image metadata (EXIF / DICOM tags) for every image, and a visual check of 30 images drawn with seed 42, for age, date, name or measurement lines | age, date or drawn measurements appear and cannot be masked by a fixed crop |
| A8 | Near-duplicates: MD5 copies, and pairs close under both perceptual hashes (`scripts/eval/dentex_near_duplicates.py`'s rule) | more than 1% of patients are in such a pair (fewer are kept together in one split) |
| A9 | Descriptive only, for disclosure: the ratio's lowest percentiles (if they sit near 10–15%, "bone loss" includes the normal 1–2 mm CEJ–crest gap); grade and AAP-band counts; any diagnosis column, ethics or institution statement in the zip | — |
| A10 | Image sizes and format | — |

The audit computes no model output and builds no split. Label distributions are summarised once
here, before any split exists; the band edges below are fixed in advance, so seeing them does
not move them.

## 3. Decision tree

1. **Any stop in §1 or §2 →** no training. A results-log entry says BRAR was obtained and not
   trained on, and why. No BRAR number appears anywhere.
2. **All checks pass →** pre-register **Target B**:
   - the patient's worst-tooth radiographic bone loss (`max_bl_rl_ratio`, in its stored unit),
     predicted from the whole panoramic radiograph alone (no age, no sex given to the model);
   - primary metric: mean absolute error on held-out patients;
   - image-blind priors fitted on training patients only: the training median; a median
     regression on age; a median regression on age and sex;
   - eligibility: seed 42's MAE minus each prior's MAE has a 95% upper bound below zero
     (paired patient-level bootstrap, 10,000 resamples, seed 42).
3. **Ratio is in percent →** the BRAR grade is a **secondary** result, derived as the model's
   predicted ratio ÷ the patient's recorded age, binned at 0.25 / 1.0, against the majority class
   and an age-only prior. The grade is never predicted directly from the image (the image carries
   signs of age).
4. **Ratio is a fraction →** the grade collapses to one class and is dropped; Target B only.
5. **Per-tooth values exist** (on at least 70% of present teeth in at least 80% of patients) →
   still Target B now. A per-tooth model is logged for a journal version only, and only with a
   hand-verified FDI subset: BRAR has no tooth boxes, so labels would be attached through this
   pipeline's own numbering, which has never been checked on BRAR.
6. **Bands.** Radiographic bands < 15% / 15–33% / > 33% (the Stage descriptors) are reported
   descriptively, with weighted kappa. If any band has fewer than 25 test patients, it is not
   reported separately. MAE stays primary either way.

## 4. Fixed now, for any pre-registration that follows

- Split by patient, 70 / 10 / 20, stratified, seed 42, written to JSON before training.
- Three seeds (42, 43, 44), each trained once; seed 42 is the candidate. One test pass.
- **Forbidden:** re-scoring the test split; training a seed twice; tuning on test or moving cut
  points; giving the model age or sex; ensembles; any Ningxia data; comparing with the published
  63.3% (a different split and task); any per-tooth claim; any pipeline, report-schema or demo
  field. Adoption into the pipeline is not a goal of this experiment.
- **Names.** "Worst-tooth radiographic bone loss" and "bone-loss-to-age index". Never "severity",
  "AAP Stage", "AAP Grade", "detects / diagnoses / stages / grades periodontitis", "validated",
  or "Stage 4". It is a separate experiment, not Stage 4 retrained; Stage 4a stays an abnormality
  flag.
- **Where it goes.** Capstone report and a journal version, in a section of its own. The six-page
  conference cut carries no BRAR number.
