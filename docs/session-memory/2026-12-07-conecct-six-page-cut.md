# 2026-12-07 — The six-page CONECCT cut, with the BRAR result

## Session goal

Act on the decision owner's answer to the 6 Dec council ("Yes, with BRAR"): amend the BRAR
pre-registration's placement clause, and build the six-page IEEE CONECCT 2027 version of the
paper.

## What was done

- **Venue format, checked first.** The CONECCT call-for-papers page (`ieee-conecct.org/cfp.php`,
  Firecrawl, about 5 credits with the searches) still shows the 2023 edition:
  - A4 IEEE two-column;
  - 4–6 pages including references, and more than six is rejected;
  - an abstract of at most 250 words in CMT;
  - authors and affiliations on the first page, so review is not anonymous;
  - TPC peer review, and the IEEE copyright form at submission.

  The 2027 page is not live, so this is the best available guide, not a confirmation.
- **Pre-registration amendment.** `outputs/brar_bone_loss/PRE_REGISTRATION.md` gained §11, dated
  7 Dec 2026.
  - It lifts only the last line of §7, which kept the result out of the six pages.
  - §9 forbids editing §1–§8, so the amendment is appended and their text stands.
  - It states when the amendment was made, who made it and why, what does not change, and that
    every write-up must disclose it.
- **The cut.** `research_paper/paper_conecct.md` was written from `paper.md` and the BRAR
  artefacts.
  - It converts to `paper_conecct.tex` and `paper_conecct_references.bib` through
    `md_to_ieee_rp.py`, which now takes an optional input and output stem.
  - Tectonic builds it to `paper_conecct.pdf`: 6 A4 pages, with about 0.85 of page 6 free for the
    author block.
  - Structure: Introduction; Methods (the pipeline, the closed-form constant, lesion agreement,
    statistics, the BRAR protocol); Data; Results (identity, development, external, the
    abnormality flag, BRAR); Discussion and Limitations; Conclusion; statements.
  - Four tables and one figure, the R07 forest plot.
- **Font.** XeTeX has no `TU/ptm`, so the first build fell back to Latin Modern. Under tectonic,
  the cut's preamble now loads TeX Gyre Termes by file name (Times metrics). A pdfLaTeX build
  ignores it.
- **Checks:**
  - The default `paper.tex` / `references.bib` regenerate with identical content; only the line
    endings differ on macOS, and the committed files were restored.
  - `trace_numbers_rp.py`, extended with the BRAR sources and an optional .md path: 291
    distinct numbers, 5 untraced. Four are the long paper's known derived values; 0.142 is the
    bound 0.141549, stored as 0.1415.
  - A grep for every word §8 of the BRAR pre-registration forbids: no misuse (only "validation
    split", a citation key and the mandated "not a periodontitis diagnosis" sentence).
  - The abstract is 247 words.
  - The pages were rendered with PDFKit (no poppler on this Mac) and inspected.
- **Records:**
  - `RESULTS_LOG` 2026-12-07;
  - `PAPER_MATERIAL.md` §7.9 and three §9 items;
  - `transfer.md` §1, §3 row 1 and the §5 venue table;
  - `research_paper/open_issues.md`, new last section;
  - `research_paper/README.md`;
  - `models/21_…/run_summary.txt`;
  - the BRAR citation (`xia2025brar`, from its Crossref record) in `references_extra.bib`.

## Decisions made

- **No architecture figure.** R06's labels point into the long paper ("Fig. 4", "Sec. IV"), and
  regenerating it was not worth the page. A one-column stage/evidence table replaces it and also
  carries the identity numbers.
- **No DENTEX pixels.** The only figure is the forest plot. This settles the share-alike question
  (open item 6) for this venue.
- **§8.41 followed.**
  - The abstract carries the lesion detector's development F1 (0.498 against 0.362) and its
    DENTEX lesion-agreement tie.
  - Numbering leads with Tufts and UFBA-425.
  - The CariesXrays patient overlap is stated.
- **BRAR wording kept to the pre-registered sentence.**
  - The post-hoc analysis is labelled exploratory.
  - All §8 disclosures are in the Limitations, plus the amendment itself.
  - "Severity", "clinical", "validated" and "per-tooth" appear nowhere in the cut. Stage 3b is
    called the "caries grade".
- **The six pages were filled to leave room, not to the limit.** The author block and a
  pdfLaTeX/Times build may add lines.

## Open questions

- The 2027 page limit, fee and Scopus listing, once the 2027 page is live.
- Whether IEEE's copyright form is compatible with the datasets' licences: BRAR is CC BY 4.0, and
  no DENTEX pixels are used.
- INDIACom-2027 closes today (7 Dec) and is held 7–9 Apr, possibly before the April results. The
  cut now exists, but its author blanks are empty, and sending it there would rule out CONECCT.
  This is the decision owner's call.
- No independent reader has reviewed the cut. The earlier RCE gates (GL, GI) were not re-run on
  it.

## Next steps

1. Authors fill the `[ASK AUTHOR]` blanks: names and affiliations, CPU model, release decision and
   public anchor, ethics, AI-use wording.
2. Mentor sign-off, including whether acceptance without presentation before April satisfies the
   department rule.
3. One pdfLaTeX build (Overleaf or the Windows clone) and an IEEE PDF eXpress check; confirm still
   ≤ 6 pages.
4. Optionally, an independent read of the cut before 13 Dec.
5. Submit by 14 Dec through CMT; 15 Dec is the deadline.
