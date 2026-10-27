# 2026-10-27 — Repo revisit: the paper's central intervals were never saved; five defects closed

**Session goal:** one line — cold-start re-orientation after a ~7-week gap, verify the handed-over
state against the working tree, and fix the highest-value unblocked defect found.

## What was done

- **Self-brief and state check.** Read `transfer.md`, the 30 Sep RCE session file and the 7 Sep
  `RESULTS_LOG` entries. Found: (a) the 30 Sep mentor draft is **staged but never committed**
  (`paper/paper.md`, `paper/ieee/`, `paper/figures_rce/`, `.gitignore`, `transfer.md`), including
  LaTeX byproducts that should not be committed; (b) `transfer.md`'s body still said bone-loss crops
  were "irreproducible / radiographs absent" and Docker "not attempted", both superseded on 7 Sep —
  only the top banners had been updated; (c) the ISBI 2027 deadline (26 Oct) passed yesterday with
  no submission recorded.
- **Checks green** once run on the right interpreter: `pytest` 174 passed, `verify_invariants.py`
  all hold, `verify_paper_numbers.py` 127/127. The first attempt failed at import because Git Bash's
  `python` is msys64 3.11 with no numpy — an environment artefact, now noted in `transfer.md` §8.
- **Verified each of the five defects the RCE draft flagged** against artefacts, then fixed them:
  1. Three constant-minus-pipeline intervals (Table cohorts) had **no saved artefact**; two had been
     run at 5,000 resamples, one unrecorded. Wrote `scripts/eval/constant_vs_pipeline_ci.py` (reuses
     `bootstrap_ci.paired_bootstrap`), saved `outputs/constant_vs_pipeline_ci/constant_vs_pipeline_ci.json`
     at 10,000 / seed 42. Point estimates reproduce exactly; only Ningxia's lower bound moved
     (−4.88 → −4.75 pp). `.gitignore` exception added so it is trackable.
  2. "All CIs 10,000 / seed 42" was false for two more families: caries-gate AP (2,000, per its own
     `ci_method` field) and C4 abstention (1,000, seed 0 — re-run to scratch, output identical).
     `main.tex` §Statistical analysis now states both exceptions.
  3. "External periodontal sensitivity carries no interval" contradicted §Results (it has one since
     4 Sep). Rewrote the paragraph to the three quantities that truly lack one.
  4. Molar mechanism (72.0% / 60.2%) was stated for "every CariesXrays lesion"; it was a 300-image /
     859-lesion sample with no artefact. Scoped in `main.tex`; `[UNVERIFIED]` in `PAPER_MATERIAL.md`.
  5. `model_metrics.md` 0.207 → 0.206 (1,997/9,672, double-rounded). Tufts 149 vs 143: both right —
     six test images (118, 339, 417, 501, 528, 974) have zero objects in `teeth_bbox.json`.
- **Propagated** to `main.tex` (recompiled: 14 pp, 0 errors, 0 undefined refs), `model_metrics.md`,
  `PAPER_MATERIAL.md` (§8.10, §8.14, §8.15, §8.25, §9), `docs/paper/SUBMISSION_TODO.md`,
  `scripts/eval/README.md`, `RESULTS_LOG.md` (2026-10-27), and `transfer.md` (header, §1, §2.2,
  §2.3, §2.5, §2.7, §3, §5, §8). `verify_paper_numbers.py` gained five assertions → **132/132**.
- **Commits (on the user's instruction, not pushed):** the 30 Sep mentor draft as `3cc15fe`
  (`docs:`), with its LaTeX byproducts (`paper/ieee/main.{aux,log,out,blg}`, `main_pdf*.txt`)
  unstaged and gitignored; then this session's work as one `fix:` commit on top of it.

## Decisions made

- **Regenerate rather than just re-word the paired CIs.** The per-image records already existed for
  all three cohorts, so making the claim true and traceable cost seconds of CPU; re-wording around a
  missing artefact would have left the paper's central verdicts unbacked.
- **State the two other resample exceptions rather than re-run them at 10,000.** Re-running would
  change printed digits in the calibration and abstention results — that is a new result and gets its
  own entry if wanted; the honest minimum was to make the methods sentence true.
- **Did not regenerate the molar mechanism.** It needs per-lesion tooth mapping that no saved output
  carries (a ~1 h CPU re-run over 1,500 images). Scoped and flagged instead.
- **Did not change the seven Tufts scripts' `_repo_archive/datasets_workspace` defaults.** Swapping a
  default image directory without a frame check is exactly how the 6 Sep wrong-frame corpus happened.
  Recorded as an open item.
- **Left superseded drafts and dated panel HTML alone** (`docs/paper/manuscript.md`,
  `docs/REVIEW*_PANEL*.html`, `docs/TEAM_HANDBOOK.html`) — they carry the old Ningxia interval but are
  snapshots, not maintained documents.

## Open questions

- **This whole revisit ran on a stale base — found only at commit time.** Local `main` (base
  `fc811ca`, 7 Sep) is **42 commits behind `origin/main`** (`508c963`, 15 Oct, gunadeep19; fetched
  27 Oct, nothing newer). Origin rebuilt `main.tex` under a Stage-1 detector switch, saved
  pre-registered paired CIs in `outputs/caries_intervals/`, retrained and adopted Stage 4a, and
  rewrote `transfer.md`. Against origin: the paired-CI regeneration and molar-scope fix are
  superseded/moot, the periodontal "no interval" fix is already done; still needed there —
  `model_metrics.md` 0.207 → 0.206, `PAPER_MATERIAL.md` §8.15 2,000 resamples, the abstention
  CIs' 1,000 / seed 0 exception, and the "two classifier branches" wording (caries-gate AP has a
  CI). Lesson for the next cold start: run `git fetch` and `git rev-list --left-right --count
  origin/main...HEAD` **before** reading `transfer.md` — this clone's snapshot was itself stale.

- Should the caries-gate AP and C4 abstention CIs be re-run at 10,000 / seed 42 so the methods
  section needs no exceptions? Cheap (CPU), but changes printed digits.
- Keep the molar-mechanism figures in the manuscript (after saving an artefact over the 1,500 draw) or
  drop them? They support the "property of the cohort" argument but are currently [UNVERIFIED].
- `validate_fdi_assignment_tufts.py`'s leak check returns empty on this clone because its default
  image dir is absent; the published artefact was produced on the macOS clone, where `590` was
  excluded. Should the defaults gain a fallback to `Radiographs_upright_fixed` (after a frame check)?
- Bone-loss full macro-F1 re-check still waits on 565 negative crops from the Drive (`val/0` 934/1,499).

## Next steps

1. Push `main` when ready (two local commits ahead: `3cc15fe` + this session's `fix:`).
2. Mentor meeting with `paper/ieee/main.pdf` + `open_issues.md`: venue (journal only now), authors.
3. Answer the remaining RCE questions (Q-014..Q-017, Q-019, Q-020) — `transfer.md` §3 item 10.
4. Optional CPU items: 10,000-resample re-runs of the AP and abstention CIs; molar-mechanism artefact;
   bone-loss sensitivity CI over the 59 recovered positives.
