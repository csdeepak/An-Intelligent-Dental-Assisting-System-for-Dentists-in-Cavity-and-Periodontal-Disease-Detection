# Six-page paper: source, build, checks

| File | Role |
|---|---|
| `paper_tagged.md` | **the only file to edit**; `{C###}` and `{L###}` tie sentences to the claim map |
| `plan/` | approved outline, questions, other explanations, story changes |
| `derived_2026-12-14.json`, `flags_per_image.json` | figures recomputed from saved predictions |
| `reviews/` | integrity checks, blind reader, five-seat panel, rechecks |
| `open_issues.md` | what is open, with questions Q-001 to Q-005 |
| `disclosure.md` | draft AI-use statement |

Build, from the repo root:

```bash
python research_paper/tools/derive_conecct.py
python research_paper/tools/fig_conecct_sites.py
python research_paper/tools/build_conecct.py
python research_paper/tools/build_rcs_conecct.py
cd research_paper && tectonic paper_conecct.tex
```

`build_conecct.py` writes `paper_conecct.md`, `.tex` and `_references.bib`. `build_rcs_conecct.py` writes the
evidence trail to `.rcs/` (ignored by git) and stops if a value or quote is missing from its file.
The gates come from the skill at github.com/csdeepak/research_writing_skill, commit `3e4411f`:
`validate_artifacts.py`, `verify_citations.py`, `lint_draft.py`, `verify_numbers.py`,
`integrity_check.py`, `g4_check.py`. They read author-year citations only, so run them on the copy
that `build_conecct.py <path>` writes.
