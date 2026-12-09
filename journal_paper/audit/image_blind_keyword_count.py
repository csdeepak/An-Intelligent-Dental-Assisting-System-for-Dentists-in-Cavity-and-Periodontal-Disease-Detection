"""9 Dec 2026. Count, over this project's review-sheet extraction (outputs/related_work_extract.csv,
84 rows, 49 unique task-relevant titles; RESULTS_LOG 2026-08-27y), the papers whose extracted
Metric / Best Result / Validation fields mention any baseline or prior-only comparator. This is a
count over our extraction, not over the papers' full texts. Run from the repo root."""
import csv, re, sys
sys.stdout.reconfigure(encoding="utf-8")
rows = list(csv.DictReader(open("outputs/related_work_extract.csv", encoding="utf-8")))
by = {}
for r in rows:
    by.setdefault(r["Paper"].strip().lower(), []).append(r)
print("rows", len(rows), "unique titles", len(by))
print("buckets", sorted({r["bucket"] for r in rows}))
PAT = re.compile(r"baseline|prior[- ]only|image[- ]blind|majority|chance|random guess|no[- ]image|position[- ]only|constant", re.I)
hits = {}
for t, rs in by.items():
    txt = " ".join(r[k] for r in rs for k in ("Metric", "Best Result", "Validation", "Model"))
    m = PAT.findall(txt)
    if m: hits[t] = sorted(set(x.lower() for x in m))
print("titles whose extraction mentions a baseline/prior/chance term:", len(hits))
for t, m in hits.items(): print(" -", m, "|", t[:110])
