"""One-time assembly (9 Dec 2026) of journal_paper/paper_journal.md, the merged survey + research
manuscript, from research_paper/paper.md and journal_paper/parts/new_text.md. Run from the repo root.

Provenance, not a build step: after this first assembly, journal_paper/paper_journal.md is the source
of record and is edited directly. The script shows exactly what changed from the research paper:
- research Sections III-IX are carried word for word, renumbered (II->IV, III->VI, IV->VII, V->VIII,
  VI->IX, VII->XI, VIII->XII, IX->XIII), with every "Section(s) ..." reference remapped the same way;
- research Section II (Related Work) is dissolved into the new review Section IV;
- the edits below are the only changes to research sentences, each asserted to apply exactly once;
- everything else comes from parts/new_text.md (review half, BRAR subsection, gap closure, front and
  back matter), written from the survey manuscript ("Survey Paper Latex folder/conference_101719.tex")
  and the CONECCT cut (research_paper/paper_conecct.md), reworded.
{C###}/{L###} claim tags are kept on carried sentences; build_journal.py strips them."""
import re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
SRC = Path("research_paper/paper.md").read_text(encoding="utf-8")
PARTS = {}
for block in re.split(r"^@@PART ", Path("journal_paper/parts/new_text.md").read_text(encoding="utf-8"), flags=re.M)[1:]:
    name, _, body = block.partition("\n")
    PARTS[name.strip()] = body.strip("\n")

ROMAN = {"I": "I", "II": "IV", "III": "VI", "IV": "VII", "V": "VIII", "VI": "IX", "VII": "XI", "VIII": "XII", "IX": "XIII"}
REF = re.compile(r"\b(Sections? )((?:[IVX]+(?:-[A-G])?)(?:(?:, | and |–)(?:[IVX]+(?:-[A-G])?))*)")

def remap(text):
    return REF.sub(lambda m: m.group(1) + re.sub(r"[IVX]+", lambda r: ROMAN[r.group(0)], m.group(2)), text)

def once(text, old, new):
    assert text.count(old) == 1, (old[:70], text.count(old))
    return text.replace(old, new)

src = remap(SRC)
# split the research paper into its "## " sections
heads = [m.start() for m in re.finditer(r"^## ", src, re.M)]
secs = {}
for a, b in zip(heads, heads[1:] + [len(src)]):
    chunk = src[a:b]
    secs[chunk.split("\n", 1)[0][3:].strip()] = chunk.split("\n", 1)[1].strip("\n")
def sec(prefix):
    (k,) = [k for k in secs if k.startswith(prefix)]
    return secs[k]

# ---- I. Introduction: four edits, one inserted paragraph, a new contribution list
intro = sec("I. Introduction")
intro = once(intro, "This project set out to build a dentist-facing assistant for caries and periodontal disease on such images; the caries aim is evaluated here, and the periodontal aim was not achieved (Section IX-F).",
             "This project set out to build a dentist-facing assistant for caries and periodontal disease on such images; the caries aim is evaluated here, and the periodontal aim was reached only as a patient-level radiographic estimate at one hospital, outside the six-stage pipeline (Sections IX-F and IX-G).")
intro = once(intro, "In the 49 task-relevant papers of our own structured review of 117 papers on tooth detection, caries and periodontal bone loss, we noticed no image-blind baseline (an observation from reading, not a systematic count).",
             "Our own audit counts the gap: of 49 task-relevant papers, 2 validate externally, and none of their extracted records shows an image-blind comparator (Section V).")
intro = once(intro, "**Our solution.**", PARTS["intro_review_paragraph"] + "\n\n**Our solution.**")
intro = once(intro, "RQ3: what does the pipeline show on outputs a fixed list cannot produce?",
             "RQ3: what does the pipeline show on outputs a fixed list cannot produce? RQ4: does a whole-radiograph estimate of radiographic bone loss, made outside the pipeline, beat image-blind priors on age and sex?")
intro = re.sub(r"^1\. An application.*?^4\. An evidence audit[^\n]*", lambda m: PARTS["contributions"], intro, count=1, flags=re.M | re.S)
assert "5. An evidence audit" in intro

# ---- VI. Theory: the flag-all floor closes subsection B
theory = sec("III. Theory")
theory = once(theory, "\n\n### C. Lesion agreement", "\n\n" + PARTS["floor_corollary"] + "\n\n### C. Lesion agreement")

# ---- VII. System: one bridging paragraph after the first
system = sec("IV. System")
system = once(system, "without retraining the rest {C030}.\n", "without retraining the rest {C030}.\n\n" + PARTS["system_bridge"] + "\n")

# ---- VIII. Data: the BRAR cohort, its row in Table 4, its pre-registration
data = sec("V. Data")
data = once(data, "\n\n**Table 4.**", "\n\n" + PARTS["brar_cohort"] + "\n\n**Table 4.**")
data = once(data, "| UFBA-425 | 425 | 11,591 teeth | numbering; no model trained on it |",
            "| UFBA-425 | 425 | 11,591 teeth | numbering; no model trained on it |\n| BRAR test | 197 | 197 patients, one OPG each | bone loss (Section IX-G); outside the six-stage pipeline |")
data = once(data, "as a same-machine control {L002}.", "as a same-machine control {L002}. " + PARTS["brar_rule"])

# ---- IX. Results: the flag's last sentence points on; RQ4 appended as subsection G
results = sec("VI. Results")
results = once(results, "stays withheld, and we make no periodontal claim {L004}.",
               "stays withheld, and we make no periodontal claim for the flag {L004}; Section IX-G tests a separate, patient-level estimate.")
results = results + "\n\n" + PARTS["brar_results"]

# ---- XI. Discussion: RQ4, the bone-loss reading in clinical implications, the roadmap
disc = sec("VII. Discussion")
disc = once(disc, " **What to report.**", " " + PARTS["rq4_discussion"] + " **What to report.**")
disc = once(disc, "needs clinical measures the radiograph does not carry [@tonetti2018staging] {C042}.",
            "needs clinical measures the radiograph does not carry [@tonetti2018staging] {C042}; the bone-loss estimate of Section IX-G is radiographic and patient-level, and is not a stage or grade either.")
disc = disc + "\n\n" + PARTS["roadmap"]

# ---- XII. Limitations: two bullets appended to the authors' list
lim = sec("VIII. Limitations")
lim = once(lim, "\n\nAdditional caveats.", "\n" + PARTS["limitations_extra"] + "\n\nAdditional caveats.")

out = "\n\n".join([
    PARTS["title"], PARTS["abstract"],
    "## I. Introduction\n\n" + intro,
    PARTS["review"],
    "## VI. Theory: What a Tooth-Level Score Measures\n\n" + theory,
    "## VII. System\n\n" + system,
    "## VIII. Data and Evaluation Protocol\n\n" + data,
    "## IX. Results\n\n" + results,
    PARTS["gap_closure"],
    "## XI. Discussion\n\n" + disc,
    "## XII. Limitations\n\n" + lim,
    PARTS["conclusion"], PARTS["availability"],
    "## Ethics Statement\n\n" + sec("Ethics Statement"),
    PARTS["acknowledgment"], "## References\n",
])
assert "Section II-" not in out and "Related Work" not in out
Path("journal_paper/paper_journal.md").write_text(out, encoding="utf-8")
print("wrote journal_paper/paper_journal.md:", len(out), "chars,", len(out.split()), "words")
print("abstract words:", len(PARTS["abstract"].split("**Index Terms**")[0].split()) - 2)
for m in sorted(set(re.findall(r"Sections? [IVX][^.;)]*", out)))[:80]: print("  ", m)
