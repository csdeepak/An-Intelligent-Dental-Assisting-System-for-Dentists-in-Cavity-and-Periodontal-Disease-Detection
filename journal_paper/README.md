# journal_paper/ — merged survey + research manuscript (journal target)

Drafted 9 Dec 2026 on branch `paper/journal-merge`. One IEEE journal manuscript (target: IEEE
Access) that merges the survey (`Survey Paper Latex folder/conference_101719.tex`, 70 studies) with
the research paper (`research_paper/paper.md`), adds the BRAR bone-loss result from the CONECCT cut
(`research_paper/paper_conecct.md`), and adds a gap-closure section. Open items are in
`OPEN_ISSUES.md`.

## Files

| Path | What it is |
|---|---|
| `paper_journal.md` | **The source of record.** Edit this file. |
| `parts/new_text.md`, `tools/assemble_journal.py` | One-time provenance (9 Dec): how `paper_journal.md` was assembled from the research paper (word for word, sections renumbered) and the new text. Do not re-run: it would overwrite later edits. |
| `tools/md_to_ieee_journal.py` | Converter: a copy of `research_paper/tools/md_to_ieee_rp.py` in IEEEtran journal mode (jpg figures, `#### 1)` subsubsections, author block, citation-aware table widths). |
| `tools/build_journal.py` | Build: strips claim tags, converts, adds biography placeholders, runs pdfLaTeX + BibTeX (MiKTeX). |
| `tools/trace_numbers_journal.py` | Number tracer: a copy of `research_paper/tools/trace_numbers_rp.py` that also reads the survey, `RESULTS_LOG.md`, the review extraction and `audit/`. |
| `audit/` | The two counts made for this manuscript, with their outputs: image-blind comparators in the review extraction (0 of 49), and the flag-all floor (0.167 on DENTEX). |
| `figures/` | `R01`–`R08`: copies of `research_paper/figures/`. `S01`, `S02`: the survey's taxonomy and task-hierarchy diagrams (its `fig4`, `fig5`). |

## Build and check (from the repo root)

```
python journal_paper/tools/build_journal.py
python journal_paper/tools/trace_numbers_journal.py . journal_paper/paper_journal_clean.md
```

State on 9 Dec 2026: 21 pages, 0 LaTeX errors, 0 undefined references, 0 overfull boxes, 0 BibTeX
warnings, 105 references; 591 distinct numbers, 0 untraced. Build outputs (`paper_journal.tex`,
`.bib`, `.pdf`, `_clean.md`, `.aux`/`.log`) are regenerated on every build.
