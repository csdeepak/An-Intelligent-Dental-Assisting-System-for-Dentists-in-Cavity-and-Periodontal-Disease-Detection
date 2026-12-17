"""Six-page paper: conecct/paper_tagged.md (edit this) -> paper_conecct.md (tags stripped) -> paper_conecct.tex/.bib.
Run from the repo root, with an optional path for the audit copy; then `tectonic paper_conecct.tex` (or pdfLaTeX) in research_paper/."""
import json, re, subprocess, sys
from pathlib import Path

t = Path("research_paper/conecct/paper_tagged.md").read_text(encoding="utf-8")

# The audit tools read only author-year citations, so they get a copy with [@key] spelled out from the registry,
# without the empty References heading (the review packet fills in its own list).
reg = Path("research_paper/conecct/.rcs/corpus/source_registry.json")
if len(sys.argv) > 1 and reg.exists():
    by = {s["cite_key"]: s for s in json.loads(reg.read_text(encoding="utf-8"))["sources"]}
    def form(key):
        n = [a.split(",")[0].strip() for a in by[key]["authors"]]
        return (n[0] if len(n) == 1 else f"{n[0]} and {n[1]}" if len(n) == 2 else f"{n[0]} et al.") + f", {by[key]['year']}"
    out = Path(sys.argv[1]); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(re.sub(r"\[(@[^\]]+)\]", lambda m: "(" + "; ".join(form(k.strip().lstrip("@")) for k in m.group(1).split(";")) + ")", t).replace("\n## References\n", ""), encoding="utf-8")

t = re.sub(r"(?:\s*\{[CL]\d{3,}\})+", "", t)
assert not re.search(r"\{[CL]\d", t)
Path("research_paper/paper_conecct.md").write_text(t, encoding="utf-8")
subprocess.run([sys.executable, "research_paper/tools/md_to_ieee_rp.py", "research_paper/paper_conecct.md", "paper_conecct"], check=True)

# Table 3 has three groups of three columns; the markdown names the group in its first column ("Flags per image: Clf."), LaTeX gets a heading row
tex = Path("research_paper/paper_conecct.tex"); x = tex.read_text(encoding="utf-8")
row = next(l for l in x.splitlines() if l.startswith("Cohort &"))
groups, cells = [], []
for i, c in enumerate(row.removesuffix(r" \\").split(" & ")):
    g, sep, name = c.partition(": ")
    if sep: groups.append((g, i + 1))
    cells.append(name if sep else c)
head = " & " + " & ".join(rf"\multicolumn{{3}}{{c}}{{{g}}}" for g, _ in groups) + r" & & \\" + "\n" + " ".join(rf"\cmidrule(lr){{{i}-{i + 2}}}" for _, i in groups)
assert len(groups) == 3 and x.count(row) == 1
tex.write_text(x.replace(row, head + "\n" + " & ".join(cells) + r" \\"), encoding="utf-8")
