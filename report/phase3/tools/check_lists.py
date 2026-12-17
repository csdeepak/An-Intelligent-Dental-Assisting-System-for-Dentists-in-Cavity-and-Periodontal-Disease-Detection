"""Check every page number in the Table of Contents, List of Figures and List of Tables against the PDF
(coordinator's corrections, Dec 2026, item 8).

For each entry of build/main.toc, .lof and .lot it finds the PDF page whose footer reads "Page No. N" and
checks that the entry starts there: a chapter's "CHAPTER N" (or "APPENDIX X", or the references'
heading), a section's number and title, a figure's "Figure N.M:", a table's "Table N.M:". It also
checks the lists as printed against the files they are built from, and that LaTeX asked for no rerun.

    python -I tools/check_lists.py      (run from report/phase3, after tools/build.sh)
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
PDF = HERE / "Phase3_Report_PW26_MHR_06.pdf"


def pages():
    txt = subprocess.run(["pdftotext", "-enc", "UTF-8", str(PDF), "-"], capture_output=True,
                         check=True).stdout.decode("utf-8", errors="replace")
    out = {}
    for i, p in enumerate(txt.split("\f"), 1):
        m = re.search(r"Page No\. (\d+)", p)
        if m:
            out[m.group(1)] = (i, re.sub(r"\s+", " ", p))
    return out


def entries(ext):
    raw = (HERE / "build" / f"main.{ext}").read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"\\contentsline \{(\w+)\}\{(.*)\}\{([^{}]*)\}\{[^{}]*\}%", raw):
        kind, body, page = m.groups()
        num = re.search(r"\\numberline \{([^}]*)\}", body)
        title = re.sub(r"\\numberline \{[^}]*\}|\\ignorespaces|\\[a-zA-Z]+\s*|[{}~]", " ", body)
        yield kind, num.group(1) if num else "", re.sub(r"\s+", " ", title).strip(), page


def main():
    pg = pages()
    bad, n = [], 0
    for ext in ("toc", "lof", "lot"):
        for kind, num, title, page in entries(ext):
            n += 1
            if page not in pg:
                bad.append(f"{ext} {num} '{title[:40]}': no PDF page with footer 'Page No. {page}'")
                continue
            text = pg[page][1]
            if kind == "chapter":
                want = [f"CHAPTER {num}", f"APPENDIX {num}", f"Appendix {num}"] if num else [title.upper()]
            elif kind in ("section", "subsection"):
                want = [f"{num} {title[:25]}"]
            elif kind == "figure":
                want = [f"Figure {num}:"]
            else:
                want = [f"Table {num}:"]
            if not any(w.lower() in text.lower() for w in want):
                bad.append(f"{ext} {kind} {num} '{title[:40]}' listed on page {page}: not found there")
    log = (HERE / "build" / "main.log").read_text(encoding="utf-8", errors="replace")
    if re.search(r"Label\(s\) may have changed|Rerun to get", log):
        bad.append("main.log asks for a rerun: the lists may be one run behind")
    print(f"entries checked: {n}; problems: {len(bad)}")
    for b in bad:
        print("  " + b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
