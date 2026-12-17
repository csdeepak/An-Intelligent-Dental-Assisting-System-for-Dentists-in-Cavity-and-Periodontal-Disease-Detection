# 2026-12-14 — Six-page paper: authors, restructure, integrity checks and review panel

**Session goal:** add the five authors to the manuscripts, then rewrite the six-page paper with the
`research_writing_skill` (RCE, `3e4411f`), planned and reviewed before and after.

## What was done

- **Authors.** `paper/authors.tex` holds one block (five authors, PES University), read by both converters.
  Committed as `a691880` and pushed on `claude/research-paper-authors-aec461`. A later change, not
  committed, sets the block in rows of three and two.
- **Plan.** The owner approved the full plan and then the outline
  (`research_paper/conecct/plan/paper_architecture.md`, `G2_outline_approval.md`).
- **Rewrite.** Seven drafts. Source: `research_paper/conecct/paper_tagged.md`. Six A4 pages,
  `research_paper/paper_conecct.pdf`, built with tectonic.
- **Checks by isolated agents:** integrity checker (three rounds before review, three after), blind reader,
  five-seat panel with commitments made before reading, an editor, and a fresh reviewer who
  rechecked twice. Reports: `research_paper/conecct/reviews/`.
- **Recomputed from saved predictions, no model run:** `research_paper/tools/derive_conecct.py`.
  Numbers in `RESULTS_LOG` 2026-12-14.
- **Read at the source:** the DENTEX, Ningxia, CariesXrays, BRAR and Chang articles, for who labelled what;
  venue dates on the CONECCT and ICICI sites.

## Decisions made

- **Question first, then RQ1 to RQ3.** Approved outline. The old text hid the main finding between results.
- **Two names: the constant and the placed constant.** The list used on external cohorts needs the tooth
  detector, so it is not image-blind.
- **Agreement differences are given with flag counts and at equal volume.** Four of the panel's majors
  came from that gap. The random cut is harsh on the system that is cut, and the paper says so.
- **RQ2 is answered for this detector, on a cohort that helped to choose it.** An intermediate draft said that
  placing a box "was not enough". That was wrong: the version trained on lesion boxes alone raised few flags, and
  leads the constant at equal volume. The mechanism is left open.
- **A "2.3-point" worst case for the lead was written, then removed.** It charged missed teeth to the constant
  alone, but they cost every method.
- **Three citations dropped for space or relevance** (caries accuracies, external-validation survey, tooth
  numbering), two because they were no longer needed (radiograph sensitivity, whose corrigendum nobody
  here can read; periodontitis staging). Two bone-loss studies added.
- **Small figures cut from the six pages for room**, all still in the 14-page paper or the log: the 95.34 M
  parameter count, the interval and shuffle control of the abstention result, the intervals and the precision
  and recall side effects of the classifier repairs, the detector's +8.39 over the classifier on Ningxia (Table 3
  gives both scores), and the CariesXrays-only detector's 0.694 on its own cohort.
- **The results text of the longer papers was not edited.** Their errors are listed in `research_paper/open_issues.md`.
- **The AI-use sentence was removed from all manuscripts** (six-page, 14-page with its clean and Turnitin copies,
  and the ten-page draft) at the owner's request. IEEE's conference policy requires such a disclosure; the owner was
  told, and Q-004 stays open. The three long PDFs were rebuilt with tectonic and now show the authors.

## Open questions

- Q-001 to Q-005 in `research_paper/conecct/open_issues.md`: repository address, CPU, ethics exemption, AI-use
  statement, YOLO11 reference.
- Venue: CONECCT 2027 now decides on 15 Jun 2027, after the April results. ICICI 2027 decides on
  8 Feb but is a 5th edition (not an S), and its fee, page limit and Scopus status are unverified.
- Whether the crop classifier leans on position or fails to transfer. Saved external runs hold counts only.
- How much the four repeated CariesXrays images moved the older average-precision figures. Not redone.

## Next steps

1. Authors answer Q-001 to Q-005; put the answers in `paper_tagged.md` and rebuild.
2. One last integrity run on that text, by a fresh agent, then the final gates.
3. A person reads the paper: an author, then the mentor. No human has reviewed this version.
4. Choose the venue with the mentor; ICICI's paper deadline is 11 Jan 2027.
5. pdfLaTeX build and IEEE PDF eXpress; confirm six pages.
6. Carry the corrections into the 14-page paper before it becomes the journal version.

**Limit of the review:** the agents ran inside this repository's session, so they received the project's
`CLAUDE.md`. They were told not to use it. The panel is packet-only by instruction, not technically blind.

## Later in the same session (17 Dec 2026)

- Merged `origin/main` into the branch (`f4cde4c`) to clear the conflicts on pull request #11, and pushed it
  at the owner's request. `RESULTS_LOG.md` kept both new entries in date order; the `transfer.md` venue table
  took the 14 Dec CONECCT dates and kept main's IC3ECSBHI row; six lines from main that still gave the 15 Dec
  deadline were marked superseded.
- At the owner's request, the author block was taken out of the 14-page Turnitin copy
  (`research_paper/turnitin/paper_no_citations.*`; PDF 12 pages, its text and metadata checked for names).
  `research_paper/tools/build_no_citations.py` now strips it, and asserts that its patches of
  `md_to_ieee_rp.py` apply: since 7 Dec they had silently stopped matching, so the builder re-read the old
  `.tex` instead of regenerating it.
- Some turns were rewound by the owner. Edits those turns made through the shell had survived the rewind and
  were undone at the owner's request: the six-page paper's built files are back in step with
  `conecct/paper_tagged.md` (it still gives commit ids, not registration dates), and the six-page Turnitin copy
  from those turns is not in the repository.
