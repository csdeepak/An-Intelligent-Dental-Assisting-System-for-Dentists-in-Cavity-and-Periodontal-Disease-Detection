"""Build journal_paper/paper_journal.pdf from journal_paper/paper_journal.md (run from the repo root).
1. strip RCE claim/limitation tags -> journal_paper/paper_journal_clean.md ([ASK AUTHOR] markers stay)
2. md_to_ieee_journal.py -> journal_paper/paper_journal.tex + paper_journal_references.bib
3. author biographies (IEEE Access asks for one per author) inserted before \end{document}
4. pdflatex, bibtex, pdflatex x2 in journal_paper/ (MiKTeX)"""
import re, subprocess, sys
from pathlib import Path
R = Path("journal_paper")
md = (R / "paper_journal.md").read_text(encoding="utf-8")
(R / "paper_journal_clean.md").write_text(re.sub(r"(\s*\{[CL]\d{3,}\})+", "", md), encoding="utf-8")
subprocess.run([sys.executable, str(R / "tools/md_to_ieee_journal.py")], check=True)
tex = (R / "paper_journal.tex").read_text(encoding="utf-8")
names = ["C S Deepak", "Chennupati Gunadeep", "Archana", "AVSN Sai Srujan"]
bios = "".join(r"\begin{IEEEbiographynophoto}{" + n + "}\n[ASK AUTHOR: biography, about 100 words.]\n" + r"\end{IEEEbiographynophoto}" + "\n\n" for n in names)
# \raggedbottom here keeps the last page's biographies together instead of spread down the column.
tex = tex.replace(r"\end{document}", r"\raggedbottom" + "\n\n" + bios + r"\end{document}")
(R / "paper_journal.tex").write_text(tex, encoding="utf-8")
def run(cmd):
    p = subprocess.run(cmd, cwd=R, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode
for cmd in (["pdflatex", "-interaction=nonstopmode", "paper_journal.tex"], ["bibtex", "paper_journal"],
            ["pdflatex", "-interaction=nonstopmode", "paper_journal.tex"], ["pdflatex", "-interaction=nonstopmode", "paper_journal.tex"]):
    print(" ".join(cmd), "->", run(cmd))
log = (R / "paper_journal.log").read_text(encoding="utf-8", errors="replace")
pages = re.search(r"Output written on paper_journal.pdf \((\d+) pages", log)
print("pages:", pages.group(1) if pages else "?")
print("errors:", len(re.findall(r"^! ", log, re.M)), "| undefined refs/cites:", len(re.findall(r"undefined", log)),
      "| overfull hbox:", log.count("Overfull \\hbox"))
blg = (R / "paper_journal.blg").read_text(encoding="utf-8", errors="replace")
print("bibtex warnings:", len(re.findall(r"^Warning", blg, re.M)))
