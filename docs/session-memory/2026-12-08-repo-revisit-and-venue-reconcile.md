# 2026-12-08 — Full repo and paper revisit; Windows clone reconciled; CONECCT deadline confirmed

## Session goal

Rebuild full context on the repository, every paper version and the Phase 3 report. Then bring
the Windows clone up to `origin/main`, and correct a wrong venue date it carried.

## What was done

- **Read for context:**
  - `transfer.md`, `CLAUDE.md` and the auto-memory;
  - `docs/README.md`;
  - the current-front-end section of `model_metrics.md`;
  - the headings of `PAPER_MATERIAL.md` and the `RESULTS_LOG.md` entries 2026-12-06 and
    2026-12-07;
  - `models/README.md`, the `DEF_*` defaults and CLI of `scripts/run_inference.py`, and `app.py`;
  - `research_paper/README.md`, `open_issues.md`, all of `paper.md` (14-page v2/v3) and
    `paper_conecct.md` (six-page cut);
  - the Phase 3 report's `open_issues.md`, `PLAN.md`, abstract and `main.tex` on `report/phase3`;
  - the session files of 24 Nov (venue search), 6 Dec and 7 Dec.
- **State found:** local `main` was 9 commits behind `origin/main`, 0 ahead. Upstream had merged
  PR #3 (`claude/brar-bone-loss-audit`), which brought the BRAR experiment, the 6 Dec publication
  council and the 7 Dec six-page cut. Local `transfer.md` carried an uncommitted 24 Nov edit to
  §5 that contradicted upstream on the CONECCT deadline.
- **Deadline checked live** (official home page `ieee-conecct.org`, 8 Dec, through a web-fetch
  subagent):
  - "15 DEC 2026 — Paper submission deadline";
  - "15 FEB 2027 — Acceptance notification";
  - CFP opens "DEC 2026";
  - held 29–31 Jul 2027, Bangalore.

  `/call-for-papers/`, `/tracks/`, `/registration/` and `/venue/` return 404. The home page
  states no page limit, fee, review model, AI-use policy or indexing; its IEEE Xplore link is
  `#`. **The 24 Nov edit's "15 Feb 2027 deadline" was the notification date.**
- **Reconciled:**
  - The local edit was backed up to the session scratchpad and stashed as `stash@{0}`, "local
    24 Nov venue-search edit to transfer.md (pre-reconcile 8 Dec)". Then `git pull --ff-only
    origin main` took `main` to `7d0b559`.
- **Checks on the merged tree** (`C:\venvs\dental312\Scripts\python.exe`):
  - `verify_invariants.py`: all invariants hold;
  - `pytest tests/ -q`: 211 passed, 3 skipped (the Tufts-radiograph tests; no raw Tufts data on
    this clone).
- **`transfer.md` edited in place (CRLF):**
  - a header entry for 24 Nov – 8 Dec;
  - an 8 Dec paragraph at the end of the §1 publication block;
  - in the §5 6-Dec venue table, the CONECCT row gains the 8 Dec confirmation and the 24 Nov
    findings that still hold: WoS CPCI listing for a past edition, no health track named, and the
    2026 instructions' 6–8 pages, double-blind review and arXiv desk-reject;
  - a new IC3ECSBHI 2027 row in that table, carried from the 24 Nov edit;
  - an 8 Dec paragraph recording that the 24 Nov date was not applied;
  - the 10 Oct recommendation's time-relative NCC and ISBI lines put in the past tense, with a
    note that the 6 Dec council and the 7 Dec BRAR decision supersede it.
- Nothing committed or pushed.

## Decisions made

- **Upstream's 15 Dec date kept; the 24 Nov edit not re-applied.** The organiser's own page
  decides it, and it reads 15 Dec for submission.
- **The 24 Nov session file left unedited.** `CLAUDE.md` rule 2 forbids editing a previous
  session's file, so the correction lives in `transfer.md` §5 and here. The file is still
  untracked and still says 15 Feb.
- **The stash is kept, not dropped.** Its other content is now in the §5 rows, but dropping it is
  the owner's call.

## Open questions

- **CONECCT 2027 format.** The 2023 CFP (read 7 Dec) has authors on page 1 and 4–6 pages
  including references. The 2026 instructions (read 24 Nov) have 6–8 pages and double-blind
  review. The 2027 pages are 404. Should the cut be anonymised before upload?
- Does the 24 Nov session file get committed as written (it records a wrong deadline), or stay
  untracked? A pointer to this file is the only correction it can get.
- **Stale, not fixed here:**
  - the root `README.md` badge says 197 tests;
  - the Phase 3 report (6 Nov) predates the Stage-3b retrain and BRAR;
  - `paper/main.tex` still says "four hospitals" and cites Cao et al.'s unverifiable 61.83 mAP;
  - `models/16/run_summary.txt` gives best epoch 54 where its `results.csv` gives 29.

## Next steps

1. Before 13 Dec (the 7 Dec plan's freeze date), the authors fill the cut's `[ASK AUTHOR]` blanks:
   names, CPU model, release decision, ethics and AI-use wording. The mentor signs off.
2. Re-check `ieee-conecct.org` for the 2027 CFP (page limit, blind review, fee, AI policy). If
   double-blind, anonymise the author block and the repository references.
3. One pdfLaTeX build of `research_paper/paper_conecct.tex` and an IEEE PDF eXpress check. Submit
   by 14 Dec through CMT.
4. Commit `transfer.md`, this file and the 24 Nov session file when the owner asks. Drop
   `stash@{0}` once satisfied.
5. After submission, refresh the Phase 3 report with the Stage-3b retrain and BRAR.
