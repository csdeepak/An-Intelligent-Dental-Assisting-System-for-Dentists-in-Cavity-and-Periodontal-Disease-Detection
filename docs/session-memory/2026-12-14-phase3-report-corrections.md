# 2026-12-14: The Phase 3 report, revised for the coordinator's corrections

**Session goal:** apply the eight corrections that the project coordinator (Vismaya) sent by email for
the Phase 3 capstone report, and the guide's designation in the form she gave. Then rebuild and
re-validate the report, ready to send back.

## What was done

All work is in the worktree `.claude/worktrees/phase3-report`, on branch `report/phase3` (HEAD
`273b325`, in step with origin), under `report/phase3/`. Nothing is committed yet.
`report/phase3/PLAN.md`, in the section "Coordinator's corrections (14 Dec 2026)", lists the
corrections item by item.

- **The guide's designation.** "Professor & Director, Centre for Healthcare Engineering and Learning
  (cHEAL) and BEST PESU, Department of Computer Science and Engineering, PES University".
  - It is now on the cover, the certificate, the declaration and in the acknowledgement. The old
    "Director of CHEAL & Bajaj Engineering Skills Training@PESU" was still in the declaration.
  - The certificate was widened and tightened so that it still fits on one page.
- **The acknowledgement** is written as "we" and "our", justified, with no paragraph indent.
- **The List of Figures.** Short entries for Figures 1.1, 1.2 and 2.1, and for Table 1.1.
- **Chapter 3.**
  - Section 3.1 "Approach" became a short unnumbered chapter opening.
  - The seven "(The Phase 2 report ...)" notes and ten "as in the Phase 2 report" caption tails are
    gone.
  - The citation of `muresanu2024automating` that sat in one of those notes was removed with it. The
    work is still cited in the thematic review and the comparison table.
- **Headings at the foot of a page.** The coordinator's examples (3.2.1, 3.2.6, 3.2.11) were the
  run-in labels "Limitations." and "Strengths.", not numbered headings.
  - `\litpart` now needs four lines, `\section` twelve and `\subsection` eight (the `needspace`
    package).
  - Section 9.6 opens after a `\clearpage`, so its table is no longer separated from it by the eight
    algorithm floats.
- **Type sizes in figures and tables**, to print at 8 pt or more:
  - TikZ `\tiny` became `\scriptsize`, and diagram monospace is no longer scaled down. The layers
    diagram has two rows of stage boxes.
  - New `tools/make_report_figures.py` redraws the paper's R01-R08 at report size:
    - it imports `scripts/figures/make_draft_figures.py` and `make_opg_figures.py` and runs their
      functions and assertions on the same data;
    - R06 is on a landscape page;
    - R02 spans two pages;
    - R04 and R08 are 2 x 2 grids.
  - P1-P8 are one point larger, and P4 is narrower.
  - The Phase 2 and third-party rasters are wider. New `tools/split_panels.py` cuts the two three-chart
    images into their charts.
  - The screenshots of Figure B.1 now span two pages.
- **Figure 10.6** (R08) is in two rows at full width.
- **Checks.**
  - New `tools/check_lists.py` checks every TOC, LoF and LoT page number against the PDF's
    "Page No." footers: 240 entries, 0 problems. Shifted by one page, the same entries give 238
    problems, so the check catches errors.
  - Text sizes were measured with `pdftohtml -xml`.
  - Stranded headings were found with a check that reproduces the coordinator's three examples on the
    old PDF.
- **Validation.**
  - The build gives 125 pages, 0 errors, 0 undefined references and 0 overfull boxes.
  - `tools/rcs_check.py` now takes the skill's tools from `RCE_TOOLS`; the 6 Nov temporary copy is
    gone. It was run against `C:/Users/csdee/PESU/research_skill/research_writing_skill/tools`
    (`3e4411f`):
    - G1 PASSED: 0 errors, 71 warnings, the same as 6 Nov;
    - G3 PASSED: 0 errors, 14 warnings;
    - numbers `--strict`: 0 untraced;
    - GL PASSED;
    - abstract skim: 0 errors.
  - `check_report.py` gives all PASS and 1 OPEN, the CEO paragraph, unchanged.

## Decisions made

- **Item 4 read as "remove Section 3.1".** The email says "move", but the rest of the sentence asks
  for those statements to be removed, and 3.1 consisted of them. The chapter keeps a two-sentence
  opening without a number.
- **Report-sized figures are drawn, not scaled.**
  - Scaling a paper figure up cannot enlarge its type without the figure outgrowing the page.
  - The redraw changes only the canvas, the panel arrangement and the type, and it reuses the paper's
    plotting functions, so the data and assertions are those of the paper.
  - The R01-R03 outputs show DENTEX pixels. They are gitignored, and the report falls back to the
    paper's copies (`\reportfig`).
- **On-radiograph labels are allowed 6.5-7 pt.** At 8 pt the labels of neighbouring teeth cover each
  other. Every second confidence label in Figure 7.3(b) is moved down by one line.
- **Raster images are cut, never retouched.** `split_panels.py` crops at the blank columns, and each
  super-title moves into the caption.
- **R06's paper cross-references** ("Fig. 4", "Sec. IV") are rewritten to the report's numbers, which
  are read from `build/main.aux`.

## Open questions

- Some raster text is still small because the sources are low resolution. These are listed in
  `open_issues.md` item 17: the periodontal chart in Figure 3.9, the crop-grid titles in
  Figures 9.2-9.4, and the 800-pixel screenshots. Should the screenshots be recaptured at a higher
  resolution?
- From 6 Nov, still open: the CEO's name for the acknowledgement, the signatures, and the authors'
  confirmation of the 70 claims.
- The report predates `main`'s 24 Nov change of the Stage-3b default (`models/20`) and the BRAR
  result. Neither was in scope here.

## Next steps

1. Deepak reviews `report/phase3/Phase3_Report_PW26_MHR_06.pdf` and sends it to the coordinator.
2. Commit on `report/phase3`, when asked. Stage explicit paths:
   - the TeX, `.gitignore`, `PLAN.md` and `open_issues.md`;
   - the tools (`make_report_figures.py`, `split_panels.py`, `check_lists.py`, `rcs_check.py`,
     `make_plots.py`);
   - `figures/plots/`, `figures/report/R04-R08`, and the six split Phase 2 JPGs;
   - this file.
3. If the coordinator replies with more corrections: edit, then run `bash tools/build.sh` and
   `python -I tools/check_lists.py`, then the RCE chain with `RCE_TOOLS` set.
