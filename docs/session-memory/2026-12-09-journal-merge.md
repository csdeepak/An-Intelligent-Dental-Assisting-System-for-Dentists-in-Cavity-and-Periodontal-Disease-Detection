# 2026-12-09 — Survey and research merged into one journal manuscript

## Session goal

A reviewer suggested combining the survey and the research paper. Act on that, and build the
merged IEEE-format journal manuscript, guided by the merge plan (a Claude Doc written earlier this
session).

## What was done

- **Earlier the same session.** These were not in this repository:
  - an exam handbook and an exam-ready answers doc, each exported to PDF;
  - the merge plan doc: gap mapping, a novelty restatement, IEEE Access rules checked on 9 Dec,
    and Route A or B.
- **Branch and worktree.** `paper/journal-merge` at `.claude/worktrees/journal-merge`, cut from
  `origin/main` and fast-forwarded to `main` (`b8b7eb6`).
- **`journal_paper/`** (see its `README.md`):
  - `paper_journal.md`, the source of record. It was assembled once by
    `tools/assemble_journal.py`:
    - research Sections III–IX word for word, renumbered;
    - every "Section …" reference remapped;
    - eight asserted sentence edits;
    - new text from `parts/new_text.md`.
  - The new text covers:
    - abstract (241 words) and a review paragraph in the introduction;
    - five contributions, and an RQ4 for bone loss;
    - Sections II–V: review method, taxonomy and task hierarchy, state of the art C1–C6, and the
      evidence audit with gaps;
    - a flag-all floor corollary in VI-B;
    - the BRAR subsection IX-G, reworded from the CONECCT cut;
    - X, gap closure;
    - a roadmap in XI, two limitation bullets in XII, a new conclusion, and back matter with the
      AI disclosure.
  - Tools: `md_to_ieee_journal.py` (converter copy, journal mode), `build_journal.py` and
    `trace_numbers_journal.py`.
  - Two audit scripts with their outputs.
- **Two new numbers** (`RESULTS_LOG` 2026-12-09):
  - 0 of 49 extracted review records show an image-blind comparator. The two "baseline" hits are
    model baselines.
  - The flag-all floor on DENTEX is 0.167, against 0.320 for the constant.
- **Checks:**
  - pdfLaTeX (MiKTeX): 21 pages; 0 errors, undefined references, overfull boxes and BibTeX
    warnings.
  - 105 references, 61 of them from the survey bibliography; 5 have no DOI.
  - Number trace: 591 distinct numbers, 0 untraced. One was untraced at first: 9,680, from
    Hennig. It was found in `research_paper/literature/abstracts_intro_v3_2026-11-24.json`,
    which the research tracer also misses, and that file was added to the journal tracer.
  - Pages were rendered and inspected.
- **Records.**
  - `RESULTS_LOG` entry and a `PAPER_MATERIAL` §9 note.
  - This file.
  - `transfer.md` §1, §3 and §4 lines.
  - `journal_paper/OPEN_ISSUES.md`.
- **Nothing is committed or pushed.**

## Decisions made

- **The merge reuses the research text word for word rather than rewriting it.** The user asked
  for the fewest edits, and those sentences are already traced and claim-tagged.
  `paper_journal.md` is now edited directly; the assembler is provenance only.
- **P1 is marked narrowed, not closed.** The survey's P1 claim needs severity staging and
  bone-loss measurement in one open pipeline. We have two caries grades, a bone-loss model outside
  the pipeline, and unreleased weights. The plan doc had said "closed in engineering"; this is the
  correction.
- **G5 is narrowed, not open.** The system writes the structured per-tooth report that the
  survey's G5 asks for, but there is no reader study.
- **The image-blind sentence in the introduction is now a counted statement, with its scope.** It
  counts over the extraction, not over full texts; claiming more would overstate the evidence.
- **The build uses the IEEEtran `[journal]` class, not the IEEE Access template.** Downloading
  the template needs permission. The port is an open item.
- **Two survey figures were dropped.** fig2 and fig3 (example radiographs) have an unknown
  licence. fig1 (pipeline) is superseded by the research architecture figure.
- **Records live on the side branch,** following the final-review precedent.

## Open questions

See `journal_paper/OPEN_ISSUES.md` for the full list. The ones that block submission:

- Route A or B, and fee approval.
- Authors, the guide's co-authorship, ORCID iDs and biographies.
- The release decision.
- The IEEE Access template.
- DENTEX CC BY-NC-SA 4.0 pixels against the journal licence.
- Verifying the survey citations, including the internal contradiction on the PDCNET dataset.
- How the 117-paper sheet relates to the 70-study corpus.
- A similarity check against the CONECCT cut, if Route A.

## Next steps

1. The authors decide the route, author list and release, and fill in the `[ASK AUTHOR]` blanks.
2. Verify the 61 survey-derived references against their sources.
3. Port to the IEEE Access template, and decide whether Table II goes to supplementary material
   (21 pages, against the recommended 20).
4. Under Route A, submit CONECCT first, then run a similarity check of this manuscript against
   it, cite it, and write the cover-letter paragraph.
5. Commit `journal_paper/` and the records on `paper/journal-merge` when the user asks.
