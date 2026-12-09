# Open issues — merged journal manuscript (9 Dec 2026)

Everything here must be settled before submission. Items marked **[ASK AUTHOR]** also appear
in the PDF.

## Decisions for the authors and the mentor

1. **Route.** A: CONECCT 2027 six-page cut on 15 Dec 2026, then this manuscript as its extended
   version (16 Feb 2027 at the earliest). B: skip CONECCT and submit this manuscript around
   5 Jan 2027. Never both in parallel without written permission from both venues.
   - Under Route A, IEEE Access requires the conference paper to be cited, the link explained in
     the paper and the cover letter, and similarity with it under 35%.
   - This manuscript reuses the research text word for word, and the CONECCT cut was cut from the
     same text. **Run a similarity check against the CONECCT PDF before submitting.** Only the
     BRAR subsection (IX-G) has been reworded so far.
2. **Fee.** IEEE Access APC is $2,160 plus taxes (5% off for IEEE members). Department approval
   needed; check the department guidelines (`transfer.md` §5).
3. **Authors.** Order and printed names; whether the guide, Dr. Mamatha H R, is a co-author; the
   corresponding author; e-mail addresses; ORCID iDs. Biography for every author (placeholders on
   the last page).
4. **Code and weights release.** Gap P1 stays "narrowed" until it is decided. The repository and
   the commits that fix the adoption and bone-loss rules need public anchors.
5. **Grad-CAM (gap G3).** Not done. Optional; needs a decision, and a validation against expert
   localisation if it goes in.

## Submission mechanics

6. **Template.** Built with IEEEtran `[journal]`. IEEE Access has its own LaTeX template, which
   needs a download. Port before submission.
7. **Article licence and DENTEX pixels.** IEEE Access is open access. Printed Figs. 1, 6 and 9 (source ids 1, 4 and 7)
   carry DENTEX pixels under CC BY-NC-SA 4.0. Check the journal's licence options against that before
   submission.
8. **Length.** 21 pages. IEEE Access recommends under 20; longer papers get an extra editorial
   check. Candidate: move the 25-row Table II (representative studies) to supplementary material.
9. **Statements.**
   - Ethics: whether the institution requires an exemption statement.
   - AI disclosure: wording against IEEE's policy.
   - Funding, conflicts of interest and author contributions: not yet drafted.

## Content to verify

10. **Survey citations.** 61 of the 105 references come from the survey bibliography, which was
    only partly verified (`docs/session-memory/2026-08-13-survey-literature-update.md`). Verify
    each against its source.
    - The survey contradicts itself on Bilal et al. (PDCNET). Its C2 text says "50 positive and
      50 negative" original cases; its comparison table says "Kaggle (~1,000)". This manuscript
      carries both (Section IV-B and Table II). Resolve against the paper.
    - Kim et al. 2026 (Dice 0.9482) is paywalled and unverified. The text says so.
11. **Review method.**
    - Who coded the 117-paper review sheet?
    - How does that sheet relate to the 70-study corpus?
    - Both counts in Section V are over our extraction, not full texts.
    - The review was not registered and has no PRISMA flow diagram or risk-of-bias assessment.
12. **Study-level floor.** The flag-all floor 2p/(1+p) (Section VI-B) is applied only to our own
    data. Applying it to reviewed studies needs their tooth-level prevalence, which was not
    extracted.
13. **CPU model** for the 1.70 s/image timing (carried from the research paper).
14. **Figures S01/S02.** These are the survey's own diagrams; confirm the team drew them. The
    survey's fig2 and fig3 (example radiographs) were left out because their source and licence
    are unknown.

## Not done in this draft

- No independent reader has reviewed the merged manuscript.
- No similarity check has been run.
- The biography placeholders spread down the last page; this is cosmetic.
