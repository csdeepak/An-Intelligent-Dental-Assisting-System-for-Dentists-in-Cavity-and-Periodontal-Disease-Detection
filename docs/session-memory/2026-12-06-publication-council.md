# 2026-12-06 — Publication council: venue, the periodontal part, and BRAR against its paper

## Session goal

Answer the decision owner's three questions with a council:
- what is needed to publish, under the department guidelines that arrived on 6 Dec;
- whether the periodontal part is implemented correctly and can tell bone-loss severity;
- what improves on the BRAR paper.

## What was done

- **Facts first, by the chair:**
  - read `transfer.md` §5, `research_paper/{publication_readiness,open_issues}.md` and the BRAR
    files;
  - read the BRAR article's technical validation (Firecrawl, about 12 credits in all with the
    venue searches);
  - checked venues on the web: CONECCT 2027, INDIACom-2027 and a list of Indian IEEE
    conferences for 2027;
  - computed band and derived-level confusion matrices from the frozen test rows.
- **The brief:** the session scratchpad, `council_publish_brief.md`. It is not kept in the repo.
- **Three seats, independent, read-only:**
  - seat 1, periodontal methods (Opus): it read the code;
  - seat 2, publication strategy (Sonnet);
  - seat 3, referee and editor (Opus).
- **The chair re-checked every number the seats raised** and saved them:
  - `scripts/brar/posthoc_brar_bands.py` writes `outputs/brar_bone_loss/posthoc_2026-12-06.json`;
  - `PAPER_MATERIAL.md` §8.49;
  - `RESULTS_LOG` 2026-12-06.
- **A correction:** the age prior's partial Spearman (0.0216, shown as 0.02) is undefined by
  construction. It is fixed in `PAPER_MATERIAL.md` §7.9, `model_metrics.md` and
  `models/21_…/run_summary.txt`.
- **Recorded elsewhere:**
  - `transfer.md` §1, §3 row 1 and §5: the new guidelines, the venues and the council;
  - the auto-memory `publication-venue-constraints` updated with the 6 Dec guidelines.

## Decisions made

None of the venue or scope decisions was made. They are the decision owner's and the mentor's.
The chair's synthesis:

- **Consensus, 3 of 3:**
  - one paper, six pages, to IEEE CONECCT 2027 by 15 Dec. It is the only listed venue that is
    10th edition or later, in India, and decides before April;
  - the journal as its extended version after notification;
  - no new experiment before submitting.
- **Consensus, 3 of 3, on the periodontal side:**
  - Stage 4a and 4b are implemented as described: an abnormality flag, with its grade withheld.
    They give no evidence of severity;
  - no implementation error changes a registered BRAR result.
- **Dissent, 2 to 1: BRAR in the six pages.**
  - Seats 1 and 3 say yes. The pre-registration's "no number in the six-page cut" (§7) governs
    where the result is reported, not how it was measured. A dated, disclosed amendment does
    not touch the test. Without it, the periodontal half of a paper whose title names
    periodontal disease holds only negative results.
  - Seat 2 says no: space, and the gain sitting in one format.
  - **Chair:** the evidence favours inclusion. The format concentration follows the case mix,
    with 64 of the 77 advanced patients in that format. One small table fits in six pages. The
    user decided on 12 Oct that bone loss stays.
  - It stays the decision owner's call, because it amends a committed pre-registration.
- **A separate BRAR paper while the conference paper is under review: no.** It would overlap
  with it. Put BRAR's fuller treatment in the journal extension.

## Open questions

- Does the decision owner amend PRE_REGISTRATION §7, which places the result, so that the six
  pages carry one BRAR table?
- Mentor:
  - Does acceptance on 15 Feb, with presentation in July, satisfy the "accepted, preferably
    presented, before April" rule?
  - Is CONECCT the one reimbursed paper?
  - What is the fallback if it is rejected?
- Not yet verified for CONECCT 2027: page limit, fee (whether below ₹10,000), Scopus for this
  edition, whether review is double-blind (the paper cites a private repository), extension.
- The licence of the DENTEX figures against IEEE's copyright form; the Kaggle FDI set's missing
  licence.
- Which journal: fees, open-access status and review time are unverified for every
  dental-imaging journal.

## Next steps

1. The decision owner: the §7 amendment, yes or no. The mentor: sign-off, today if possible.
2. Confirm CONECCT 2027's call page: page limit, fee, indexing, blind review.
3. Build the six-page cut from `research_paper/paper.md`:
   - caries-led: the image-blind floor, the external cohorts, the lesion detector;
   - Stage 4 in one honest paragraph;
   - the BRAR table, if amended.
   Run the number checks on it.
4. Clear the `research_paper/open_issues.md` blockers: author block, CPU model, ethics, data and
   code availability, AI-use wording, DENTEX figures.
5. Freeze on 13 Dec and submit on 14 Dec, keeping 15 Dec as a buffer.
6. After notification on 15 Feb: write the journal extended version, carrying BRAR in full.
