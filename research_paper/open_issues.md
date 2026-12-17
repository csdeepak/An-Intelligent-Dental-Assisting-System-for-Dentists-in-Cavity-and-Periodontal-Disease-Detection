# Open issues — research_paper/ (read this first)

Everything unresolved, in plain language. Items marked **[ASK AUTHOR]** need the authors; nothing
here can be settled from the repository.

## Must resolve before any submission

1. **Author block** — done 14 Dec 2026 (`paper/authors.tex`, `a691880`). The PDFs were rebuilt with it on
   14 Dec under tectonic with a Times-metric font; `paper/ieee/main.pdf` now runs to 11 pages, because of
   the author block. A pdfLaTeX build is still needed before any upload.
   The Turnitin copy (`turnitin/paper_no_citations.pdf`) carries no author block since 17 Dec 2026
   (`tools/build_no_citations.py` strips it).
2. **[ASK AUTHOR] CPU model** for the 1.70 s/image runtime (Section IV).
3. **[ASK AUTHOR] Data and code availability** — release decision; a public anchor for the lesion
   detector's pre-registration commit (`ef3f453`, private repository).
4. **[ASK AUTHOR] Ethics statement** — whether the institution requires an exemption statement for
   public de-identified datasets.
5. **[ASK AUTHOR] AI-use statement** — removed from every manuscript at the owner's request, 14 Dec 2026
   (a draft stays in `disclosure.md`). IEEE requires AI-generated content to be disclosed in the
   acknowledgments, so an IEEE submission needs the authors' own wording.
6. **[LICENCE] DENTEX pixels** appear in Figures 1, 4 and 7 under CC BY-NC-SA 4.0; share-alike must be
   reconciled with the venue's copyright form or the figures replaced (`PAPER_MATERIAL.md` §8.19).
7. **[LICENCE] Kaggle "dual-labelled" FDI set** has no stated licence and is in the default detector's
   training mix (`transfer.md` §4).
8. **[VENUE] Length.** 14 pages in IEEE conference format. IEEE CONECCT 2027 (the planned venue,
   `transfer.md` §5) takes six; JBHI charges past 8. A venue decision, then a cut, is needed.
9. **[TITLE] The repository/capstone title promises "Periodontal Disease Detection".** No stage
   detects periodontal disease (`clinical_validity_assessment.md` §3). The paper title proposed here
   drops it; the authors decide.

10. **[CODE, owner's call] Stage-3b caries severity grade** is shown in every report but has no test
    (tuned and reported on the same 133 crops). Reviewer B recommends withholding it by default, as
    was done for the Stage-4 grade on 14 Oct. Not changed here: it is a functional change to the
    shipped pipeline.
    **Update 24 Nov 2026:** a retrained head of the same architecture now has a pre-registered
    held-out test (`RESULTS_LOG` 2026-11-24, `models/20_caries_severity_v2/`):
    - **Result:** macro-F1 0.772 [0.711, 0.828] on 395 DENTEX `splits_v2` test crops; eligible.
    - **Not the default.** The shipped head is still the default and still untested, so
      Table 3's row stays true.
    - **Three options:**
      1. adopt the retrained head and rewrite the row;
      2. keep the shipped head and cite the retrain as evidence for the architecture;
      3. withhold the grade.
    Paper wording if adopted: `docs/results/PAPER_MATERIAL.md` §8.46.
    **Decided 24 Nov 2026: adopted** (`RESULTS_LOG` 2026-11-24b).
    - **Updated:** `paper.md` and its generated `paper.tex`, `paper_clean.md`, `tables/table_3.*`
      and `turnitin/` md and tex.
    - **Still owed:** rebuild `final_research_paper.pdf` and `turnitin/paper_no_citations.pdf`
      with pdfLaTeX (`tools/build_paper.py`, `tools/build_no_citations.py`; no pdfLaTeX on the
      Mac), and regenerate the evidence registry (L010 still says "untested severity grade").
11. **[RECORD] `models/16_lever_b_pooled/run_summary.txt`** gives the best epoch as 54; its own
    `results.csv` gives 29, which the paper uses. Fix the summary (found by the VERIFIER).
12. **[REPRODUCIBILITY] Windows vs macOS.** A 23 Nov rerun of the shipped pipeline on the 164 DENTEX
    images on this Windows clone flagged different caries codes on 12 images than the saved macOS run
    (`audit_runs/review_round_analyses.json`). Both are reported; the paper's tables keep the saved run.

## Citation coverage gaps (GL)

- **SRC-016 Bizjak & Robič 2024** (*Informatica Medica Slovenica*) — `unresolvable` on Crossref,
  OpenAlex, Semantic Scholar and arXiv (not indexed). Confirmed at the publisher's PDF on 2 Nov 2026
  (`outputs/citation_audit/2026-11-02_ars/README.md`). Kept.
- **SRC-046 Ultralytics YOLO11** — software; no index record expected. Kept as a software citation.

- **GI M2 (INSUFFICIENT_EVIDENCE, non-blocking at stage pre).** These literature numbers have no saved
  quote in `research_paper/literature/` or `outputs/citation_audit/`, though none was found overstated:
  Zancan (0.9988, F1 0.979, read in full text 2 Nov), Bizjak (0.70/0.67, publisher PDF 2 Nov), Li 2024
  ("three hospitals", full text 2 Nov), Chen 2024 (AP 48.2, AP50 84.1, baseline 42.2; AAAI PDF 4 Sep),
  Akarslan 2008, Batchelor 2004. Save the quoted passages before final integrity (stage final blocks on it).

## Evidence gaps (stated in the paper as limitations)

- Ningxia per-tooth-type comparison: blocked — raw images (`D:\nangxia_dataset`) not attached on this
  machine; the per-tooth records were never saved.
- Learned position-only floor, content ablation, site-identification probe: not run (new compute,
  needs a pre-registration).
- No clinician comparison, no reader study, no healthy-control cohort; Stage 3b has no test.
- No periodontal label anywhere in the project.

## Workflow caveats (RCE)

- The C0 config, G1 spine/claim confirmation and G2 outline approval were not shown to a person
  during this run; they are recorded as accepted workflow risks in `.rcs/state.json` and must be
  confirmed by the authors.
- The VERIFIER and the three reviewers are separate Claude subagents of the same model family, not
  independent humans.

## Abstract and Introduction v3 (24 Nov 2026)

- Two citations were added for the narrative opening: `hennig2023frequency` and
  `schwendicke2015radiographic`. Both were checked on PubMed and Crossref
  (`literature/abstracts_intro_v3_2026-11-24.json`), but they are not yet in the RCE source registry
  or the evidence map, so GL `verify_citations` and the integrity gate have not been re-run with
  them. `verify_numbers` flags 9,680 (from Hennig) as untraced for the same reason.
- "Most widely taken **extraoral** dental X-ray" is the strongest wording the sources support.
  Intraoral films are taken more often overall, and Hennig's 78% comes from one university
  department and patients up to 18 years.

## Six-page CONECCT cut (7 Dec 2026)

- **Files.** The source is `paper_conecct.md`. It is converted to `paper_conecct.tex` and
  `paper_conecct_references.bib` by
  `python research_paper/tools/md_to_ieee_rp.py research_paper/paper_conecct.md paper_conecct`.
  `paper_conecct.pdf` is built with tectonic (XeTeX, TeX Gyre Termes for Times metrics): 6 A4
  pages, about 0.85 of page 6 free.
- **Resolved for the cut:**
  - item 8, the length;
  - item 6, because no DENTEX pixels appear: the only figure is the forest plot;
  - item 9, because the title drops "Periodontal Disease Detection".
- **Still open for the cut:**
  - items 1–5: the author block, CPU model, release and public anchor, ethics and AI-use
    wording;
  - item 7, which the cut states as a limitation but does not resolve.
- **BRAR in the cut.** Decided 7 Dec. Pre-registration §11
  (`outputs/brar_bone_loss/PRE_REGISTRATION.md`) records the placement amendment, and the cut
  discloses it.
- **Checks run.** `trace_numbers_rp.py . research_paper/paper_conecct.md` finds 291 distinct
  numbers, 5 of them untraced:
  - 0.259 and 0.581 (277/1,069 and 277/477, the restricted constant), 42.6 (203/477) and 117
    (the Schwendicke abstract), all also untraced in the long paper;
  - 0.142, the upper bound 0.141549 (`RESULTS_LOG` 2026-12-06), which the post-hoc JSON stores as
    0.1415.

  No word the BRAR pre-registration forbids (§8) appears. The abstract is 247 words; CMT allows
  250.
- **Before upload:**
  - build once with pdfLaTeX (Overleaf or the Windows clone) and run IEEE PDF eXpress;
  - confirm the 2027 page limit and fee once the 2027 call-for-papers page is live.

  The GL/GI gates were not re-run on the cut, and no independent reader has reviewed it.

## Six-page paper restructured and reviewed (14 Dec 2026)

- The section above describes the 7 Dec version. The current one is built from
  `conecct/paper_tagged.md`; its own list is `conecct/open_issues.md`, its reviews `conecct/reviews/`.
- **Wrong in the 14-page `paper.md`, found by the integrity check, not changed here:**
  - "five repairs ... under a rule fixed in advance": three were tested under the plan and two had
    failed before it was written. The plan and its results share one commit (`b799f8c`), so the
    order cannot be shown. The same sentence is in `paper/paper.md`.
  - The molar comparison 46.3 / 28.4 / 21.8% mixes third molars with first and second, and uses the
    constant before teeth are found. On first and second molars only it is 47.2 / 30.9 / 25.9%.
- **Missing from the 14-page paper:** the four repeated images across the CariesXrays split; the
  comparison at equal flag volume; that a missed tooth costs every arm and only a miscoded one costs
  the constant alone; that the classifier-against-constant comparison under the current tooth
  detector was chosen after the matrix had been read (`RESULTS_LOG` 2026-12-14).
