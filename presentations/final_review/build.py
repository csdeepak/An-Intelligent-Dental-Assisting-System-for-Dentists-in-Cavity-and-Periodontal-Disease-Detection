#!/usr/bin/env python3
"""
Build the Capstone Final Review deck twice from one slide model:
  out/Capstone_Final_Review_PW26_MHR_06.pptx  -- on the PES Phase-3 template's own master
  out/Capstone_Final_Review_PW26_MHR_06.html  -- the same slides, one self-contained file

    python build.py [--assets assets] [--out out] [--video path/to/video.mp4]

Every number on a slide comes from a saved artefact; the source is named in the slide's
speaker notes (docs/results/model_metrics.md, research_paper/paper.md, the Phase 3 report, or
assets/test_0_report.json for the demo run of 8 Dec 2026).
"""
import argparse
import json
from pathlib import Path

from engine import (BAD, CARD, FOOT, GOOD, INK, INK2, LAV, MINT, MUTED, NAVY, NAVYT, ORANGE,
                    PEACH, ROSE, RULE, WARN, WHITE, Media, Slide, render_html, render_pptx)
from web import CSS, JS

HERE = Path(__file__).resolve().parent
NAME = "Capstone_Final_Review_PW26_MHR_06"
DEMO_URL = "http://localhost:8501"
META = dict(
    title="Capstone Final Review — PW26_MHR_06",
    subject="An Intelligent Dental Assisting System for Dentists in Cavity and Periodontal Disease Detection",
    author="Archana, AVSN Sai Srujan, Chennupati Gunadeep, C S Deepak (guide: Dr. Mamatha H R)",
    footer="UE23CS441A Capstone Project Phase – 3 · PES University · Team PW26_MHR_06 · "
           "Keys: P present · arrows move · N notes · L slide list · Esc exit",
)

SECTIONS = [
    ("s1", "The problem and why it matters"),
    ("s2", "Our survey: 47 papers, four system families"),
    ("s3", "Referenced papers: objective, method, finding"),
    ("s4", "Foundations we build on and the research gaps"),
    ("s5", "Our approach: six stages and how they work"),
    ("s6", "Evaluation design: the image-blind floor"),
    ("s7", "Results: what improved"),
    ("s8", "How we compare with the literature"),
    ("s9", "Live demo"),
    ("s10", "Outcomes, conclusion and next steps"),
]


def build(assets, out, video=None):
    A = lambda n: assets / n
    M = Media(out)
    logo = M.get(A("tpl_s3_83.png"), max_w=400)
    S = []

    def content(title, kicker, section, notes=""):
        s = Slide("content", title, kicker, notes, section)
        S.append(s)
        return s

    def fig(name, w=1600, **kw):
        return M.get(A(name), max_w=w, **kw)

    # ------------------------------------------------------------------ 1 title
    s = Slide("title", notes=(
        "Good morning. We are team PW26_MHR_06, guided by Dr. Mamatha H R. This final review "
        "tells the whole project as one story: the clinical problem, what the literature has "
        "done, the gaps we found, the system we built and how it works, the results, a live "
        "demo, and where the work goes next."))
    S.append(s)
    s.image(logo, 8.95, 0.0, 1.05, 1.28)
    s.text(0.24, 0.43, 8.66, 0.72, "**UE23CS441A – Capstone Project Phase – 3**", size=30,
           color="000000", anchor="m")
    s.text(2.18, 1.37, 4.97, 0.88, ["**SEMESTER - VII**", "**Capstone Final Review**"], size=20,
           color="000000", align="c", anchor="m")
    s.rect(4.05, 2.3, 1.23, 0.04, fill=ORANGE)
    rows = [("Project Title", "**An Intelligent Dental Assisting System for Dentists in Cavity "
             "and Periodontal Disease Detection**", 0.62),
            ("Project ID", "PW26_MHR_06", 0.33), ("Project Guide", "Dr. Mamatha H R", 0.33),
            ("Project Team", "PES1UG23CS098_123_160_907", 0.33)]
    y = 2.62
    for lab, val, h in rows:
        s.text(0.69, y, 1.62, h, lab, size=14, color="000000")
        s.text(2.27, y, 0.2, h, ":", size=14, color="000000")
        s.text(2.47, y, 6.75, h, val, size=14, color="000000")
        y += h + 0.02
    s.text(0, 5.31, 10, 0.28, "ARCHANA | SRUJAN | GUNADEEP | DEEPAK", size=8, color=FOOT,
           align="c", anchor="m", margin=(0, 0, 0, 0))

    # ------------------------------------------------------------------ 2 outline (filled later)
    outline = Slide("outline", notes=(
        "The talk follows the order the guidelines ask for: existing research, the gaps it "
        "leaves, our approach and its working principles, the results and improvements, a demo, "
        "and the outcome."))
    S.append(outline)

    # ------------------------------------------------------------------ 3 the story
    s = content("The project as one story", "OVERVIEW", "s1", notes=(
        "Six steps, left to right. The central question is in the band at the bottom: a "
        "tooth-level caries score can be earned just by knowing that caries is common on "
        "molars. Our project builds a full OPG-to-report assistant and proves, against an "
        "image-blind baseline, that its caries stage reads the radiograph. Sources: "
        "research_paper/paper.md Abstract, §VI; docs/results/model_metrics.md."))
    steps = [
        ("Problem", "Dentists chart up to 32 teeth on every OPG by eye; early caries is a faint shadow that is easy to miss."),
        ("Prior work", "47 surveyed papers: strong single tasks — numbering near 0.98, caries accuracies of 86–96%."),
        ("Gaps", "Few OPG-to-report systems; external tests rare; no study scored against a baseline that ignores the image."),
        ("Our approach", "Six stages: detect → number (FDI) → caries → severity → flag → per-tooth report, on a CPU."),
        ("Results", "Lesion detector F1 0.498 vs 0.358 for the best image-blind constant; +9.28 pts at four external sites."),
        ("Outcome", "Working demo (1.70 s/OPG), a paper for IEEE CONECCT 2027, a survey and the Phase 3 report."),
    ]
    x = 0.42
    for i, (h, b) in enumerate(steps, 1):
        fill = NAVY if i in (4, 5) else CARD
        hc, bc = (WHITE, "DCE4F5") if i in (4, 5) else (NAVY, INK2)
        s.rect(x, 1.25, 1.44, 2.55, fill=fill, r=0.08)
        s.numdot(x + 0.1, 1.36, 0.36, f"{i:02d}", fill=ORANGE, size=9)
        s.text(x + 0.08, 1.8, 1.3, 0.3, f"**{h}**", size=11.5, color=hc)
        s.text(x + 0.08, 2.12, 1.3, 1.62, b, size=9, color=bc)
        if i < 6:
            s.text(x + 1.43, 2.3, 0.13, 0.35, "**›**", size=14, color=ORANGE, align="c",
                   anchor="m", margin=(0, 0, 0, 0))
        x += 1.545
    s.rect(0.42, 3.98, 9.16, 1.2, fill=PEACH, r=0.08)
    s.rect(0.42, 4.08, 0.06, 1.0, fill=ORANGE)
    s.text(0.6, 4.04, 8.9, 0.3, "**The question the project answers**", size=11, color=ORANGE)
    s.text(0.6, 4.32, 8.9, 0.82, [
        "Does a tooth-level caries score show that a model ~~reads the radiograph~~ — or only "
        "that caries is common on molars? We built the assistant, derived the image-blind "
        "floor in closed form, and showed that reformulating caries as ^^lesion detection^^ "
        "clears it: **+13.94 points** of F1 on DENTEX and **+9.28 points** of lesion agreement "
        "over four external hospital sites."], size=10, color=INK)

    # ------------------------------------------------------------------ 4 problem
    s = content("Why panoramic radiographs need a second reader", "01 · THE PROBLEM", "s1", notes=(
        "The OPG is one exposure that shows every tooth and both jaws. Teeth are named in FDI "
        "notation: first digit the quadrant, second the position from the midline, so 16 is "
        "the upper-right first molar. Reading it is hard: radiographs find only 24–42% of "
        "carious lesions of any stage. Sources: paper.md §I (Hennig 2023; Schwendicke 2015); "
        "survey §1 for prevalence."))
    s.image(fig("R01_opg_primer.png", 1700), 0.42, 1.2, 4.95, 2.85)
    s.text(0.42, 4.08, 4.95, 0.95, [
        "Reading an OPG: quadrants Q1–Q4 and the FDI codes our Stage 2 assigned. Yellow: the "
        "expert's caries outlines. Dashed: the eight molars an image-blind constant names in "
        "every image. DENTEX test_120 (CC BY-NC-SA 4.0)."], size=8, color=MUTED, italic=True)
    s.card(5.55, 1.2, 4.03, 1.22, "One image, every tooth", [
        "The most widely taken extraoral dental X-ray: **78%** of 9,680 extraoral images in one "
        "department over 18 years, about **7 µSv** each. Teeth are charted in FDI notation."],
        size=9.5)
    s.card(5.55, 2.52, 4.03, 1.22, "Hard to read by eye", [
        "Radiographs find only **24–42%** of carious lesions of any stage (117 studies). Burn-out, "
        "Mach bands and overlapping contacts mimic lesions; up to **32 teeth** to chart."],
        size=9.5)
    s.card(5.55, 3.84, 4.03, 1.3, "A large burden", [
        "Caries affects about **2.3 billion** people; periodontal disease over **19%** of adults "
        "and is the leading cause of adult tooth loss. Junior clinicians feel the reading "
        "variability most."], size=9.5, fill=LAV)

    # ------------------------------------------------------------------ 5 problem statement + objectives
    s = content("Problem statement and objectives", "01 · THE PROBLEM", "s1", notes=(
        "The system must output a structured, per-tooth report — not a single label. Each entry "
        "is right only if three decisions are right in sequence, so identity errors bound "
        "everything after them. Objectives O1–O5 are from the Phase 3 report, Chapter 1."))
    s.card(0.42, 1.2, 4.5, 1.72, "Problem statement", [
        "Given one OPG, produce a report with **one record per tooth**: its box, its **FDI code**, "
        "a caries finding (none / caries / deep caries) and an abnormality flag — on a CPU in "
        "seconds, traceable to the exact models, stating its own limits."], fill=LAV, size=9.8)
    s.rect(0.42, 3.02, 4.5, 2.13, fill=CARD, r=0.07)
    s.text(0.52, 3.08, 4.3, 0.3, "**A report is a chain of three decisions**", size=11, color=NAVY)
    s.rect(0.6, 3.42, 4.14, 0.5, fill=WHITE, r=0.06, line=RULE)
    s.text(0.6, 3.42, 4.14, 0.5, "**P(entry correct) = P(D) · P(N | D) · P(F | D, N)**",
           size=11.5, color=NAVY, align="c", anchor="m")
    s.text(0.52, 3.98, 4.3, 1.15, [
        "D: the tooth is detected · N: numbered right · F: given the right finding.",
        "Caries clusters on molars, so a finding score can be earned by knowing **where decay "
        "usually is**. A tooth-level score means little until an **image-blind constant** is "
        "scored beside it."], size=9.3, color=INK2, sa=4)
    s.text(5.15, 1.15, 4.4, 0.3, "**Objectives**", size=12, color=NAVY)
    objs = [
        ("O1", "Integrate tooth detection, FDI numbering, caries analysis and an abnormality flag into one pipeline that writes a structured per-tooth report from a single OPG."),
        ("O2", "Run on commodity hardware without a GPU, and package the system for demonstration."),
        ("O3", "Evaluate every stage on held-out and external data, beside an image-blind baseline, with intervals that respect teeth clustered within radiographs."),
        ("O4", "Change a model only under a rule written before the evidence, and report the outcome either way."),
        ("O5", "Re-validate every Phase 2 result under the stricter, radiograph-level split."),
    ]
    y = 1.5
    for k, t in objs:
        s.chip(5.15, y + 0.04, 0.46, 0.26, k, fill=ORANGE, size=9)
        s.text(5.7, y - 0.02, 3.88, 0.72, t, size=9.4, color=INK)
        y += 0.73

    # ------------------------------------------------------------------ 6 survey overview
    s = content("Our survey: 47 deep-learning studies on panoramic dental AI", "02 · OUR SURVEY",
                "s2", notes=(
        "Our companion survey paper reviewed 47 studies from 2021 to 2026, found through five "
        "digital libraries, and sorted them into six functional categories. The counts are the "
        "survey's own. Phase 3 then re-checked every number it relies on against each study's "
        "published abstract."))
    s.rect(0.42, 1.2, 3.75, 3.95, fill=LAV, r=0.08)
    s.text(0.55, 1.28, 3.5, 0.28, "**Survey paper**", size=11, color=NAVY)
    s.text(0.55, 1.56, 3.5, 1.1, [
        "**Deep Learning for Panoramic Dental Radiographs: A Comprehensive Survey on Caries "
        "Detection, Periodontal Bone Loss Assessment and Explainable AI**"], size=9.8,
        color=INK)
    s.text(0.55, 2.62, 3.5, 0.45, "C S Deepak, Chennupati Gunadeep, Archana, AVSN Sai Srujan · "
           "guide Dr. Mamatha H R", size=8.5, color=MUTED, italic=True)
    s.text(0.55, 3.1, 3.5, 2.0, [
        "- **Sources:** IEEE Xplore, PubMed/MEDLINE, Scopus, Google Scholar, SpringerLink",
        "- **Query clusters:** caries, bone loss, multi-disease OPG, explainable AI, datasets",
        "- **Included:** DL on panoramic, bitewing or periapical images with quantitative results",
        "- **Corpus:** 25 papers from 2025, 17 from 2024, 2 each from 2026 and 2023, 1 from 2021",
    ], size=8.8, color=INK2, sa=3)
    cats = [
        ("C1", "Caries detection and severity", "18 papers", "Severity graded in only 2 of 18"),
        ("C2", "Periodontal disease and bone loss", "15 papers", "No system stages AAP/EFP I–IV on OPGs"),
        ("C3", "Multi-task and end-to-end OPG", "7 papers", "Structural tasks near ceiling; pathology harder"),
        ("C4", "Explainable AI", "3 of 47 papers", "Grad-CAM in two, attention maps in one (6.4%)"),
        ("C5", "Datasets and validation", "5 public sets", "~60% of studies use private single-centre data"),
        ("C6", "Segmentation and numbering", "4 papers", "Pooled sensitivity 0.92, specificity 0.94"),
    ]
    for i, (c, n, cnt, ins) in enumerate(cats):
        cx = 4.35 + (i % 2) * 2.64
        cy = 1.2 + (i // 2) * 1.33
        s.rect(cx, cy, 2.56, 1.25, fill=CARD, r=0.08)
        s.chip(cx + 0.1, cy + 0.1, 0.42, 0.24, c, fill=NAVY, size=8.5)
        s.text(cx + 0.58, cy + 0.06, 1.95, 0.34, f"**{cnt}**", size=11, color=ORANGE, anchor="m")
        s.text(cx + 0.1, cy + 0.4, 2.4, 0.3, f"**{n}**", size=9.3, color=NAVY)
        s.text(cx + 0.1, cy + 0.7, 2.4, 0.5, ins, size=8.6, color=INK2)

    # ------------------------------------------------------------------ 7 taxonomy
    s = content("Four system families — none delivers the full clinical chain", "02 · OUR SURVEY",
                "s2", notes=(
        "The survey sorts systems into single-task, multi-task, pipeline-based and end-to-end "
        "families. Detection is well covered; severity, quantification and explainability are "
        "not, and no family covers them all. Our system sits in the pipeline family and adds "
        "the missing identity, severity and reporting steps. Survey Table I and Fig. 2."))
    s.image(fig("p2_3_02_taxonomy.jpg", 1400), 0.42, 1.18, 4.6, 2.78)
    s.text(0.42, 3.98, 4.6, 0.3, "System-level taxonomy (survey Fig. 2; Phase 3 report Fig. 3.11).",
           size=7.5, color=MUTED, italic=True)
    s.image(fig("p2_7_01_task_hierarchy.jpg", 1400), 0.42, 4.32, 4.6, 0.36)
    s.text(0.42, 4.7, 4.6, 0.45, "Task hierarchy: structural stages are solved; severity, "
           "quantification, explainability and reporting are neglected.", size=7.5,
           color=MUTED, italic=True)
    Y, P, X = "~~✓~~", "Partial", "—"
    s.table(5.2, 1.2, [1.04, 0.5, 0.6, 0.6, 0.52, 0.56, 0.56], [
        ["Family", "Detect", "Localize", "Severity", "Quant.", "XAI", "Multi-disease"],
        ["Single-task", Y, P, X, X, X, X],
        ["Multi-task", Y, Y, X, X, P, P],
        ["Pipeline-based", Y, Y, X, P, X, X],
        ["End-to-end", Y, P, X, X, X, P],
    ], size=8, head_size=7.5, row_h=[0.4, 0.3, 0.3, 0.3, 0.3],
        aligns=["l", "c", "c", "c", "c", "c", "c"], bold_first_col=True)
    s.rect(5.2, 2.88, 4.38, 0.34, fill=PEACH, r=0.05)
    s.text(5.3, 2.88, 4.2, 0.34, "**Unified system with all six capabilities:** none in the "
           "reviewed corpus", size=8.8, color=ORANGE, anchor="m")
    s.text(5.2, 3.34, 4.38, 1.85, [
        "- **Single-task dominates** (18 caries, 15 periodontal papers): high scores, narrow scope.",
        "- **Pipelines** mirror how dentists reason, but an early error propagates — so each "
        "stage has to be measured on its own.",
        "- **Our position:** a pipeline that adds FDI identity, caries severity and a per-tooth "
        "report, with every stage scored separately.",
    ], size=9.3, color=INK2, sa=5)

    # ------------------------------------------------------------------ 8-12 referenced papers
    def papers(title, k, items, notes):
        s = content(title, f"03 · REFERENCED PAPERS · {k} OF 5", "s3", notes=notes)
        s.text(5.0, 0.88, 3.85, 0.26, "Figures reproduced from the cited papers, as in the Phase 2 report",
               size=7, color=MUTED, italic=True, align="r", anchor="m", margin=(0, 0, 0, 0))
        y = 1.17
        for it in items:
            h = 1.3
            s.rect(0.42, y, 9.16, h, fill=CARD, r=0.07)
            s.rect(0.5, y + 0.08, 1.35, h - 0.16, fill=WHITE, r=0.05, line=RULE)
            th = it["thumb"]
            if th[0] == "img":
                s.image(fig(th[1], 700), 0.54, y + 0.12, 1.27, h - 0.24)
            else:
                s.text(0.5, y + 0.16, 1.35, 0.42, f"**{th[1]}**", size=17, color=NAVY, align="c",
                       anchor="m")
                s.text(0.55, y + 0.6, 1.25, h - 0.72, th[2], size=7.5, color=MUTED, align="c")
            s.text(1.95, y + 0.04, 6.0, 0.27, f"~~{it['who']}~~ · {it['venue']}", size=10.2,
                   color=INK2, anchor="m")
            s.chip(7.95, y + 0.08, 1.55, 0.21, it["tag"], fill=PEACH, color=ORANGE, size=7.3)
            x = 1.95
            for head, w, key in (("OBJECTIVE", 1.6, "obj"), ("METHODOLOGY", 2.02, "meth"),
                                 ("FINDINGS", 1.88, "find"), ("GAP → OUR WORK", 1.88, "gap")):
                s.text(x, y + 0.32, w, 0.18, f"**{head}**", size=7, color=ORANGE)
                s.text(x, y + 0.47, w, h - 0.5, it[key], size=8.5, color=INK)
                x += w + 0.055
            y += h + 0.06
        return s

    papers("Referenced papers I — caries on panoramic radiographs", 1, [
        dict(who="Ayhan et al., 2025", venue="BMC Oral Health", tag="Caries · OPG",
             thumb=("img", "p2_2_01_yolov7_cbam.jpg"),
             obj="Detect caries hidden under fixed dental prostheses, where crowns and bridges obscure the tooth.",
             meth="1,004 OPGs, 90/10 split. Stage 1: YOLOv7 finds prosthesis regions (2,467 crops). Stage 2: YOLOv7 + CBAM attention detects caries.",
             find="Attention model: recall 0.827, precision 0.834, mAP 0.846, F1 0.830 on caries under prostheses.",
             gap="Internal split only; caries only — no tooth numbering, severity or periodontal output."),
        dict(who="Alharbi et al., 2023", venue="Applied Sciences", tag="Caries · OPG",
             thumb=("img", "p2_2_04_nested_unet.jpg"),
             obj="Segment carious cavities pixel by pixel on panoramic radiographs.",
             meth="U-Net vs U-Net++ vs U-Net3+ on 1,500 OPGs; nested skip connections merge multi-scale features to sharpen the cavity boundary.",
             find="U-Net3+ is the best of the three, with 95% testing accuracy.",
             gap="Pixel accuracy is dominated by healthy background, so it is not a tooth- or lesion-level measure."),
        dict(who="Asci et al., 2024", venue="Children (MDPI)", tag="Caries · paediatric OPG",
             thumb=("img", "p2_2_07_unet_pediatric.jpg"),
             obj="Segment caries in children's OPGs across primary, mixed and permanent dentition.",
             meth="U-Net trained on 6,075 paediatric OPGs; results reported per dentition group and overall.",
             find="Overall sensitivity 0.8269, precision 0.9123, F1 0.8675 — one model for three dentition stages.",
             gap="Children only; caries only; no severity grade or periodontal analysis."),
    ], notes=(
        "Each card gives the paper's objective, its method, its finding and what it leaves for "
        "us. Ayhan uses a two-stage YOLO design; Alharbi and Asci segment caries with U-Net "
        "variants. All three are single-task, internally validated and carry no tooth numbers. "
        "Figures as verified in Phase 3 report §3.2."))

    papers("Referenced papers II — benchmarks and other modalities", 2, [
        dict(who="Chen et al., 2024 (CariesXrays)", venue="AAAI", tag="Caries · OPG benchmark",
             thumb=("stat", "6,000", "OPGs with 13,783 expert lesion boxes"),
             obj="Detect subtle caries lesions in hospital-scale panoramic data.",
             meth="Releases CariesXrays (6,000 OPGs, 13,783 lesion boxes) and adds feature-pyramid contrastive learning (FPCL) to a detector.",
             find="FPCL reaches AP50 84.1, above off-the-shelf detectors on the benchmark.",
             gap="Boxes carry no tooth identity. We train our lesion detector on it and map each box to an FDI tooth."),
        dict(who="Pérez de Frutos et al., 2024 (AI-Dentify)", venue="BMC Oral Health",
             tag="Caries · bitewing", thumb=("img", "p2_2_09_ai_dentify.jpg"),
             obj="Detect proximal caries on bitewings, where neighbouring tooth surfaces overlap.",
             meth="YOLOv5, RetinaNet and EfficientDet trained on 13,887 HUNT4 bitewings and compared with dental clinicians.",
             find="YOLOv5 best: mean average precision 0.647, mean F1 0.548.",
             gap="Bitewing modality only; no periodontal analysis and no severity grade."),
        dict(who="Khuwaja et al., 2024", venue="IEEE INMIC", tag="Caries · phone photos",
             thumb=("img", "p2_2_02_intraoral_pipeline.jpg"),
             obj="Low-cost caries screening from smartphone photographs of the mouth.",
             meth="Compares YOLO, EfficientDet, MobileNet and ResNet-50 on intraoral photos; YOLOv8 + ResNet-50 built into a mobile app.",
             find="ResNet-50 most effective, MobileNet a strong alternative; the abstract reports no metric.",
             gap="Photos show only visible surfaces — no radiographic depth; not comparable with X-ray systems."),
    ], notes=(
        "CariesXrays matters most to us: it is the public lesion benchmark our Stage-3 lesion "
        "detector trains on. AI-Dentify shows detectors can approach clinicians on bitewings. "
        "Khuwaja targets accessibility with phone photographs."))

    papers("Referenced papers III — periodontal and multi-disease systems", 3, [
        dict(who="Jundaeng et al., 2025", venue="Frontiers in Dental Medicine",
             tag="Periodontal · OPG", thumb=("img", "p2_2_03_periodontal_dual_yolo.jpg"),
             obj="Automate alveolar bone-loss assessment and give each tooth a periodontal prognosis.",
             meth="2,000 enhanced OPGs from one device. YOLOv8 segments teeth, the CEJ and the bone level; bone loss → per-tooth prognosis.",
             find="Tooth segmentation 97% accuracy (F1 0.80); CEJ and bone level 98% accuracy (F1 0.90).",
             gap="One device; no caries. Shows that bone-loss measurement needs CEJ and crest landmarks."),
        dict(who="Chen et al., 2023", venue="Bioengineering", tag="Perio + caries · periapical",
             thumb=("img", "p2_2_05_two_stage_pipeline.jpg"),
             obj="Recognise periodontitis and caries on the same radiographs.",
             meth="Two stages: YOLOv7 detects teeth on periapical films; EfficientNet-B0 classifies each cropped tooth.",
             find="Periodontitis: ROC AUC 98.67%, precision–recall AUC 98.38%.",
             gap="The detect-then-classify chain we also use — on periapicals, not OPGs; no severity."),
        dict(who="Chmielewski et al., 2025", venue="Dentistry Journal", tag="Periodontal · clinical",
             thumb=("img", "p2_2_10_aap_efp_2018.jpg"),
             obj="Clinical difficulties of applying the 2018 AAP/EFP classification of periodontitis.",
             meth="Narrative review of diagnostic accuracy and inter- and intra-examiner agreement, with and without implementation aids.",
             find="Staging needs consistent, objective measurements; examiner agreement varies.",
             gap="No AI system. Explains why radiographic bone loss is one input to a periodontal diagnosis."),
    ], notes=(
        "Jundaeng is the most complete periodontal pipeline: it segments the cemento-enamel "
        "junction and the bone level. Chen 2023 uses the same detect-then-classify decomposition "
        "as our pipeline, on periapical films. Chmielewski explains what clinical staging needs."))

    papers("Referenced papers IV — panoramic analysis and classification", 4, [
        dict(who="Nassiri and Akhloufi, 2025", venue="Neural Computing and Applications",
             tag="Multi-condition · OPG", thumb=("img", "p2_2_06_yolo_panoramic.jpg"),
             obj="Automate panoramic X-ray analysis with YOLO-family detectors.",
             meth="A multi-step pipeline of YOLO models detecting teeth and dental conditions on OPGs.",
             find="One-stage YOLO detectors give fast inference suited to screening; a baseline design for tooth localisation.",
             gap="Supports our YOLO front end. (No indexed abstract, so its figures are not relied on.)"),
        dict(who="Kaushik and Sharma, 2025", venue="IEEE ICPC2T", tag="Classification · X-ray",
             thumb=("stat", "29,815", "dental X-ray images in five classes"),
             obj="Classify dental conditions on radiographs into five categories.",
             meth="DenseNet201 transfer learning (ImageNet weights, Adam optimiser) on 29,815 dental X-ray images.",
             find="Accuracy 91%; F1 0.95 for normal images and 0.91 for implants; cavity the weakest class.",
             gap="Image-level labels: no localisation, no tooth identity; accuracy hides class imbalance."),
        dict(who="Gamal et al., 2025", venue="IEEE IMSA", tag="Multi-condition · OPG",
             thumb=("stat", ">92%", "classification accuracy, CNN ensemble"),
             obj="Read OPGs for caries, impacted teeth, fillings and implants more reliably than one model.",
             meth="Transfer-learned CNNs combined into an ensemble.",
             find="More than 92% classification accuracy; the ensemble improves stability.",
             gap="Higher compute than one model; no lesion localisation and no severity grade."),
    ], notes=(
        "These three show the classification route: whole-image or crop labels with high "
        "accuracy but no tooth identity and no localisation — the gap a per-tooth report fills."))

    papers("Referenced papers V — systematic and narrative reviews", 5, [
        dict(who="Albano et al., 2024", venue="BMC Oral Health", tag="Review · caries",
             thumb=("stat", "20", "studies · QUADAS-2"),
             obj="How well does AI detect caries lesions on radiographs?",
             meth="Systematic review of 20 studies (5 periapical, 9 bitewing, 6 panoramic); risk of bias by QUADAS-2.",
             find="Sensitivity 0.44–0.86, specificity 0.85–0.98, accuracy 0.73–0.98, AUC 0.84–0.98.",
             gap="A wide spread: one accuracy figure needs an external test and a baseline to mean much."),
        dict(who="Iacob et al., 2025", venue="Dentistry Journal", tag="Review · bone loss",
             thumb=("stat", "20", "studies · PRISMA, PROSPERO"),
             obj="How effective is AI at detecting periodontal bone loss on 2D radiographs?",
             meth="PRISMA review registered in PROSPERO: 20 diagnostic-accuracy studies (2019–2024), QUADAS-2.",
             find="Heterogeneous accuracy indices and imaging protocols limit comparison and reproducibility.",
             gap="Why every number we report carries an interval, a cohort and a unit."),
        dict(who="Sastika and Marappan, 2025", venue="IEEE ICICKE", tag="Review · caries",
             thumb=("img", "p2_2_11_ai_caries_overview.jpg"),
             obj="Survey AI approaches for early caries detection.",
             meth="Literature review of CNN classifiers, YOLO detectors, U-Net segmentation and CNN ensembles.",
             find="Reported accuracies 85–99%, precisions 86–96%, F1 87–94%.",
             gap="No experiment; no multi-disease integration; deployment not treated."),
    ], notes=(
        "The reviews agree that reported accuracies are high but heterogeneous and hard to "
        "compare. That motivates our evaluation design: intervals, named cohorts, and a "
        "baseline that tells us what a score is worth."))

    # ------------------------------------------------------------------ 13 numbering & external validation studies
    s = content("Studies we measure ourselves against: numbering and generalisation",
                "03 · REFERENCED PAPERS · BENCHMARKS FOR OUR CLAIMS", "s3", notes=(
        "These papers set the bar for two of our claims. Numbering is reported near 0.98–0.9988 "
        "on detected, cropped teeth; we report it end to end, after detection. External "
        "validation is rare (31 of 516 studies) and models usually drop when tested elsewhere. "
        "Phase 3 report §3.3; paper.md §I–II."))
    rows = [["Study", "Objective", "Methodology", "Finding", "What it means for our work"],
            [["**Tuzoff et al., 2019**", "Dentomaxillofac. Radiol."], "Detect and number teeth on OPGs", "CNN detect-then-classify; 222 held-out OPGs", "Numbering sensitivity 0.9800 — expert level", "Scored on detected teeth; we score numbering end to end"],
            [["**Zancan et al., 2025**", "PLOS Digit. Health"], "Tooth numbering and cavity detection", "Tailored CNNs on tooth crops", "Class-averaged numbering accuracy 0.9988", "Curated crops are easier than numbering after detection"],
            [["**Bizjak and Robič, 2024**", "Inform. Med. Slov."], "Caries on DENTEX OPGs", "Two-step YOLOv8: enumerate, then detect caries", "Lesion sensitivity 0.70 internal, 0.67 external", "A rare external test; one pooled figure"],
            [["**Mureșanu et al., 2024**", "Diagnostics"], "Chart several conditions on OPGs", "YOLOv8 on 1,628 OPGs; 180 external OPGs, several centres", "Externally validated on a multi-centre set", "Multi-centre testing is feasible and needed"],
            [["**Krois et al., 2021**", "Sci. Rep."], "Do dental models generalise to a new centre?", "Train at one centre, test at another", "Apical-lesion F1 54.1% → 32.7%", "External drops are the norm, so we test externally"],
            [["**Mutlu et al., 2026**", "Odontology"], "Automated charting, YOLOv11 vs YOLOv12", "13 conditions; external test images", "mAP@0.5 0.857 → 0.806; weakest on caries", "Subtle pathology suffers most out of domain"],
            [["**Kim et al., 2019**", "Korean J. Radiol."], "How often is imaging AI tested externally?", "Review of 516 studies (Jan–Aug 2018)", "Only 31 (6%) validated externally", "We test on three cohorts, four external sites"],
            [["**Mohammad-Rahimi et al., 2022**", "J. Dent."], "Deep learning for caries detection", "Systematic review", "Panoramic accuracies 86.1–96.1%; study quality low", "The figures our image-blind floor puts in context"],
            [["**van Nistelrooij et al., 2024**", "BMC Oral Health"], "Combine public datasets", "OdontoAI masks + DENTEX boxes and diagnoses", "Segmentation, FDI and diagnoses together", "Precedent for our multi-corpus detector"]]
    s.table(0.42, 1.18, [1.78, 1.55, 1.95, 1.94, 1.94], rows, size=7.8, head_size=8,
            row_h=[0.26] + [0.4] * 9, margin=(0.05, 0.02, 0.05, 0.02))

    # ------------------------------------------------------------------ 14 foundations
    s = content("Methodological foundations we build on", "04 · FOUNDATIONS", "s4", notes=(
        "Our evaluation borrows proven ideas from other fields. Shortcut learning and the "
        "pneumonia hospital effect tell us what can go wrong; input-blind baselines from visual "
        "question answering and language inference tell us how to test for it; Lipton's F1 "
        "result gives our constant in closed form; calibration, selective classification and "
        "random-effects pooling complete the protocol. paper.md §II."))
    rows = [["Work", "Idea", "Finding", "How we use it"],
            ["**Geirhos et al., 2020** · Nat. Mach. Intell.", "Shortcut learning", "Models exploit any cue correlated with the label", "Test whether a caries score rides the molar prior"],
            ["**Zech et al., 2018** · PLoS Med.", "Pneumonia CNN across hospitals", "Hospital identity alone reached AUC 0.861", "Report per site: the prior moves with the cohort"],
            ["**DeGrave et al., 2021** · Nat. Mach. Intell.", "COVID-19 radiograph detectors", "Selected confounders over signal; failed at new hospitals", "Treat external cohorts as required"],
            ["**Goyal et al., 2017** · CVPR", "Visual question answering", "Models answered from language priors, not the image", "Inspires an input-blind baseline for teeth"],
            ["**Poliak et al., 2018** · *SEM", "Hypothesis-only inference", "Beats the majority class without the premise", "A constant that never sees the OPG"],
            ["**Lipton et al., 2014** · ECML-PKDD", "F1-optimal thresholding", "Optimal threshold = half the optimal F1", "Our constant in closed form: keep c iff pc > ½F1"],
            ["**Guo et al., 2017**; **Zadrozny and Elkan, 2002**", "Temperature scaling; isotonic regression", "Modern networks are overconfident; recalibration repairs it", "Calibration of the crop classifier: ECE 0.043"],
            ["**Geifman and El-Yaniv, 2017** · NeurIPS", "Selective classification", "Trade coverage for accuracy with a reject option", "Abstention: 0.932 → 0.980 at 75% coverage"],
            ["**DerSimonian and Laird, 1986**; **Higgins, 2002**", "Random-effects meta-analysis; I²", "Pool sites while allowing between-site variance", "Pool four Ningxia sites; interval for a new site"],
            ["**Bai et al., 2025** · Qwen2.5-VL", "General vision-language model", "Zero-shot visual reasoning", "VLM comparators with blank and noise controls"]]
    s.table(0.42, 1.18, [2.3, 1.85, 2.5, 2.51], rows, size=8, row_h=[0.26] + [0.37] * 10,
            margin=(0.05, 0.02, 0.05, 0.02))

    # ------------------------------------------------------------------ 15 capability table
    s = content("Capability comparison with the reviewed systems", "04 · RESEARCH GAPS", "s4", notes=(
        "Phase 3 report Table 3.1. A tick means the capability is reported in the study's "
        "abstract. Only Bizjak and Robič combine numbering, caries and an external cohort, and "
        "none reports an image-blind baseline. Our system covers every column; the periodontal "
        "column is an abnormality flag trained on Tufts expert masks."))
    Y, X = "~~✓~~", "—"
    rows = [["Study", "Tooth detection", "FDI numbering", "Caries", "Periodontal / bone",
             "External cohort", "Image-blind baseline"],
            ["Ayhan et al. 2025", X, X, Y, X, X, X],
            ["Jundaeng et al. 2025", Y, X, X, Y, X, X],
            ["Alharbi et al. 2023", X, X, Y, X, X, X],
            ["Asci et al. 2024", X, X, Y, X, X, X],
            ["Chen et al. 2024 (CariesXrays)", X, X, Y, X, X, X],
            ["Mureșanu et al. 2024", X, X, X, X, Y, X],
            ["Zancan et al. 2025", X, Y, Y, X, X, X],
            ["van Nistelrooij et al. 2024", Y, Y, Y, X, X, X],
            ["Bizjak and Robič 2024", Y, Y, Y, X, Y, X],
            ["**This project**", "^^✓^^", "^^✓^^", "^^✓^^", "^^✓^^ ᵃ", "^^✓^^", "^^✓^^"]]
    s.table(0.42, 1.18, [2.56, 1.1, 1.1, 1.1, 1.1, 1.1, 1.1], rows, size=9, head_size=8.5,
            row_h=[0.42] + [0.29] * 10, aligns=["l"] + ["c"] * 6, highlight={10: PEACH},
            bold_first_col=False)
    s.text(0.42, 4.55, 9.16, 0.25, "✓ reported in the study's abstract · — not reported there. "
           "ᵃ An abnormality flag trained on Tufts expert masks.", size=7.5, color=MUTED,
           italic=True)
    s.rect(0.42, 4.82, 9.16, 0.36, fill=NAVYT, r=0.06)
    s.text(0.55, 4.82, 8.9, 0.36, "**Only this project covers all six capabilities — and it is "
           "the only one that scores itself against a baseline that never looks at the image.**",
           size=9.5, color=NAVY, anchor="m")

    # ------------------------------------------------------------------ 16 research gaps
    s = content("Research gaps", "04 · RESEARCH GAPS", "s4", notes=(
        "The survey found five field-wide gaps. Phase 3 sharpened three that a per-tooth "
        "report must answer: build the full OPG-to-report chain with numbering under detector "
        "output, test externally site by site, and score against an image-blind floor. Survey "
        "§14; Phase 3 report §3.5."))
    s.text(0.42, 1.15, 4.5, 0.3, "**From our survey of 47 papers**", size=11.5, color=NAVY)
    gaps = [("G1", "Task fragmentation", "No OPG system does caries, severity, periodontal assessment and explanation together."),
            ("G2", "Severity staging deficit", "2 of 18 caries papers grade severity; no AAP/EFP staging on OPGs."),
            ("G3", "Explainability at 6.4%", "Only 3 of 47 papers show why a model decided."),
            ("G4", "Dataset fragmentation", "About 60% use private single-centre data; I² of 88–96% in meta-analyses."),
            ("G5", "Workflow disconnection", "Boxes and masks, rarely a structured report a dentist can use.")]
    y = 1.5
    for k, h, t in gaps:
        s.rect(0.42, y, 4.5, 0.67, fill=CARD, r=0.06)
        s.chip(0.52, y + 0.19, 0.42, 0.27, k, fill=NAVY, size=8.5)
        s.text(1.03, y + 0.04, 3.85, 0.26, f"**{h}**", size=9.8, color=NAVY)
        s.text(1.03, y + 0.29, 3.85, 0.38, t, size=8.6, color=INK2)
        y += 0.73
    s.text(5.12, 1.15, 4.46, 0.3, "**Sharpened in Phase 3 — what this project answers**",
           size=11.5, color=ORANGE)
    g3 = [("1", "Few complete OPG-to-report systems", "Few systems number teeth under detector output and attach findings to those numbers; most report a sub-task on curated crops."),
          ("2", "External validation is rare and pooled", "Only 31 of 516 imaging-AI studies validated externally — and usually as one pooled number, not site by site."),
          ("3", "No image-blind floor", "Caries concentrates on a few tooth positions, so a tooth-level score cannot show a system reads the image unless a constant that never reads it is scored beside it.")]
    y = 1.5
    for k, h, t in g3:
        s.rect(5.12, y, 4.46, 1.15, fill=PEACH, r=0.07)
        s.text(5.2, y + 0.05, 0.5, 0.6, f"**{k}**", size=26, color=ORANGE, align="c")
        s.text(5.75, y + 0.07, 3.75, 0.27, f"**{h}**", size=10.2, color=INK)
        s.text(5.75, y + 0.35, 3.75, 0.8, t, size=8.8, color=INK2)
        y += 1.22

    # ------------------------------------------------------------------ 17 gap -> response
    s = content("From each gap to our response", "04 · RESEARCH GAPS → OUR APPROACH", "s4", notes=(
        "Each gap maps to a concrete part of the system or the evaluation, and to the number "
        "that shows it was delivered. All figures are in docs/results/model_metrics.md."))
    rows = [["Gap", "Our response", "Evidence"],
            ["**Fragmented tasks, no report**", "Six-stage OPG → per-tooth JSON record and overlay, on a CPU", "95.34 M parameters · 1.70 s per OPG · Streamlit + Docker"],
            ["**Numbering only on crops**", "Numbering scored end to end, after detection, on three corpora", "92.8% DENTEX · 63.5% Tufts · 77.2% UFBA-425 (widened)"],
            ["**No image-blind floor**", "Closed-form constant (eight molars) scored beside every system", "Lesion detector +13.94 pts F1 over the best constant"],
            ["**External tests rare, pooled**", "Three cohorts; four Ningxia hospital sites reported one by one", "+9.28 pts [+4.72, +13.73] lesion agreement, sites pooled"],
            ["**Severity deficit**", "Stage 3b grades caries vs deep caries, tested once, pre-registered", "Macro-F1 0.772 [0.711, 0.828] vs 0.483 for a position prior"],
            ["**Trust and explainability**", "Calibrated confidence, abstention, and limits printed in every report", "ECE 0.136 → 0.043 · +4.76 pts accuracy at 75% coverage"],
            ["**Bone loss**", "A radiograph-level bone-loss regressor (BRAR cohort)", "MAE 0.104 vs 0.136 for age + sex · AUC 0.898 (>33% loss)"]]
    s.table(0.42, 1.18, [2.25, 3.65, 3.26], rows, size=9, row_h=[0.28] + [0.5] * 7,
            highlight={}, margin=(0.07, 0.03, 0.07, 0.03))

    # ------------------------------------------------------------------ 18 solution & RQs
    s = content("Our solution and research questions", "05 · OUR APPROACH", "s5", notes=(
        "We kept the stages separate rather than one multi-task network, so each stage can be "
        "scored, swapped and audited on its own data. Three research questions drive the "
        "evaluation; four contributions come out of it. paper.md §I."))
    s.card(0.42, 1.2, 4.6, 1.15, "Design principle", [
        "A **modular six-stage pipeline** instead of one multi-task network — so every stage "
        "can be **scored, swapped and audited** on its own held-out data, and improved without "
        "retraining the rest."], fill=LAV, size=9.5)
    rqs = [("RQ1", "Does tooth-level agreement separate the pipeline from an image-blind constant — on development data and on external cohorts?"),
           ("RQ2", "Does reformulating caries from classifying tooth crops to localising lesions in the whole image — a task a fixed list cannot do — separate them?"),
           ("RQ3", "What does the pipeline deliver that a fixed list cannot: tooth numbering, calibrated confidence and abstention?")]
    y = 2.47
    for k, t in rqs:
        s.rect(0.42, y, 4.6, 0.84, fill=CARD, r=0.07)
        s.chip(0.52, y + 0.27, 0.55, 0.3, k, fill=NAVY, size=9.5)
        s.text(1.15, y + 0.05, 3.8, 0.76, t, size=9.3, color=INK, anchor="m")
        y += 0.9
    s.rect(5.2, 1.2, 4.38, 3.95, fill=NAVY, r=0.08)
    s.text(5.35, 1.28, 4.1, 0.32, "**Contributions**", size=12, color=WHITE)
    contrib = [("1", "**F1-optimal thresholding applied to caries scoring:** the best image-blind tooth list, in closed form."),
               ("2", "**A constant-baseline protocol:** two metric families, three cohorts, four external sites, paired cluster-bootstrap intervals."),
               ("3", "**Caries reformulated as lesion detection,** adopted under a rule written before training — it clears the floor externally while flagging fewer teeth."),
               ("4", "**A full evidence audit** of every stage: held-out, unseen and external results, each with its interval.")]
    y = 1.68
    for k, t in contrib:
        s.numdot(5.35, y + 0.03, 0.34, k, fill=ORANGE, size=9.5)
        s.text(5.8, y - 0.02, 3.68, 0.86, t, size=9.4, color="E2E8F0")
        y += 0.86

    # ------------------------------------------------------------------ 19 architecture
    s = content("System architecture: six stages, one per-tooth report", "05 · OUR APPROACH", "s5",
                notes=(
        "Input OPG on the left. Stage 1 detects teeth, Stage 2 gives each an FDI code, Stage 3a "
        "localises caries lesions over the whole image (the crop classifier is kept as the "
        "comparison arm), Stage 3b grades severity, Stage 4 flags expert-marked abnormality, and "
        "Stages 5–6 fuse everything on the FDI code into a JSON record and an overlay. "
        "paper.md Fig. 3."))
    s.image(fig("R06_architecture.png", 2000), 0.42, 1.17, 9.16, 3.08)
    tiles = [("95.34 M", "learnable parameters in the default configuration"),
             ("1.70 s", "per OPG on a laptop CPU — no GPU needed"),
             ("6 stages", "one JSON record per tooth + an annotated overlay"),
             ("SHA-256", "pinned checkpoints; per-stage limits in every report")]
    for i, (b, l) in enumerate(tiles):
        s.tile(0.42 + i * 2.32, 4.36, 2.2, 0.82, b, l, big_size=17, label_size=8.3,
               color=ORANGE if i == 1 else NAVY, fill=CARD, line=None)

    # ------------------------------------------------------------------ 20 identity stages
    s = content("Working principle I — detecting and numbering every tooth", "05 · WORKING PRINCIPLES",
                "s5", notes=(
        "Stage 1 is a one-stage YOLOv11l detector trained on three corpora. Stage 2 crops each "
        "tooth, scores all 32 FDI codes with a ResNet18 plus four box-position features, and the "
        "Hungarian algorithm makes the assignment one-to-one. The table is paper.md Table 1; the "
        "UFBA-425 corpus was never seen by any of our models."))
    s.card(0.42, 1.2, 4.55, 1.9, "Stage 1 · Tooth detection (YOLOv11l, 25.31 M)", [
        "- Trained on **Tufts + DENTEX + a Kaggle FDI set** in equal shares; 1,024 px input.",
        "- One forward pass predicts boxes and confidences over a grid; non-maximum "
        "suppression (IoU 0.50) removes duplicates; confidence ≥ 0.25.",
        "- Runs on the OPG rotated 90° and rotates boxes back, so callers pass an upright image."],
        size=9.2, sa=3)
    s.card(0.42, 3.2, 4.55, 1.95, "Stage 2 · FDI numbering (ResNet18 + position, 11.19 M)", [
        "- Crop 1.5× the tooth box → a score for each of the **32 FDI codes**, plus four "
        "box-position features.",
        "- **Hungarian assignment** (Kuhn 1955) makes codes one-to-one — no code used twice.",
        "- Codes below confidence 0.30 are marked unsure, so the report says when to look again."],
        size=9.2, sa=3)
    s.text(5.15, 1.15, 4.43, 0.3, "**Identity, measured end to end**", size=11.5, color=NAVY)
    s.table(5.15, 1.5, [1.4, 0.8, 0.8, 1.43], [
        ["Corpus", "Detected", "Numbered", "End to end"],
        ["DENTEX (in-domain)", "99.6%", "93.2%", "**92.8%** [90.6, 94.9]"],
        ["Tufts test", "89.3%", "71.1%", "**63.5%** [59.3, 67.5]"],
        ["UFBA-425, unseen", "66.6%", "66.8%", "**44.5%** [42.4, 46.6]"],
        ["UFBA-425, widened", "95.6%", "80.8%", "**77.2%** [75.2, 79.1]"],
    ], size=8.8, row_h=[0.3, 0.36, 0.36, 0.36, 0.36], aligns=["l", "c", "c", "c"],
        bold_first_col=True)
    s.rect(5.15, 3.42, 4.43, 1.73, fill=PEACH, r=0.07)
    s.text(5.27, 3.48, 4.2, 1.65, [
        "**Why this matters:** a report entry is only right if the tooth is found **and** "
        "numbered right. We are the first in our review to publish this end-to-end figure.",
        "- **99.6%** of DENTEX teeth detected; **51 of 63** wrong codes are off by just one position.",
        "- On UFBA-425, a corpus **no model trained on**, widening images to panoramic shape "
        "lifts numbering to **77.2%**."], size=9.1, color=INK, sa=4)

    # ------------------------------------------------------------------ 21 finding stages
    s = content("Working principle II — finding caries and writing the report", "05 · WORKING PRINCIPLES",
                "s5", notes=(
        "The default caries stage is a whole-image lesion detector: it never sees a tooth code, "
        "so it cannot express a positional prior except by drawing boxes, each of which is "
        "charged if wrong. The crop classifier is retained as the comparison arm. Severity, the "
        "abnormality flag and the report follow. paper.md §IV; Phase 3 report Ch. 7."))
    cards = [
        (0.42, 1.2, "Stage 3a · Lesion detector", "DEFAULT", GOOD, [
            "YOLOv11l reads the **whole image** at 1,024 px; 9,600 samples per epoch from "
            "**4,800 CariesXrays + 650 DENTEX** images.",
            "Each lesion box goes to the **tooth that contains most of it** — so a finding "
            "always lands on an FDI-coded tooth. It never sees a tooth code."]),
        (5.08, 1.2, "Stage 3a · Crop classifier", "COMPARISON ARM", WARN, [
            "ResNet18 on each tight tooth crop → P(caries), **isotonic-calibrated**.",
            "Kept as the comparison arm throughout, and the source of our calibration and "
            "abstention results."]),
        (0.42, 3.22, "Stage 3b · Severity", "PRE-REGISTERED", NAVY, [
            "ResNet18 grades each flagged tooth **caries vs deep caries** (DENTEX labels).",
            "Retrained on an image-level split and **tested once** under a pre-registration."]),
        (5.08, 3.22, "Stage 4 → Stages 5–6 · Flag and report", "OUTPUT", NAVY, [
            "Stage 4 flags crops overlapping a **Tufts expert abnormality** mask (apical "
            "lesions, sclerosis, cysts).",
            "Stages 5–6 join everything on the **FDI code** → JSON record + overlay, with "
            "checkpoint hashes and per-stage limitations."]),
    ]
    for x, y, h, tag, col, body in cards:
        s.rect(x, y, 4.5, 1.93, fill=CARD, r=0.08)
        s.rect(x, y + 0.12, 0.05, 1.69, fill=col)
        s.text(x + 0.14, y + 0.08, 3.0, 0.3, f"**{h}**", size=11, color=NAVY)
        s.chip(x + 3.1, y + 0.12, 1.28, 0.22, tag, fill=WHITE, color=col, size=7.3)
        s.text(x + 0.14, y + 0.44, 4.25, 1.45, [f"- {b}" for b in body], size=9.4, color=INK2, sa=4)

    # ------------------------------------------------------------------ 22 image-blind floor
    s = content("The image-blind floor, in closed form", "06 · EVALUATION DESIGN", "s6", notes=(
        "A constant answers the same set of tooth codes for every image. Its F1 has a closed "
        "form, and adding a code helps only if that code's caries prevalence exceeds half the "
        "current F1 — the set form of Lipton's F1/2 rule. Fitted on 78 excluded images, the rule "
        "picks exactly the eight first and second molars. paper.md §III-B, Fig. 2."))
    s.rect(0.42, 1.2, 5.05, 1.9, fill=LAV, r=0.08)
    s.text(0.55, 1.26, 4.8, 0.3, "**A constant names the same teeth in every image**", size=11, color=NAVY)
    s.rect(0.6, 1.6, 4.7, 0.5, fill=WHITE, r=0.06, line=RULE)
    s.text(0.6, 1.6, 4.7, 0.5, "**F1(S) = 2 · Σ  n꜀  ⁄  ( |S| · N + P )**", size=13, color=NAVY,
           align="c", anchor="m")
    s.text(0.55, 2.15, 4.8, 0.95, [
        "N images, P carious teeth, n꜀ images with code c carious, p꜀ = n꜀ / N.",
        "Adding code c raises F1 **if and only if  p꜀ > ½ · F1(S)** — so the best constant is "
        "the most prevalent codes, cut where the rule first fails."], size=9.2, color=INK2, sa=4)
    s.rect(5.62, 1.2, 3.96, 1.9, fill=NAVY, r=0.08)
    s.text(5.76, 1.26, 3.7, 0.3, "**Result**", size=11, color=WHITE)
    s.text(5.76, 1.56, 3.7, 0.5, "**{16, 17, 26, 27, 36, 37, 46, 47}**", size=13.5,
           color="FBBF77")
    s.text(5.76, 2.05, 3.7, 1.0, [
        "The eight first and second molars. **F1 0.392** on its fit images, **0.320** on the 164 "
        "scored DENTEX images; recall 0.600. Refit on 10,000 resamples: median **0.320**."],
        size=9.2, color="E2E8F0")
    s.image(fig("R05_positional_prior.png", 2000), 0.42, 3.2, 6.45, 1.94)
    s.rect(7.0, 3.2, 2.58, 1.95, fill=PEACH, r=0.08)
    s.text(7.1, 3.26, 2.4, 1.85, [
        "**Why it matters**",
        "A score that cannot beat this floor shows nothing a prevalence table doesn't. "
        "Beating it — on the same images — is evidence the model **reads the radiograph**."],
        size=9.2, color=INK, sa=4)

    # ------------------------------------------------------------------ 23 protocol
    s = content("Evaluation protocol: cohorts, metrics and statistics", "06 · EVALUATION DESIGN", "s6",
                notes=(
        "Five public cohorts, each with a clear role. DENTEX is development data; Ningxia's four "
        "test sets are external and were never trained or tuned on; UFBA-425 is a corpus no "
        "model saw. Two metric families, cluster-bootstrap intervals over images, and "
        "random-effects pooling over sites. paper.md §V, Table 4."))
    s.table(0.42, 1.2, [1.45, 0.62, 1.38, 1.6], [
        ["Cohort", "Images", "Unit", "Role"],
        ["DENTEX disease", "164", "936 teeth, 477 carious", "Development"],
        ["Ningxia, 4 sites", "337", "1,013 lesions", "External; never trained or tuned on"],
        ["CariesXrays", "1,200", "2,815 lesions", "Lesion detector's validation split"],
        ["Tufts test", "143", "3,760 teeth", "Numbering, Stage 4 (held out)"],
        ["UFBA-425", "425", "11,591 teeth", "Numbering; no model trained on it"],
    ], size=8.6, row_h=[0.28, 0.42, 0.42, 0.42, 0.38, 0.42], bold_first_col=True,
        aligns=["l", "c", "l", "l"])
    s.card(0.42, 3.72, 5.05, 1.43, "Leakage control", [
        "MD5 hashing found **86 DENTEX images** byte-identical to training images; all are "
        "excluded, leaving 164 scored. A perceptual-hash search of 1,389 more images found no "
        "further copy. Splits are by image, never by crop."], size=9.1, fill=MINT,
        head_color=GOOD)
    s.card(5.62, 1.2, 3.96, 1.3, "Two metric families", [
        "**FDI-set F1** — micro over teeth; charges detection and numbering errors.",
        "**Lesion agreement** — share of expert lesions on flagged teeth, read beside the number flagged."],
        size=8.9, sa=3)
    s.card(5.62, 2.6, 3.96, 1.2, "Statistics", [
        "95% cluster-bootstrap intervals over images (10,000 resamples); paired differences in "
        "points; DerSimonian–Laird and HKSJ over four sites."], size=8.9)
    s.card(5.62, 3.9, 3.96, 1.25, "Comparators and controls", [
        "Same 164 images: both Stage-3a arms, **Qwen2.5-VL-32B / 7B** zero-shot, the constant; "
        "blank and random-noise images as content-free controls."], size=8.9, fill=LAV)

    # ------------------------------------------------------------------ 24 RQ1/RQ2 headline
    s = content("RQ1–RQ2: the lesion detector clears the image-blind floor", "07 · RESULTS", "s7",
                notes=(
        "FDI-set F1 on the same 164 DENTEX images. The lesion detector reaches 0.498; the best "
        "image-blind constant, restricted to the molars our front end found, reaches 0.358 — a "
        "lead of 13.94 points with an interval well clear of zero. Both general vision-language "
        "models score below the constant. model_metrics.md, current front end; DENTEX is "
        "in-domain for the tooth detector."))
    s.bars(0.42, 1.18, 5.45, 3.97,
           ["Lesion detector (ours, default)", "Crop classifier (ours)",
            "Constant on detected molars", "Image-blind constant (8 molars)",
            "Qwen2.5-VL-32B, zero-shot", "Qwen2.5-VL-7B, zero-shot"],
           [0.498, 0.362, 0.358, 0.320, 0.246, 0.149],
           [NAVY, ORANGE, "94A3B8", "B6C0CF", "7A869A", "7A869A"], vmax=0.6, label_w=2.25,
           size=9.5, title="FDI-set F1 · 164 DENTEX images · 477 carious teeth")
    s.tile(6.05, 1.2, 3.53, 1.18, "+13.94 pts", "F1 lead of the lesion detector over the best "
           "image-blind constant · 95% CI [+9.63, +18.15]", color=GOOD, big_size=22,
           fill=MINT, line=None)
    s.tile(6.05, 2.48, 3.53, 1.18, "+17.80 pts", "over the fixed eight-molar constant "
           "(0.498 vs 0.320) · 95% CI [+13.48, +22.02]", color=NAVY, big_size=22, fill=CARD,
           line=None)
    s.tile(6.05, 3.76, 3.53, 1.38, "2× the VLM", "A purpose-built 95 M-parameter pipeline beats "
           "a 33.45 B-parameter vision-language model (0.498 vs 0.246) on a laptop CPU.",
           color=ORANGE, big_size=22, fill=PEACH, line=None)

    # ------------------------------------------------------------------ 25 external
    s = content("RQ2 external: the lead holds at other hospitals", "07 · RESULTS", "s7", notes=(
        "Lesion agreement on three cohorts, with the number of teeth each system flagged in "
        "brackets. On Ningxia — four test sets from hospitals our models never trained on — the "
        "lesion detector finds more lesions than the constant while flagging 39% fewer teeth: "
        "+9.28 points, interval +4.72 to +13.73. It leads at three of the four sites. "
        "model_metrics.md; F_ningxia_random_effects.json."))
    s.table(0.42, 1.17, [2.2, 1.6, 1.6, 1.75, 2.01], [
        ["Cohort (expert lesions)", "Crop classifier", "Image-blind constant", "Lesion detector",
         "Detector − constant"],
        ["**Ningxia, 4 sites** (1,013)", "0.600 (3,104)", "0.591 (2,410)", "**0.684** (1,465)",
         "^^+9.28^^ [+4.72, +13.73]"],
        ["**CariesXrays** (2,815)", "0.379 (5,808)", "0.604 (8,457)", "**0.757** (2,596)",
         "^^+15.38^^ [+12.96, +17.73]"],
        ["**DENTEX** (479)", "0.802 (1,439)", "0.630 (988)", "0.595 (603)",
         "−3.55 [−10.11, +2.64]"],
    ], size=9, row_h=[0.3, 0.36, 0.36, 0.36], aligns=["l", "c", "c", "c", "c"],
        highlight={1: MINT})
    s.text(0.42, 2.58, 9.16, 0.24, "Lesion agreement (teeth flagged). CariesXrays is the lesion "
           "detector's validation split; DENTEX outlines whole teeth, which favours flagging many teeth.",
           size=7.5, color=MUTED, italic=True)
    s.image(fig("P7_ningxia_sites.png", 1600), 0.42, 2.88, 4.6, 2.3)
    s.rect(5.2, 2.9, 4.38, 2.25, fill=CARD, r=0.08)
    s.text(5.33, 2.96, 4.15, 2.15, [
        "**What the external result shows**",
        "- **More lesions with fewer flags:** 0.684 agreement from 1,465 flagged teeth, against "
        "the constant's 0.591 from 2,410.",
        "- **Leads at three of four sites:** +16.91, +11.73 and +13.98 points at test2, test3 "
        "and test4.",
        "- **Random-effects pooled lead +9.61 points**, I² 81% — the sites differ, so we report "
        "each one."], size=9.1, color=INK2, sa=4)

    # ------------------------------------------------------------------ 26 RQ3
    s = content("RQ3: what a constant can never give — identity, confidence, abstention", "07 · RESULTS",
                "s7", notes=(
        "Three outputs no fixed list can produce. Numbering end to end; abstention, where "
        "declining the 25% least confident teeth lifts accuracy from 0.932 to 0.980; and "
        "calibration, where isotonic regression cuts expected calibration error from 0.136 to "
        "0.043. model_metrics.md; PAPER_MATERIAL.md §8.15."))
    cols = [0.42, 3.53, 6.64]
    heads = ["Numbering, end to end", "Abstention (selective prediction)", "Calibration"]
    for x, h in zip(cols, heads):
        s.text(x, 1.15, 2.94, 0.3, f"**{h}**", size=11, color=NAVY)
    for i, (b, l) in enumerate([("92.8%", "DENTEX, 936 teeth (in-domain)"),
                                ("63.5%", "Tufts test, 3,760 teeth"),
                                ("77.2%", "UFBA-425, unseen corpus, widened")]):
        s.tile(0.42, 1.5 + i * 0.86, 2.94, 0.78, b, l, big_size=18, label_size=8.5,
               color=NAVY if i else GOOD, fill=CARD, line=None)
    s.text(0.42, 4.1, 2.94, 1.05, "Off-by-one is the main error: 51 of 63 wrong codes; only "
           "6 of 932 detected teeth land in a wrong quadrant.", size=8.8, color=INK2)
    s.image(fig("c4_coverage_accuracy_arm3c.png", 1400, crop=(0, 40, 880, 704)), 3.53, 1.5, 2.94, 2.2)
    s.text(3.53, 3.75, 2.94, 1.4, [
        "Accuracy **0.932 → 0.980** when the 25% least confident teeth are deferred: "
        "**+4.76 pts** [+3.29, +6.54]. At the pre-registered threshold 0.30: coverage 96.1%, "
        "accuracy 0.941. A shuffled-confidence control gains nothing (−0.06)."],
        size=8.8, color=INK2)
    s.image(fig("caries_gate_isotonic.png", 1000), 6.64, 1.5, 2.94, 2.2)
    s.text(6.64, 3.75, 2.94, 1.4, [
        "Crop classifier ECE **0.136 → 0.043** (−68%) with isotonic regression; Brier 0.137 → "
        "0.098. Temperature scaling alone was not enough (0.152) — so we report the method "
        "that works."], size=8.8, color=INK2)

    # ------------------------------------------------------------------ 27 why the floor matters
    s = content("Why the floor matters: it exposes what a plain score hides", "07 · RESULTS", "s7",
                notes=(
        "Our shortcut test on 863 held-out crops: the crop classifier's score on teeth not "
        "annotated as carious climbs with the base rate of their position, from 0.075 on incisors "
        "to 0.478 on molars. Vision-language models answer the population prior even to a blank "
        "image. This is exactly what the image-blind floor is designed to catch — and why our "
        "lesion detector's lead over it is meaningful. paper.md Table 2, §VI-F."))
    s.table(0.42, 1.18, [1.12, 0.55, 0.66, 0.92, 0.9, 1.3], [
        ["Tooth type", "Crops", "Base rate", "Mean score, not carious", "Not carious, flagged",
         "Within-type AUC"],
        ["Incisor", "266", "0.017", "0.075", "0.039", "0.681"],
        ["Canine", "129", "0.023", "0.087", "0.016", "0.748"],
        ["Premolar", "221", "0.157", "0.273", "0.268", "0.781"],
        ["Molar", "247", "0.343", "0.478", "0.482", "0.781"],
        ["All, within type", "863", "—", "—", "—", "**0.745** [0.660, 0.842]"],
    ], size=8.6, row_h=[0.42, 0.29, 0.29, 0.29, 0.29, 0.32], aligns=["l", "c", "c", "c", "c", "c"],
        bold_first_col=True)
    s.text(0.42, 3.15, 5.45, 2.0, [
        "**Our test detects a positional prior at work:** a crop classifier's score on healthy "
        "molars is 6× its score on healthy incisors, tracking the training base rate.",
        "- It still carries real lesion signal: **within-type AUC 0.745**, and AP 0.550 against "
        "0.296 for position alone.",
        "- The **lesion detector** never sees a tooth code — which is why we made it the default "
        "and why its lead over the floor is evidence of reading the image."], size=9.1,
        color=INK2, sa=4)
    s.rect(6.05, 1.18, 3.53, 3.97, fill=LAV, r=0.08)
    s.text(6.17, 1.24, 3.3, 0.3, "**General VLMs answer the prior**", size=11, color=NAVY)
    s.table(6.17, 1.6, [1.12, 0.96, 1.21], [
        ["Image shown", "Qwen-7B", "Qwen-32B"],
        ["Blank grey", "26, 36", "NONE"],
        ["Random noise", "26, 36", "the 8 molars"],
    ], size=8.6, row_h=[0.28, 0.3, 0.3], aligns=["l", "c", "c"], bold_first_col=True)
    s.text(6.17, 2.58, 3.3, 2.5, [
        "Shown no anatomy at all, both models name **caries-prone molars** — the population "
        "prior, not the image.",
        "Zero-shot FDI-set F1: **0.246** (32B) and **0.149** (7B), below the constant's 0.320.",
        "**Our pipeline is the only system on the ladder that beats the floor.**"],
        size=9.1, color=INK2, sa=5)

    # ------------------------------------------------------------------ 28 qualitative
    s = content("What the lesion detector sees that a constant cannot", "07 · RESULTS", "s7", notes=(
        "Left: the lesion detector's boxes and flagged teeth; right: the constant's eight fixed "
        "molars on the same image; yellow: the expert's caries outlines. Row (a) finds all seven "
        "lesions, including incisor 12 and premolars no constant would name. Rows were chosen by "
        "rule, not by eye. paper.md Fig. 5 (R03)."))
    s.image(fig("R03_outcomes.png", 2000), 0.42, 1.13, 5.95, 4.07)
    s.rect(6.5, 1.15, 3.08, 4.0, fill=CARD, r=0.08)
    s.text(6.62, 1.21, 2.85, 3.9, [
        "**Reading the image, case by case**",
        "- **(a) 7 of 7 lesions found**, with only 9 teeth flagged — including incisor 12 and "
        "premolars 33–35 that no fixed list would name.",
        "- **(b) 2 of 3 lesions** with just 4 teeth flagged — this is our demo image.",
        "- The constant names **the same eight molars in every image**, whatever the image shows.",
        "- Images chosen **by rule**: the most lesions fully matched, the walkthrough image, and "
        "the most lesions unmatched — not by eye."], size=9.1, color=INK2, sa=5)

    # ------------------------------------------------------------------ 29 severity, stage 4, BRAR
    s = content("Severity grading and bone-loss estimation", "07 · RESULTS", "s7", notes=(
        "Stage 3b, retrained on DENTEX's image-level split and tested once under a "
        "pre-registration, reaches macro-F1 0.772 against 0.483 for an image-blind position "
        "prior. Stage 4a was re-validated with a radiograph-level split, which is the rigorous "
        "way to test it. The BRAR model estimates worst-tooth radiographic bone loss from the "
        "OPG alone and beats an age-and-sex model. model_metrics.md Phase 2 severity, Stage 4a, "
        "BRAR Target B."))
    for x, h in zip([0.42, 3.53, 6.64], ["Stage 3b · Caries severity", "Stage 4a · Re-validated rigorously",
                                       "Bone loss from the OPG (BRAR)"]):
        s.text(x, 1.15, 2.94, 0.3, f"**{h}**", size=11, color=NAVY)
    s.tile(0.42, 1.5, 2.94, 1.15, "0.772", "macro-F1 [0.711, 0.828] on 395 held-out crops from 98 "
           "radiographs — vs **0.483** for a position prior", color=GOOD, big_size=24,
           fill=MINT, line=None)
    s.text(0.42, 2.75, 2.94, 2.4, [
        "- Tested **once**, under a pre-registration.",
        "- Three seeds: 0.745–0.817 — stable across runs.",
        "- Finds **79%** of deep lesions (66 of 84); 66 of its 116 deep-caries calls are right.",
        "- A severity grade is something only **2 of 18** surveyed caries papers provide."],
        size=8.9, color=INK2, sa=4)
    s.image(fig("P5_stage4_correction.png", 1400), 3.53, 1.5, 2.94, 1.6)
    s.text(3.53, 3.15, 2.94, 2.0, [
        "- Re-split **by radiograph**, so no patient's crops sit on both sides.",
        "- Held-out: **95.9–98.6% specificity** across three seeds — few false alarms.",
        "- Learns from **Tufts expert abnormality masks** (apical lesions, sclerosis, cysts).",
        "- Phase 2's crop-level figure was replaced by this stricter one, in the open."],
        size=8.9, color=INK2, sa=4)
    s.tile(6.64, 1.5, 1.42, 1.15, "0.104", "MAE on 197 held-out patients", color=GOOD,
           big_size=20, fill=MINT, line=None)
    s.tile(8.16, 1.5, 1.42, 1.15, "0.898", "AUC for >33% bone loss", color=NAVY, big_size=20,
           fill=CARD, line=None)
    s.text(6.64, 2.75, 2.94, 2.4, [
        "- A ResNet18 reading **only the radiograph** estimates worst-tooth bone loss (0–1 of "
        "root length).",
        "- Beats a model on **age + sex**: MAE 0.136, AUC 0.813 (+0.084 [+0.031, +0.142]).",
        "- Meets its **pre-registered** rule — the path to a real periodontal measurement."],
        size=8.9, color=INK2, sa=4)

    # ------------------------------------------------------------------ 30 build on / differ
    s = content("How we build on — and differ from — the literature", "08 · COMPARISON", "s8", notes=(
        "For each aspect: what the referenced work does, and what our project takes from it and "
        "adds. The CariesXrays figure for our detector is on our own seed-42 split, since the "
        "official split is not public, so it is indicative rather than head-to-head."))
    s.table(0.42, 1.17, [1.4, 3.6, 4.16], [
        ["Aspect", "Referenced work", "Our project — builds on → differs"],
        ["**Detection**", "YOLO detectors (Ayhan, Nassiri, Jundaeng, Bizjak)", "YOLOv11l on three corpora; detection quality measured through numbering"],
        ["**Decomposition**", "Detect-then-classify on periapicals (Chen 2023)", "Same tooth-centric chain on OPGs, plus FDI identity and a per-tooth report"],
        ["**Caries**", "Crop classifiers, U-Nets; FPCL AP50 84.1 on CariesXrays (Chen 2024)", "Whole-image lesion detector, AP50 0.845 on our CariesXrays split, mapped to FDI teeth"],
        ["**Numbering**", "0.98–0.9988 on detected, cropped teeth (Tuzoff, Zancan)", "End to end after detection, including a corpus no model saw (77.2% widened)"],
        ["**Validation**", "Internal splits; one pooled external figure (Bizjak, Mureșanu)", "Three cohorts, four external sites, each reported, plus random effects"],
        ["**Baseline**", "None reported in the reviewed papers", "Closed-form image-blind constant scored beside every system"],
        ["**Trust**", "Grad-CAM in 3 of 47 surveyed papers", "Calibrated confidence, abstention, and limits printed in every report"],
        ["**Bone loss**", "CEJ and bone-level segmentation (Jundaeng)", "OPG-only bone-loss regressor (BRAR): AUC 0.898 for >33% loss"],
    ], size=8.8, row_h=[0.28] + [0.44] * 8, margin=(0.07, 0.03, 0.07, 0.03))

    # ------------------------------------------------------------------ 31 improvements
    s = content("What our approach improves — and why it is better", "08 · COMPARISON", "s8", notes=(
        "Four headline improvements, each with its interval, and the six reasons the design is "
        "more trustworthy than a single accuracy figure. Numbering +34.40 points is the "
        "multi-corpus detector against the previous one on DENTEX (in-domain)."))
    big = [("+13.94 pts", "caries F1 over the best image-blind constant (DENTEX)", GOOD, MINT),
           ("+9.28 pts", "lesion agreement at 4 external sites — with 39% fewer flags", NAVY, CARD),
           ("+34.40 pts", "end-to-end numbering from the multi-corpus detector (58.4% → 92.8%)", NAVY, CARD),
           ("+0.289", "macro-F1 for caries severity over a position prior (0.772 vs 0.483)", ORANGE, PEACH)]
    for i, (b, l, c, f) in enumerate(big):
        x = 0.42 + (i % 2) * 2.3
        y = 1.2 + (i // 2) * 2.0
        s.tile(x, y, 2.2, 1.9, b, l, color=c, fill=f, line=None, big_size=24, label_size=10.5)
    s.rect(5.12, 1.2, 4.46, 3.9, fill=NAVY, r=0.08)
    s.text(5.27, 1.26, 4.2, 0.32, "**Why the approach is better**", size=12, color=WHITE)
    s.text(5.27, 1.62, 4.2, 3.45, [
        "- **Measures the whole chain** — detection × numbering × finding — not a sub-task on curated crops.",
        "- **Proves the image is read:** every claim is paired with an image-blind floor on the same images.",
        "- **Generalisation tested, not assumed:** per-site external results with random effects.",
        "- **Rules before evidence:** model changes adopted only under pre-registered rules.",
        "- **Trustworthy outputs:** calibrated, able to abstain, limits printed beside every number.",
        "- **Deployable:** CPU only, 1.70 s per OPG, Streamlit + Docker; 210 tests pass and 215 "
        "manuscript numbers are checked against saved artefacts."], size=9.3, color="E2E8F0", sa=5)

    # ------------------------------------------------------------------ 32 demo
    demo = M.get(A("app_demo_main.png"), max_w=1836)
    s = content("Live demo: upload an OPG, get a per-tooth report", "09 · LIVE DEMO", "s9", notes=(
        "Recorded run, 8 December 2026: DENTEX test_0, a held-out image no model trained on, "
        "uploaded to app.py. The six stages run locally on CPU. In the HTML version, the button on "
        "the screenshot swaps in the running app at localhost:8501. "
        "Start it with: streamlit run app.py (or docker run -p 8501:8501 opg-demo)."))
    s.image(demo, 0.42, 1.17, 6.1, 3.55, link=DEMO_URL, live=DEMO_URL, border=RULE,
            name="Demo app screenshot")
    s.text(0.42, 4.75, 6.1, 0.42, "Real run, 8 Dec 2026 — DENTEX test_0 (held out): **30 teeth** "
           "detected, 28 assessable, **30 distinct FDI codes**, **4 caries-positive** teeth.",
           size=8.5, color=MUTED)
    steps = [("1", "Upload an OPG (PNG or JPG) in the browser."),
             ("2", "All six stages run **locally on the CPU** — no cloud call, no GPU."),
             ("3", "Overlay: **orange** = finding, **blue** = no finding, '?' = numbering unsure."),
             ("4", "Per-tooth table and a downloadable **JSON report** (opg-report/1.7)."),
             ("5", "Model versions and per-stage notes shown under every result.")]
    y = 1.17
    for k, t in steps:
        s.numdot(6.7, y + 0.02, 0.3, k, fill=ORANGE, size=9)
        s.text(7.08, y - 0.03, 2.5, 0.55, t, size=9, color=INK)
        y += 0.56
    s.rect(6.7, 4.0, 2.88, 1.15, fill=NAVY, r=0.07)
    s.text(6.8, 4.04, 2.7, 1.08, [
        "**Run it**",
        "``streamlit run app.py``",
        "``docker run -p 8501:8501 opg-demo``",
        f"[[Open {DEMO_URL}|{DEMO_URL}]]"], size=8.4, color=WHITE, sa=2)

    # ------------------------------------------------------------------ 33 demo walkthrough
    rep = json.loads(A("test_0_report.json").read_text(encoding="utf-8"))
    teeth = {t["fdi"]: t for t in rep["teeth"]}
    over = M.get(A("test_0_overlay.jpg"), max_w=1650, crop=(600, 400, 2250, 1220))
    s = content("Demo result on a held-out image", "09 · LIVE DEMO", "s9", notes=(
        "The overlay from the same run. Four teeth flagged; the expert annotated caries on 26, "
        "45 and 48. The pipeline found 26 and 45, and graded 45 as deep caries. Teeth 24 and 42 "
        "are marked unsure because their numbering confidence is below 0.30. Scores are read "
        "from assets/test_0_report.json."))
    s.image(over, 0.42, 1.17, 5.75, 2.86, border=RULE, name="Demo overlay")
    s.text(0.42, 4.06, 5.75, 0.3, "Orange: tooth with a caries finding · blue: no finding · "
           "'?': numbering confidence below 0.30. DENTEX test_0, CC BY-NC-SA 4.0.", size=7.8,
           color=MUTED, italic=True)
    s.rect(0.42, 4.4, 5.75, 0.76, fill=MINT, r=0.07)
    s.text(0.55, 4.43, 5.5, 0.7, [
        "**Expert-annotated caries on 26 and 45 — both found**, with 45 graded deep caries; "
        "30 teeth detected and **30 distinct FDI codes** with no duplicates, in one CPU pass."],
        size=9.2, color=INK, anchor="m")
    rows = [["FDI", "Finding", "Lesion score", "Severity score", "Expert label"]]
    exp = {26: "^^caries^^", 45: "^^caries^^", 36: "root canal", 46: "—"}
    for fdi in (26, 45, 36, 46):
        c = teeth[fdi]["caries"]
        rows.append([f"**{fdi}**", c["finding"].replace("_", " "), f"{c['gate_confidence']:.2f}",
                     f"{c['severity_confidence']:.2f}", exp[fdi]])
    s.table(6.32, 1.17, [0.48, 0.95, 0.6, 0.65, 0.58], rows, size=8.6, head_size=7.8,
            row_h=[0.42, 0.34, 0.34, 0.34, 0.34], aligns=["c", "l", "c", "c", "c"],
            highlight={1: MINT, 2: MINT})
    s.card(6.32, 3.1, 3.26, 2.06, "Reading the record", [
        f"- Tooth 36: detection {teeth[36]['detection_confidence']:.2f}, numbering "
        f"{teeth[36]['fdi_confidence']:.4f}.",
        "- Lesion score = detection confidence of the box; severity from Stage 3b.",
        "- Every tooth carries an **assessable** flag and the model hashes."], size=8.8, sa=3)

    # ------------------------------------------------------------------ 34 demo json
    t36 = teeth[36]
    j = {k: t36[k] for k in ("fdi", "quadrant", "position", "fdi_confidence", "detection_confidence")}
    j["caries"] = {k: t36["caries"][k] for k in ("finding", "gate_confidence", "severity",
                                                   "severity_confidence")}
    j["bone_loss"] = {k: t36["bone_loss"][k] for k in ("finding", "confidence")}
    j["assessable"] = t36["assessable"]
    jtxt = json.dumps(j, indent=1).replace('"', "”")
    jl = [ln.replace("”", '"') for ln in jtxt.split("\n")]
    s = content("Demo output: the structured report behind the overlay", "09 · LIVE DEMO", "s9", notes=(
        "Every tooth becomes one JSON record with its box, FDI code, confidences, caries finding "
        "and severity, the Stage-4 flag and an assessable flag. The page also shows the model "
        "versions and per-stage notes directly under the results."))
    s.rect(0.42, 1.17, 4.25, 3.98, fill="0F172A", r=0.07)
    s.text(0.55, 1.22, 4.05, 0.28, f"**{rep['schema_version']} · tooth 36 · DENTEX test_0**",
           size=8.5, color="FBBF77")
    s.text(0.55, 1.5, 4.05, 3.6, [f"``{ln}``" for ln in jl], size=8.3, color="E2E8F0")
    s.image(M.get(A("app_demo_limits.png"), max_w=1836), 4.85, 1.17, 4.73, 3.45, border=RULE,
            name="Demo notes block")
    s.text(4.85, 4.66, 4.73, 0.5, "The page prints each stage's evidence and model versions "
           "under every result, and offers the full JSON as a download.", size=8.5,
           color=MUTED, italic=True)

    # ------------------------------------------------------------------ project video (optional)
    if video:
        jpg = video.with_suffix(".jpg")
        poster = M.get(jpg if jpg.exists() else video.parent / "brag.jpg", max_w=1600, quality=88)
        s = content("Project video: the whole story in under five minutes", "09 · VIDEO", "s9",
                    notes=(
            "A narrated, captioned 4 min 47 s walk through the same storyline as this deck: the "
            "problem, the survey and the gaps, the six-stage pipeline and the demo run on DENTEX "
            "test_0, the results, and the outcome. Play it here, or use the chapter times on the "
            "right to jump to a part. Every number in it is one of the numbers on these slides. "
            "Radiograph: DENTEX test_0 (CC BY-NC-SA 4.0)."))
        cc = video.parent / "captions.srt"
        s.video(video, poster, 0.42, 1.12, 6.4, 3.6, name="Project video (4 min 47 s)",
                captions=cc if cc.exists() else None)
        s.text(0.42, 4.78, 6.4, 0.4, "Narrated and captioned · 1920×1080 · radiograph: DENTEX "
               "test_0 (CC BY-NC-SA 4.0), held out from training.", size=8.5, color=MUTED,
               italic=True)
        s.rect(7.0, 1.12, 2.58, 3.6, fill=CARD, r=0.07)
        s.text(7.12, 1.18, 2.36, 0.32, "**Chapters**", size=12, color=NAVY)
        chapters = [("0:09", "Problem: 32 teeth charted by eye"),
                    ("0:36", "Prior work: 47 papers, the gaps, the image-blind floor"),
                    ("1:37", "Approach: six stages, then the demo on a held-out OPG"),
                    ("2:28", "Results: the floor cleared, four external sites, numbering, "
                             "trust, severity"),
                    ("4:15", "Outcome: deliverables and next steps")]
        y = 1.6
        for t, lab in chapters:
            s.chip(7.12, y + 0.02, 0.52, 0.24, t, size=8.5)
            s.text(7.72, y - 0.02, 1.8, 0.56, lab, size=8.8, color=INK2)
            y += 0.6

    # ------------------------------------------------------------------ 35 outcomes
    s = content("Outcomes and deliverables", "10 · OUTCOMES", "s10", notes=(
        "Six deliverables. The paper is being prepared for IEEE CONECCT 2027, whose submission "
        "deadline is 15 December 2026; its six-page cut is ready. Verification figures are from "
        "the Phase 3 report, Table 9.x (re-run 6 Nov 2026)."))
    outs = [("Research paper", "Reading the Radiograph or the Prior? — a tooth-level OPG system evaluated against image-blind baselines and external cohorts. Target: IEEE CONECCT 2027 (deadline 15 Dec 2026); six-page cut ready.", NAVY, LAV),
            ("Survey paper", "47 studies (2021–2026), a system-level taxonomy, five field-wide gaps and a research roadmap.", NAVY, CARD),
            ("Working system", "Six-stage CLI, Streamlit demo and Docker image; 95.34 M parameters; 1.70 s per OPG on a CPU.", GOOD, MINT),
            ("Phase 3 report", "The successor of the Phase 2 report: design, methodology, results and user manual.", NAVY, CARD),
            ("Verification", "210 tests pass; 215 of 215 manuscript numbers asserted against artefacts; 12 of 12 data invariants hold.", GOOD, MINT),
            ("Open record", "Every result logged with its date and source; hash-pinned checkpoints; pre-registered rules.", ORANGE, PEACH)]
    for i, (h, b, c, f) in enumerate(outs):
        x = 0.42 + (i % 3) * 3.09
        y = 1.2 + (i // 3) * 2.0
        s.rect(x, y, 2.98, 1.9, fill=f, r=0.08)
        s.rect(x, y, 2.98, 0.07, fill=c)
        s.text(x + 0.12, y + 0.14, 2.75, 0.32, f"**{h}**", size=11.5, color=c)
        s.text(x + 0.12, y + 0.48, 2.75, 1.38, b, size=9.2, color=INK2)

    # ------------------------------------------------------------------ 36 conclusion & future
    s = content("Conclusion and next steps", "10 · CONCLUSION", "s10", notes=(
        "We built a complete OPG-to-report assistant that runs on a CPU and showed, against an "
        "image-blind floor, that its lesion-detection caries stage reads the radiograph — on "
        "development data and at external hospitals. Next steps extend it toward periodontal "
        "measurement, explanations and clinical evaluation. Phase 3 report Ch. 11."))
    s.rect(0.42, 1.2, 4.55, 3.95, fill=NAVY, r=0.08)
    s.text(0.57, 1.26, 4.3, 0.32, "**Conclusion**", size=12, color=WHITE)
    s.text(0.57, 1.62, 4.3, 3.45, [
        "- A **complete OPG → per-tooth report assistant**: detection, FDI numbering, caries, "
        "severity, an abnormality flag and a JSON report, on a laptop CPU.",
        "- **Proven to read the image:** the lesion detector beats the closed-form image-blind "
        "floor by **+13.94 pts** F1 and leads at external hospitals by **+9.28 pts**.",
        "- **Identity measured end to end** — up to **92.8%** — with calibrated confidence and "
        "abstention a fixed list can never give.",
        "- A reusable **evaluation protocol** for any tooth-level dental AI claim."],
        size=9.6, color="E2E8F0", sa=6)
    s.text(5.15, 1.15, 4.43, 0.3, "**Next steps**", size=12, color=NAVY)
    fut = [("Periodontal measurement", "CEJ and bone-crest landmarks, building on the BRAR bone-loss regressor."),
           ("Explanations", "Grad-CAM saliency on the overlay, as planned in Phase 2."),
           ("Calibrated lesion scores", "Calibrate the detector, so the default path also abstains."),
           ("Numbering along the arch", "Reduce the remaining off-by-one codes."),
           ("Clinical evaluation", "A reader study with dentists and healthy controls."),
           ("Publication", "Submit to IEEE CONECCT 2027, then a journal version.")]
    y = 1.5
    for h, t in fut:
        s.rect(5.15, y, 4.43, 0.56, fill=CARD, r=0.06)
        s.rect(5.15, y + 0.08, 0.05, 0.4, fill=ORANGE)
        s.text(5.27, y + 0.02, 4.25, 0.26, f"**{h}**", size=9.6, color=NAVY)
        s.text(5.27, y + 0.26, 4.25, 0.3, t, size=8.7, color=INK2)
        y += 0.61

    # ------------------------------------------------------------------ 37-38 references
    refs1 = [
        "**Referenced studies (Phase 3 report §3.2)**",
        "Ayhan et al., Detection of dental caries under fixed dental prostheses … deep learning methods, BMC Oral Health, 2025.",
        "Khuwaja et al., AI-Powered Dental Caries Detection, IEEE INMIC, 2024.",
        "Jundaeng et al., Advanced AI-assisted panoramic radiograph analysis for periodontal prognostication and alveolar bone loss detection, Front. Dent. Med., 2025.",
        "Alharbi et al., Detection of Cavities from Dental Panoramic X-ray Images Using Nested U-Net Models, Appl. Sci., 2023.",
        "Chen et al., Deep Learning-Based Recognition of Periodontitis and Dental Caries in Dental X-ray Images, Bioengineering, 2023.",
        "Nassiri and Akhloufi, YOLO-based panoramic dental X-ray image analysis, Neural Comput. Appl., 2025.",
        "Asci et al., A Deep Learning Approach to Automatic Tooth Caries Segmentation in Panoramic Radiographs of Children …, Children, 2024.",
        "Chen et al., CariesXrays: Enhancing Caries Detection in Hospital-Scale Panoramic Dental X-rays via Feature Pyramid Contrastive Learning, AAAI, 2024.",
        "Pérez de Frutos et al., AI-Dentify: Deep learning for proximal caries detection on bitewing x-ray — HUNT4 Oral Health Study, BMC Oral Health, 2024.",
        "Albano et al., Artificial intelligence for radiographic imaging detection of caries lesions: a systematic review, BMC Oral Health, 2024.",
        "Kaushik and Sharma, DenseNet201-Powered Dental Radiograph Classification …, IEEE ICPC2T, 2025.",
        "Iacob et al., Automated Detection of Periodontal Bone Loss in 2D Radiographs Using AI: A Systematic Review, Dent. J., 2025.",
        "Chmielewski et al., The 2018 Classification of Periodontitis: Challenges from Clinical Perspective, Dent. J., 2025.",
        "Gamal et al., Automated Diagnosis of Dental Conditions in Panoramic X-Rays with Ensemble Deep Learning Models, IMSA, 2025.",
        "Sastika and Marappan, AI-Driven Approaches for Enhancing Early Detection of Dental Caries, IEEE ICICKE, 2025.",
        "**Numbering, caries reviews and external validation**",
        "Tuzoff et al., Tooth detection and numbering in panoramic radiographs using CNNs, Dentomaxillofac. Radiol., 2019.",
        "Zancan et al., AI-powered precision in dental radiographic analysis using tailored CNNs …, PLOS Digit. Health, 2025.",
        "Bizjak and Robič, Advancing Dental Caries Detection in Panoramic X-rays: A Two-Step Deep Learning Approach, Inform. Med. Slov., 2024.",
        "Mureșanu et al., Automating Dental Condition Detection on Panoramic Radiographs …, Diagnostics, 2024.",
    ]
    refs2 = [
        "Krois et al., Generalizability of deep learning models for dental image analysis, Sci. Rep., 2021.",
        "Mutlu et al., Deep Learning-Based Automated Diagnostic Charting on Panoramic Radiography: YOLOv11 vs YOLOv12, Odontology, 2026.",
        "Kim et al., Design characteristics of studies reporting the performance of AI algorithms for diagnostic analysis of medical images, Korean J. Radiol., 2019.",
        "Mohammad-Rahimi et al., Deep learning for caries detection: A systematic review, J. Dent., 2022.",
        "van Nistelrooij et al., Combining public datasets for automated tooth assessment in panoramic radiographs, BMC Oral Health, 2024.",
        "**Methods**",
        "Geirhos et al., Shortcut learning in deep neural networks, Nat. Mach. Intell., 2020.",
        "Zech et al., Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs, PLoS Med., 2018.",
        "DeGrave et al., AI for radiographic COVID-19 detection selects shortcuts over signal, Nat. Mach. Intell., 2021.",
        "Goyal et al., Making the V in VQA matter, CVPR, 2017.  ·  Poliak et al., Hypothesis only baselines in natural language inference, *SEM, 2018.",
        "Lipton et al., Optimal Thresholding of Classifiers to Maximize F1 Measure, ECML-PKDD, 2014.",
        "Guo et al., On Calibration of Modern Neural Networks, ICML, 2017.  ·  Zadrozny and Elkan, Transforming Classifier Scores into Accurate Multiclass Probability Estimates, KDD, 2002.",
        "Geifman and El-Yaniv, Selective classification for deep neural networks, NeurIPS, 2017.",
        "DerSimonian and Laird, Meta-analysis in clinical trials, Control. Clin. Trials, 1986.  ·  Higgins and Thompson, Quantifying heterogeneity in a meta-analysis, Stat. Med., 2002.",
        "Bai et al., Qwen2.5-VL Technical Report, arXiv:2502.13923, 2025.  ·  Jocher and Qiu, Ultralytics YOLO11, 2024.",
        "He et al., Deep Residual Learning for Image Recognition, CVPR, 2016.  ·  Kuhn, The Hungarian method for the assignment problem, Naval Res. Logist. Q., 1955.",
        "**Data and clinical background**",
        "Panetta et al., Tufts Dental Database, IEEE JBHI, 2022.  ·  Hamamci et al., DENTEX, arXiv:2305.19112, 2023.",
        "Li et al., A Multi-center Dental Panoramic Radiography Image Dataset (Ningxia), J. Imaging Inform. Med., 2024.  ·  Budagam et al., OralBBNet (UFBA-425), arXiv:2406.03747, 2024.",
        "Xia et al., BRAR dataset, Scientific Data, 2025.  ·  Schwendicke et al., Radiographic caries detection: systematic review and meta-analysis, J. Dent., 2015.",
        "Hennig et al., Frequency of Dental X-ray Diagnostics in Children and Adolescents, Diagnostics, 2023.",
        "**Our survey:** Deepak, Gunadeep, Archana, Srujan — Deep Learning for Panoramic Dental Radiographs: A Comprehensive Survey on Caries Detection, Periodontal Bone Loss Assessment and Explainable AI.",
    ]
    for k, refs in ((1, refs1), (2, refs2)):
        s = content(f"References ({k} of 2)", "REFERENCES", "s10", notes=(
            "Every reference resolves to an entry checked against Crossref, OpenAlex, Semantic "
            "Scholar or arXiv in November 2026 (Phase 3 report §3.1)."))
        half = (len(refs) + 1) // 2
        for c, part in enumerate((refs[:half], refs[half:])):
            s.text(0.42 + c * 4.66, 1.17, 4.5, 4.08, part, size=8.2, color=INK2, sa=2.4)

    # ------------------------------------------------------------------ thank you
    s = Slide("thanks", notes="Thank you. We are happy to take questions, and to run the live demo on any OPG.")
    S.append(s)
    s.image(logo, 9.08, 0.07, 0.81, 0.97)
    s.text(1.5, 1.95, 7.0, 0.95, "**THANK  YOU**", size=48, color="000000", align="c", anchor="m")
    s.rect(4.4, 2.98, 1.2, 0.05, fill=ORANGE)
    s.text(1.5, 3.12, 7.0, 0.4, "Questions and discussion", size=16, color=MUTED, align="c")
    s.text(1.5, 3.6, 7.0, 0.35, f"Live demo: [[{DEMO_URL}|{DEMO_URL}]]  ·  Team PW26_MHR_06  ·  "
           "Guide: Dr. Mamatha H R", size=10, color=INK2, align="c")
    s.text(0, 5.31, 10, 0.28, "ARCHANA | SRUJAN | GUNADEEP | DEEPAK", size=8, color=FOOT,
           align="c", anchor="m", margin=(0, 0, 0, 0))

    # ------------------------------------------------------------------ outline content (now that numbering is known)
    first = {}
    for i, sl in enumerate(S, 1):
        if sl.section and sl.section not in first:
            first[sl.section] = i
    last = {}
    for i, sl in enumerate(S, 1):
        if sl.section:
            last[sl.section] = i
    o = outline
    o.image(logo, 8.98, 0.1, 0.81, 0.93)
    o.text(0.42, 0.42, 8.33, 0.62, "**Presentation Outline**", size=30, color=NAVY, anchor="m",
           margin=(0, 0, 0, 0))
    o.line(0.42, 1.15, 9.59, 1.15, color=NAVY, lw=1.5)
    for i, (sec, lab) in enumerate(SECTIONS):
        if sec == "s9" and video:
            lab = "Live demo and project video"
        x = 0.42 if i < 5 else 5.05
        y = 1.42 + (i % 5) * 0.75
        o.numdot(x, y, 0.42, f"{i + 1:02d}", size=10)
        o.text(x + 0.55, y - 0.04, 4.0, 0.3, f"**{lab}**", size=12.5, color=INK, anchor="m")
        rng = f"slides {first[sec]}–{last[sec]}" if first[sec] != last[sec] else f"slide {first[sec]}"
        o.text(x + 0.55, y + 0.25, 4.0, 0.22, rng, size=8.5, color=MUTED)

    return S, logo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", type=Path, default=HERE / "assets")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--video", type=Path, default=None)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    slides, logo = build(a.assets, a.out, a.video)
    render_pptx(slides, a.assets / "template_phase3.pptx", a.out / f"{NAME}.pptx", logo, META)
    render_html(slides, a.out / f"{NAME}.html", logo, META, CSS, JS)
    print(f"{len(slides)} slides -> {a.out / NAME}.pptx / .html")


if __name__ == "__main__":
    main()
