"""Build explainer.html (A4 pages, inline SVG pictures) and print it to explainer.pdf with headless Edge.
Run from this folder:  python build_explainer.py
Every number is taken from the repository (sources listed on the last page)."""
import math, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORANGE, ORANGE_L = "#E8781E", "#FFE9D2"   # YOLOv11 = the Finder
BLUE, BLUE_L = "#2F64D6", "#DDE7FF"       # ResNet18 = the Close-Looker
GREY, GREY_L = "#6E7581", "#EEF0F3"       # rules
GREEN, GREEN_L = "#23905A", "#DDF3E6"     # report
RED, RED_L = "#C93C3C", "#FBE2E2"
PURPLE, PURPLE_L = "#7A4FE0", "#ECE4FF"   # pose
INK = "#1E2430"

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def text(x, y, s, size=13, fill=INK, weight="normal", anchor="start", italic=False):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{st}>{esc(s)}</text>')

def lines(x, y, rows, size=13, fill=INK, weight="normal", anchor="start", gap=None):
    gap = gap or size * 1.3
    return "".join(text(x, y + i * gap, r, size, fill, weight, anchor) for i, r in enumerate(rows))

def box(x, y, w, h, fill, stroke, r=12, sw=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'

def arrow(x1, y1, x2, y2, color=INK, sw=2.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    ang = math.atan2(y2 - y1, x2 - x1); L = 9
    p1 = (x2 - L * math.cos(ang - 0.45), y2 - L * math.sin(ang - 0.45))
    p2 = (x2 - L * math.cos(ang + 0.45), y2 - L * math.sin(ang + 0.45))
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{d}/>'
            f'<polygon points="{x2},{y2} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{color}"/>')

def badge(x, y, label, color, light, w=None, size=11):
    w = w or (len(label) * size * 0.62 + 16)
    return box(x, y, w, size + 10, light, color, r=(size + 10) / 2, sw=1.5) + text(x + w / 2, y + size + 3, label, size, color, "bold", "middle")

def svg(w, h, body):
    return f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">{body}</svg>'

# ---------- a cartoon OPG: two curved rows of 16 teeth, FDI codes in viewer order
def opg(x0, y0, W, H, tooth_fill="#E9EDF2"):
    out = [box(x0, y0, W, H, "#1C2330", "#0F141C", r=26, sw=2)]
    out.append(f'<ellipse cx="{x0 + W/2}" cy="{y0 + H*0.5}" rx="{W*0.47}" ry="{H*0.44}" fill="#273042"/>')
    teeth = []
    upper = [18, 17, 16, 15, 14, 13, 12, 11, 21, 22, 23, 24, 25, 26, 27, 28]
    lower = [48, 47, 46, 45, 44, 43, 42, 41, 31, 32, 33, 34, 35, 36, 37, 38]
    for row, codes in (("U", upper), ("L", lower)):
        widths = [1.35 if c % 10 >= 6 else 1.0 if c % 10 >= 4 else 0.8 for c in codes]
        tot = sum(widths); span = W * 0.86; xs = x0 + W * 0.07
        for c, wf in zip(codes, widths):
            tw = span * wf / tot
            t = ((xs + tw / 2) - (x0 + W / 2)) / (W * 0.43)
            curve = 14 * t * t * (H / 170)
            th = H * (0.30 if c % 10 >= 4 else 0.34)
            ty = (y0 + H * 0.17 - curve) if row == "U" else (y0 + H * 0.53 + curve)
            out.append(f'<rect x="{xs + 1.5:.1f}" y="{ty:.1f}" width="{tw - 3:.1f}" height="{th:.1f}" rx="{min(tw, 12) * 0.45:.1f}" fill="{tooth_fill}" opacity="0.92"/>')
            teeth.append(dict(code=c, x=xs + 1.5, y=ty, w=tw - 3, h=th))
            xs += tw
    return "".join(out), {t["code"]: t for t in teeth}

def spot(t, dx=0.5, dy=0.35, r=5):
    return f'<circle cx="{t["x"] + t["w"]*dx:.1f}" cy="{t["y"] + t["h"]*dy:.1f}" r="{r}" fill="#3A2A1E" stroke="#8A5A2B" stroke-width="1.5"/>'

def tbox(t, color, sw=2.5, pad=2, dash=None):
    return box(t["x"] - pad, t["y"] - pad, t["w"] + 2 * pad, t["h"] + 2 * pad, "none", color, r=4, sw=sw, dash=dash)

# =====================================================================================  PAGES
pages = []

# ---- 1. cover and the quick answer
s1 = []
s1.append(box(10, 10, 860, 150, PURPLE_L, PURPLE, r=18))
s1.append(text(40, 52, "Your question", 15, PURPLE, "bold"))
s1.append(text(40, 84, "\u201cWhy did we choose YOLOv11 for pose detection in Stage 2?\u201d", 19, INK, "bold"))
s1.append(lines(40, 118, ["Short answer: we didn\u2019t. No stage uses YOLOv11-pose. Stage 2 uses ResNet18 to give each tooth its name.",
                          "YOLOv11 is used in Stage 1 (find the teeth) and Stage 3a (find the cavity spots), and both draw boxes, not pose points."], 14))
# mini map of who does what
y = 200
stages = [("1", "Find each tooth", "YOLOv11", ORANGE, ORANGE_L), ("2", "Name each tooth", "ResNet18", BLUE, BLUE_L),
          ("3a", "Find cavity spots", "YOLOv11", ORANGE, ORANGE_L), ("3b", "How deep?", "ResNet18", BLUE, BLUE_L),
          ("4", "Odd near root?", "ResNet18", BLUE, BLUE_L), ("5\u20136", "Report card", "rules", GREEN, GREEN_L)]
for i, (n, kid, tool, c, l) in enumerate(stages):
    x = 10 + i * 145
    s1.append(box(x, y, 130, 120, l, c, r=14))
    s1.append(text(x + 65, y + 34, "Stage " + n, 15, c, "bold", "middle"))
    s1.append(lines(x + 65, y + 60, [kid], 13, INK, "normal", "middle"))
    s1.append(badge(x + 65 - 38, y + 82, tool, c, "#FFFFFF", w=76))
    if i < 5: s1.append(arrow(x + 131, y + 60, x + 144, y + 60, GREY, 2))
s1.append(text(440, 360, "Orange = the Finder (YOLOv11)     Blue = the Close-Looker (ResNet18)     Green = plain rules", 13, GREY, "normal", "middle"))
pages.append(("A picture guide to our dental X-ray helper",
              "Why YOLOv11 and ResNet18, stage by stage \u2014 explained for a 10-year-old, with the grown-up facts in the blue-grey boxes",
              svg(880, 380, "".join(s1)),
              """<div class="kid"><p><b>The real idea in one breath.</b> Our helper looks at a big dental X-ray of the whole mouth.
              It needs two very different skills. First it must <b>find</b> things in a huge picture: where is each tooth, where is each
              dark cavity spot? That is the <span class="o">Finder</span>'s job, and our Finder is called <b>YOLOv11</b>. Then it must
              <b>look closely</b> at one small cut-out and decide <i>what</i> it is: which tooth is this, how deep is this cavity, is
              something odd near this root? That is the <span class="b">Close-Looker</span>'s job, and our Close-Looker is called
              <b>ResNet18</b>.</p>
              <p>We built six separate stages, like Lego bricks, instead of one giant brain, so we could test every brick on its own and swap a
              weak brick without rebuilding the rest.</p></div>""",
              """<b>Where this comes from.</b> Stage list and models: <code>scripts/run_inference.py</code> (<code>DEF_*</code> defaults),
              <code>models/README.md</code>, and the research paper's System section. Stage 1: YOLOv11l, 25.31 M parameters
              (<code>models/15_\u2026/arm3c_best.pt</code>). Stage 2: ResNet18 + box-position features, 11.19 M (<code>models/10</code>).
              Stage 3a default: YOLOv11l lesion detector, 25.31 M (<code>models/16</code>). Stages 3b, 4a, 4b: ResNet18, 11.18 M each.
              Whole default system: 95.34 M parameters; 1.70 s per image on a laptop CPU with no GPU, measured before the Stage-4b head was withheld.
              A text search of the repository's scripts, models and results files for YOLOv11-pose or keypoints found nothing."""))

# ---- 2. the story of one X-ray
s2 = []
part, T = opg(20, 20, 520, 190)
s2.append(part)
for c in (26, 36, 46, 45): s2.append(spot(T[c], 0.5, 0.3 if c < 30 else 0.25))
s2.append(text(280, 232, "One panoramic X-ray (an OPG): the whole mouth, unrolled like a class photo", 13, GREY, "normal", "middle"))
s2.append(box(570, 20, 300, 190, GREY_L, GREY, r=16))
s2.append(lines(590, 50, ["Think of it as a class photo:", "", "\u2022 32 \u201ckids\u201d (teeth) in two rows", "\u2022 each has a seat name, like 16 or 36",
                          "\u2022 some have a dark smudge (cavity)", "\u2022 the patient\u2019s right is on", "   YOUR left, like a mirror"], 13))
steps = [("1", "Find every kid", "draw a box round each tooth", ORANGE, ORANGE_L, "YOLOv11"),
         ("2", "Read the name tags", "give each tooth its FDI name", BLUE, BLUE_L, "ResNet18"),
         ("3a", "Spot the smudges", "point at each cavity", ORANGE, ORANGE_L, "YOLOv11"),
         ("3b", "How deep?", "caries or deep caries", BLUE, BLUE_L, "ResNet18"),
         ("4", "Anything odd?", "near the root (not gum disease)", BLUE, BLUE_L, "ResNet18"),
         ("5\u20136", "Report card", "one line per tooth + picture", GREEN, GREEN_L, "rules")]
for i, (n, kid, what, c, l, tool) in enumerate(steps):
    row = i // 3
    col = i % 3 if row == 0 else 2 - i % 3
    x, y = 20 + col * 292, 270 + row * 150
    s2.append(box(x, y, 262, 120, l, c, r=16))
    s2.append(f'<circle cx="{x + 32}" cy="{y + 34}" r="20" fill="{c}"/>' + text(x + 32, y + 40, n, 14, "#FFFFFF", "bold", "middle"))
    s2.append(text(x + 62, y + 32, kid, 16, INK, "bold"))
    s2.append(text(x + 62, y + 54, what, 12, INK))
    s2.append(badge(x + 62, y + 72, tool, c, "#FFFFFF", w=86))
    if row == 0 and col < 2: s2.append(arrow(x + 263, y + 60, x + 291, y + 60, GREY, 2))
    if row == 1 and col > 0: s2.append(arrow(x - 1, y + 60, x - 29, y + 60, GREY, 2))
s2.append(arrow(735, 391, 735, 419, GREY, 2.5))
pages.append(("The story of one X-ray", "Six stages, one after the other \u2014 each answers one small question",
              svg(890, 570, "".join(s2)),
              """<div class="kid"><p>Each stage hands its answer to the next one, like a relay race. If Stage 1 misses a tooth,
              nobody later can find a cavity on it. If Stage 2 puts the wrong name tag on a tooth, the report card writes the cavity
              under the wrong name. That is why we test every stage by itself.</p></div>""",
              """In the paper this chain is written as P(entry correct) = P(detected) \u00d7 P(numbered right | detected) \u00d7
              P(finding right | detected, numbered). Stage 1 rotates the OPG 90 degrees before detecting (the detector learned that way) and
              rotates its boxes back. Stage 2 marks a code \u201cunsure\u201d below confidence 0.30. Stage 4b, the severity of the
              Stage-4 flag, is switched off by default because it did not beat a guess from tooth position (macro-F1 0.294 against
              0.334)."""))

# ---- 3. two kinds of helpers
s3 = []
s3.append(box(10, 10, 425, 400, ORANGE_L, ORANGE, r=18))
s3.append(text(222, 46, "The Finder: YOLOv11", 19, ORANGE, "bold", "middle"))
s3.append(text(222, 70, "looks at the WHOLE picture once", 13, INK, "normal", "middle"))
part, T = opg(35, 90, 375, 150)
s3.append(part)
for c in (17, 16, 15, 14, 13, 47, 46, 45, 44, 26, 36, 37): s3.append(tbox(T[c], ORANGE, 2))
s3.append(lines(35, 275, ["Answers: WHERE is it?  and  WHAT kind?", "Output: boxes, each with a score", "", "Our two Finder jobs:",
                          "  \u2022 Stage 1: every tooth", "  \u2022 Stage 3a: every cavity spot"], 14))
s3.append(box(455, 10, 425, 400, BLUE_L, BLUE, r=18))
s3.append(text(667, 46, "The Close-Looker: ResNet18", 19, BLUE, "bold", "middle"))
s3.append(text(667, 70, "studies ONE small cut-out at a time", 13, INK, "normal", "middle"))
# a big tooth cut-out
s3.append(box(560, 95, 210, 150, "#1C2330", "#0F141C", r=10))
s3.append('<path d="M620,115 q45,-14 90,0 q8,40 -5,62 l-8,52 q-4,10 -10,0 l-12,-42 l-12,42 q-6,10 -10,0 l-8,-52 q-13,-22 -5,-62 z" fill="#E9EDF2"/>')
s3.append('<circle cx="690" cy="132" r="7" fill="#3A2A1E" stroke="#8A5A2B" stroke-width="1.5"/>')
s3.append(text(665, 262, "a 224 \u00d7 224 cut-out of one tooth", 12, GREY, "normal", "middle"))
s3.append(lines(480, 300, ["Answers: WHAT is this?", "Output: a choice (or a number)", "", "Our Close-Looker jobs:",
                           "  \u2022 Stage 2: which tooth name?   \u2022 3b: how deep?", "  \u2022 Stage 4: anything odd near the root?"], 14))
pages.append(("Two kinds of helpers", "A Finder for \u201cwhere?\u201d, a Close-Looker for \u201cwhat?\u201d",
              svg(890, 420, "".join(s3)),
              """<div class="kid"><p><b>Why not use the Finder for everything?</b> Finding is hard work on a huge picture, and a Finder
              must learn from boxes people drew. <b>Why not use the Close-Looker for everything?</b> It only ever sees a cut-out, so
              someone must first tell it where to cut. So the Finder goes first and cuts the picture into tooth-sized pieces, and the
              Close-Looker studies each piece.</p></div>""",
              """Grown-up words: YOLOv11 is a one-stage <b>object detector</b> (boxes + class scores over the whole image). ResNet18 is
              an image <b>classifier</b> (one label, or one number, per input image). The pipeline is \u201cdetect, then classify the
              crops\u201d \u2014 the pipeline archetype of the survey's taxonomy."""))

# ---- 4. You Only Look Once
s4 = []
part, T = opg(20, 20, 560, 230)
s4.append(part)
for gx in range(1, 14): s4.append(f'<line x1="{20 + gx*40}" y1="20" x2="{20 + gx*40}" y2="250" stroke="#7FB2FF" stroke-width="0.8" opacity="0.55"/>')
for gy in range(1, 6): s4.append(f'<line x1="20" y1="{20 + gy*40}" x2="580" y2="{20 + gy*40}" stroke="#7FB2FF" stroke-width="0.8" opacity="0.55"/>')
for c in (16, 26, 36): s4.append(tbox(T[c], ORANGE, 3))
t = T[16]; s4.append(box(t["x"] - 8, t["y"] - 34, 112, 24, "#FFFFFF", ORANGE, r=8, sw=1.5) + text(t["x"] + 48, t["y"] - 17, "tooth! 0.97", 12, ORANGE, "bold", "middle"))
s4.append(text(300, 275, "Every little square of the grid says: \u201cIs something here? Where exactly? How sure am I?\u201d", 13, GREY, "normal", "middle"))
# three grid sizes
for i, (cells, lab, use) in enumerate(((12, "fine grid", "small things: tiny cavity spots"), (6, "medium grid", "middle-sized things: most teeth"), (3, "coarse grid", "big things: wide molars"))):
    x = 620; y = 20 + i * 88
    s4.append(box(x, y, 72, 72, "#1C2330", "#0F141C", r=6))
    step = 72 / cells
    for k in range(1, cells):
        s4.append(f'<line x1="{x + k*step:.1f}" y1="{y}" x2="{x + k*step:.1f}" y2="{y+72}" stroke="#7FB2FF" stroke-width="0.8"/>')
        s4.append(f'<line x1="{x}" y1="{y + k*step:.1f}" x2="{x+72}" y2="{y + k*step:.1f}" stroke="#7FB2FF" stroke-width="0.8"/>')
    s4.append(text(x + 86, y + 30, lab, 14, ORANGE, "bold") + text(x + 86, y + 50, use, 12))
pages.append(("How the Finder works: You Only Look Once", "YOLO = \u201cYou Only Look Once\u201d: one quick look at the whole picture, many tiny judges",
              svg(890, 290, "".join(s4)),
              """<div class="kid"><p>Imagine putting a see-through grid over the photo. Every square is a tiny judge. Each judge
              shouts if it sees part of a tooth, draws a box where it thinks the tooth is, and says how sure it is. YOLO does all of
              this in <b>one look</b>, which is why it is fast.</p>
              <p>It uses <b>three grids at once</b>: a fine one for tiny things like cavity spots, and coarser ones for big things like
              molars. When several judges draw boxes around the same tooth, YOLO keeps the surest one and throws the copies away.</p></div>""",
              """The three grids are YOLOv11's three detection scales, strides 8, 16 and 32 (called P3, P4, P5). For a 1,024-pixel
              input that is 128 \u00d7 128, 64 \u00d7 64 and 32 \u00d7 32 cells. Our Stage-1 detector was trained at
              <code>imgsz 1024</code>; at run time it keeps boxes above confidence 0.25 and removes duplicates with non-maximum
              suppression at IoU 0.50 (<code>models/15_\u2026/run_summary.txt</code>)."""))

# ---- 5. inside YOLOv11
s5 = []
s5.append(box(10, 10, 230, 600, ORANGE_L, ORANGE, r=16))
s5.append(text(125, 40, "1. BACKBONE", 16, ORANGE, "bold", "middle") + text(125, 60, "the eyes", 12, INK, "normal", "middle"))
bb = [("Conv \u2193", "edges"), ("Conv \u2193", ""), ("C3k2", "lines & corners"), ("Conv \u2193", ""), ("C3k2", "\u2192 P3 (fine)"),
      ("Conv \u2193", ""), ("C3k2", "\u2192 P4 (medium)"), ("Conv \u2193", ""), ("C3k2", "tooth parts"), ("SPPF", "many window sizes"),
      ("C2PSA", "\u2192 P5 (coarse), attention")]
for i, (blk, note) in enumerate(bb):
    y = 75 + i * 48
    s5.append(box(28, y, 92, 34, "#FFFFFF", ORANGE, r=8, sw=1.5) + text(74, y + 22, blk, 13, INK, "bold", "middle"))
    if note: s5.append(text(128, y + 22, note, 11, INK))
    if i < len(bb) - 1: s5.append(arrow(74, y + 35, 74, y + 47, ORANGE, 1.5))
s5.append(box(270, 10, 280, 600, "#FFF6EC", ORANGE, r=16, dash="6,4"))
s5.append(text(410, 40, "2. NECK", 16, ORANGE, "bold", "middle") + text(410, 60, "mix zoomed-in and zoomed-out views", 12, INK, "normal", "middle"))
neck = [("Upsample + join P4", 140), ("C3k2", 190), ("Upsample + join P3", 250), ("C3k2  \u2192 small-thing map", 300),
        ("Conv \u2193 + join", 370), ("C3k2  \u2192 medium-thing map", 420), ("Conv \u2193 + join", 490), ("C3k2  \u2192 big-thing map", 540)]
for lab, y in neck:
    s5.append(box(290, y, 240, 34, "#FFFFFF", ORANGE, r=8, sw=1.5) + text(410, y + 22, lab, 12, INK, "bold", "middle"))
for y1, y2 in ((174, 190), (224, 250), (284, 300), (334, 370), (404, 420), (454, 490), (524, 540)):
    s5.append(arrow(410, y1, 410, y2, ORANGE, 1.5))
s5.append(arrow(240, 560, 290, 160, ORANGE, 1.5, "5,4"))
s5.append(text(282, 108, "from the top of the backbone", 11, GREY, "normal", "start", True))
s5.append(box(580, 10, 290, 600, ORANGE_L, ORANGE, r=16))
s5.append(text(725, 40, "3. HEAD", 16, ORANGE, "bold", "middle") + text(725, 60, "the judges on three grids", 12, INK, "normal", "middle"))
for lab, y, src in (("fine grid (P3)", 290, 317), ("medium grid (P4)", 410, 437), ("coarse grid (P5)", 530, 557)):
    s5.append(box(600, y, 250, 60, "#FFFFFF", ORANGE, r=10, sw=1.5))
    s5.append(text(725, y + 24, lab, 13, INK, "bold", "middle") + text(725, y + 44, "box branch  +  class branch", 11, INK, "normal", "middle"))
    s5.append(arrow(530, src, 600, y + 30, ORANGE, 1.5))
s5.append(lines(600, 95, ["Each judge answers:", "\u2022 where is the box?", "\u2022 which class? (we have 1)", "\u2022 how sure?",
                          "", "Then: keep the surest box,", "drop the copies (NMS)."], 13))
pages.append(("Inside YOLOv11 \u2014 and where our project plugs in", "Backbone \u2192 Neck \u2192 Head: the same three parts, trained twice for two jobs",
              svg(880, 620, "".join(s5)),
              f"""<div class="plug">
              <div class="card o"><h3>Our Stage 1: the tooth Finder</h3>
              <p>Size <b>l</b> (large): 25.31 M learned numbers. One class: <b>tooth</b>. Trained on Tufts, DENTEX and a Kaggle set;
              the X-ray is turned on its side first, at about 1,024 pixels.</p></div>
              <div class="card o"><h3>Our Stage 3a: the cavity-spot Finder</h3>
              <p>Same YOLOv11l body, trained from the start again. One class: <b>caries lesion</b>. Trained on CariesXrays and
              DENTEX. Each spot goes to the tooth holding most of its box.</p></div></div>""",
              """Block names follow Ultralytics YOLO11: <b>C3k2</b> (a cheaper stack of convolution blocks that passes part of the
              signal straight through), <b>SPPF</b> (pooling with several window sizes, so it sees both small and wide context),
              <b>C2PSA</b> (a block with spatial attention: it learns which places to look at). The neck is a feature pyramid
              (top-down, then bottom-up). The head is anchor-free with separate box and class branches. Our detectors use the
              <i>detect</i> head; the YOLOv11 family also has <i>segment</i>, <i>classify</i>, <i>oriented box</i> and
              <i>pose</i> heads \u2014 see the pose page."""))

# ---- 5b. why the X-ray is turned on its side before Stage 1
sr = []
for x, title, c, l in ((10, "1. As the machine gives it", RED, RED_L), (315, "2. Turned a quarter-turn left", ORANGE, ORANGE_L),
                       (620, "3. Boxes turned back", BLUE, BLUE_L)):
    sr.append(box(x, 10, 260, 400, l, c, r=18) + text(x + 130, 42, title, 15, c, "bold", "middle"))
part, T = opg(20, 75, 240, 130)
sr.append(part)
for bx in (105, 130, 155):
    sr.append(box(bx, 79, 20, 14, "none", RED, r=3, sw=2.5))
sr.append(text(140, 70, "“teeth” found up here, in the nose", 11, RED, "bold", "middle"))
sr.append(lines(25, 250, ["The Finder never practised on", "upright X-rays. On one test", "X-ray it found 3 “teeth”,",
                          "all of them in the nose.", "", "Teeth found: 7.5%"], 13.5))
cx, cy = 445, 190
part, T = opg(cx - 115, cy - 50, 230, 100)
g = [part] + [tbox(t, ORANGE, 1.8, 1) for t in T.values()]
sr.append(f'<g transform="rotate(-90 {cx} {cy})">' + "".join(g) + "</g>")
sr.append(lines(330, 330, ["This is how its practice X-rays", "looked: 35 teeth found.", "Teeth found: 71.5%"], 13.5))
part, T = opg(630, 75, 240, 130)
sr.append(part)
for t in T.values(): sr.append(tbox(t, BLUE, 1.8, 1))
sr.append('<line x1="750" y1="80" x2="750" y2="200" stroke="#FFFFFF" stroke-width="1.5" stroke-dasharray="4,3"/>')
sr.append('<line x1="636" y1="140" x2="864" y2="140" stroke="#FFFFFF" stroke-width="1.5" stroke-dasharray="4,3"/>')
sr.append(text(640, 226, "upper jaw above, lower jaw below;", 11.5, INK) + text(640, 242, "patient's right on your left", 11.5, INK))
sr.append(lines(635, 280, ["Stage 2 reads “up = upper jaw”.", "Fed sideways boxes, it got", "only 5.9% of the quarters right",
                           "— a blind guess gets 25%."], 13.5))
sr.append(arrow(272, 140, 313, 140, ORANGE, 3) + text(292, 128, "turn", 11, ORANGE, "bold", "middle"))
sr.append(arrow(577, 140, 618, 140, BLUE, 3) + text(597, 128, "back", 11, BLUE, "bold", "middle"))
pages.append(("Why we turn the X-ray on its side first", "A habit from the Finder's first practice sheets — and a must-undo before Stage 2",
              svg(890, 420, "".join(sr)),
              """<div class="kid"><p><b>Because of how the Finder was taught.</b> Its first practice X-rays (the Tufts set, from a
              dental school in the USA) came with answer sheets drawn for X-rays standing on their side. So the Finder learned to
              spot teeth only in sideways X-rays — like a kid who always practised reading with the book turned sideways. Hand
              it an upright X-ray and it is lost.</p>
              <p>So the helper does three things in a row: turn the X-ray a quarter-turn, let the Finder draw its boxes, and
              <b>turn the boxes straight back</b>, because Stage 2 works out upper or lower jaw, left or right, from where each box sits.
              Nothing about teeth needs a sideways picture. It is a habit from the first answer sheets. When we later taught the
              Finder with two more X-ray sets, we turned those sideways too, so that only the practice pictures changed.</p></div>""",
              """Tufts ships its annotations in portrait coordinates, so <code>Radiographs_rotated/</code> (840 × 1615) is what every
              converter consumed and what the detector was trained on (<code>RESULTS_LOG</code> 2026-08-22b). With the August detector,
              DENTEX <code>train_0.png</code> gave 3 boxes upright, all in the nasal/sinus region, and 35 rotated. The direction was
              corrected to counter-clockwise the same day (2026-08-22d): all 1,000 Tufts pairs match CCW, none match CW. On 60 DENTEX
              images (372 teeth), with that detector and the rule-based numbering of the time: upright, recall 7.5% and end-to-end
              0.0%; CCW, recall 71.5% and end-to-end 26.1%. Rotated boxes passed to Stage 2 gave 5.9% quadrant accuracy. The current
              detector keeps the convention: its DENTEX and Kaggle images were rotated 90° CCW for training
              (<code>models/15_…/run_summary.txt</code>). <code>src/orientation.py</code> <code>detect_upright</code> rotates and
              un-rotates in one call, so the pair cannot be separated by accident."""))

# ---- 6. why YOLOv11 (and why pointing beats guessing)
s6 = []
s6.append(box(10, 10, 425, 330, RED_L, RED, r=18))
s6.append(text(222, 44, "The Lazy Guesser", 19, RED, "bold", "middle"))
s6.append(text(222, 66, "never looks at the X-ray", 13, INK, "normal", "middle"))
part, T = opg(35, 85, 375, 150)
s6.append(part)
for c in (16, 17, 26, 27, 36, 37, 46, 47): s6.append(tbox(T[c], RED, 2.5))
s6.append(spot(T[45], 0.5, 0.3)); s6.append(spot(T[12], 0.5, 0.6))
s6.append(lines(35, 262, ["\u201cCavities are usually on the big back teeth,", "so I always say these 8 molars.\u201d",
                          "It is right surprisingly often \u2014 and blind."], 13))
s6.append(box(455, 10, 425, 330, ORANGE_L, ORANGE, r=18))
s6.append(text(667, 44, "The Pointer (YOLOv11, Stage 3a)", 19, ORANGE, "bold", "middle"))
s6.append(text(667, 66, "must put a box on the actual spot", 13, INK, "normal", "middle"))
part, T2 = opg(480, 85, 375, 150)
s6.append(part)
for c, dy in ((45, 0.3), (12, 0.6), (36, 0.3)):
    s6.append(spot(T2[c], 0.5, dy))
    t = T2[c]; s6.append(box(t["x"] + t["w"] * 0.5 - 10, t["y"] + t["h"] * dy - 10, 20, 20, "none", ORANGE, r=3, sw=2.5))
s6.append(lines(480, 262, ["Every box on a healthy spot costs it points,", "so it cannot win by guessing.",
                           "Fewer flags, more of them real."], 13))
pages.append(("Why YOLOv11? Three reasons", "The recorded reason, the speed reason, and the \u201cno cheating\u201d reason",
              svg(890, 350, "".join(s6)),
              """<div class="kid"><ol>
              <li><b>It was tested on teeth.</b> Before choosing, we checked a study that raced YOLOv11 against the newer YOLOv12 on
              dental X-rays. YOLOv11 won on the home test and on X-rays from elsewhere.</li>
              <li><b>One quick look.</b> The whole helper, all six stages, takes 1.7 seconds per X-ray on an ordinary laptop with no
              graphics card.</li>
              <li><b>It can't cheat by guessing.</b> A Close-Looker that sees one tooth at a time learned a shortcut: \u201cback
              teeth usually have cavities\u201d. The Pointer has to put its box on the spot itself. On X-rays from four places it never trained
              on, it agreed with the experts more often than the Lazy Guesser did, while flagging fewer teeth.</li></ol></div>""",
              """(1) Recorded rationale, <code>PAPER_MATERIAL.md</code> \u00a75.1: Mutlu et al., <i>Odontology</i> 2026, 13 dental
              conditions on panoramic images; YOLOv11 beat YOLOv12, mAP@0.5 0.857 internal and 0.806 external.
              (3) The Guesser is the paper's image-blind constant, the 8 first and second molars: F1 0.320 on 164 DENTEX images.
              The ResNet18 crop classifier (the retained gate) flagged 48.2% of molars the experts had not marked as carious, and was level with the Guesser once it was restricted to
              detected teeth (+0.41 points, not separable). The YOLOv11 lesion detector led the Guesser by +9.28 points of lesion agreement
              at four Ningxia sites, flagging 4.35 teeth per image against the Guesser's 7.15 \u2014 at three of four sites, and not shown for an
              unseen fifth. That is why it became the Stage-3a default on 4 Sep 2026."""))

# ---- 7. the pose question
s7 = []
s7.append(box(10, 10, 270, 330, PURPLE_L, PURPLE, r=18))
s7.append(text(145, 44, "What \u201cpose\u201d means", 17, PURPLE, "bold", "middle"))
fig = ('<circle cx="145" cy="95" r="20" fill="none" stroke="#1E2430" stroke-width="4"/>'
       '<line x1="145" y1="115" x2="145" y2="200" stroke="#1E2430" stroke-width="4"/>'
       '<polyline points="95,175 120,140 145,130 170,140 195,110" fill="none" stroke="#1E2430" stroke-width="4"/>'
       '<polyline points="110,280 125,240 145,200 165,240 180,282" fill="none" stroke="#1E2430" stroke-width="4"/>')
s7.append(fig)
for px, py in ((145, 115), (120, 140), (170, 140), (95, 175), (195, 110), (145, 200), (125, 240), (165, 240), (110, 280), (180, 282)):
    s7.append(f'<circle cx="{px}" cy="{py}" r="6" fill="{PURPLE}"/>')
s7.append(text(145, 318, "find the joints = keypoints", 12, INK, "normal", "middle"))
s7.append(box(300, 10, 270, 330, PURPLE_L, PURPLE, r=18))
s7.append(text(435, 44, "Pose for a tooth", 17, PURPLE, "bold", "middle"))
s7.append('<rect x="320" y="200" width="230" height="120" fill="#C9B79C" opacity="0.55"/>')
s7.append(text(535, 314, "bone", 11, "#6B5B45", "normal", "end"))
s7.append('<path d="M395,70 q40,-14 80,0 q8,40 -4,62 l-10,150 q-5,12 -11,0 l-15,-120 l-15,120 q-6,12 -11,0 l-10,-150 q-12,-22 -4,-62 z" fill="#E9EDF2" stroke="#1E2430" stroke-width="2"/>')
for (px, py, lab, side) in ((395, 135, "CEJ", "end"), (475, 135, "CEJ", "start"), (402, 200, "crest", "end"), (468, 200, "crest", "start"),
                            (419, 284, "apex", "end"), (451, 284, "apex", "start")):
    s7.append(f'<circle cx="{px}" cy="{py}" r="6" fill="{PURPLE}"/>')
    s7.append(text(px + (-10 if side == "end" else 10), py + 4, lab, 11, PURPLE, "bold", side))
s7.append(text(435, 330, "a sketch: 3 points on each side", 11, INK, "normal", "middle"))
s7.append(box(590, 10, 290, 330, GREY_L, GREY, r=18))
s7.append(text(735, 44, "Why we don't use it (yet)", 16, INK, "bold", "middle"))
chain = [("Needs: dentists to mark", "CEJ, crest and apex on", "every tooth", RED),
         ("Our public data has boxes,", "masks and 1 number per", "patient \u2014 no points", RED),
         ("We tried a hand-made CEJ rule:", "reliable on 62.5% of crops,", "exact match 15.1% \u2192 dropped", RED),
         ("Did instead: one bone-loss", "number for the whole X-ray", "(BRAR): error 0.104 vs 0.136", GREEN)]
for i, (a, b, c, col) in enumerate(chain):
    y = 62 + i * 68
    s7.append(box(605, y, 260, 58, "#FFFFFF", col, r=10, sw=1.5) + lines(615, y + 17, [a, b, c], 11.5))
    if i < 3: s7.append(arrow(735, y + 58, 735, y + 67, GREY, 1.5))
pages.append(("The pose question", "Pose = finding points, not boxes. It is a good idea for bone loss \u2014 we just don't have the points to learn from",
              svg(890, 350, "".join(s7)),
              """<div class="kid"><p>A <b>pose</b> model finds special points, like the joints of a stick figure. For a tooth, the
              special points are where the crown meets the root (the <b>CEJ</b>), where the bone starts (the <b>crest</b>), and the tip
              of the root (the <b>apex</b>). Measure the gap from CEJ to crest, compare it with the whole root, and you know how much
              bone is gone \u2014 that is exactly how dentists judge gum disease on an X-ray.</p>
              <p>To learn that, a pose model needs thousands of teeth where a dentist has clicked those points. None of our public
              datasets has them. So we did not build a pose stage: we would have had nothing to teach it with, and nothing to check it
              against.</p></div>""",
              """Le et al. (2026) used a YOLOv11 six-keypoint pipeline on 607 panoramic radiographs to stage periodontitis \u2014 the
              closest published use of YOLOv11-pose to this project (survey, C2). The survey does not list which six points they
              used; the sketch shows the usual CEJ, crest and apex on each side of the root. Our CEJ attempt, <code>models/05_cej_estimation_v2_models</code>,
              is an intensity-gradient heuristic, not a neural network: 296 crops, 185 (62.5%) reliable, 15.1% exact agreement with
              the overlap-based grade; a negative result, not in the pipeline. The BRAR model (<code>models/21</code>) is a ResNet18
              regression on the whole radiograph, outside the pipeline: MAE 0.104 [0.093, 0.116] against 0.136 for age and sex, on 197
              test patients from one hospital. <b>If tooth-level CEJ/crest/apex labels become available, a YOLOv11-pose stage is the
              natural next brick</b> \u2014 it would slot in beside Stage 4."""))

# ---- 8. inside ResNet18
s8 = []
s8.append(box(10, 60, 90, 90, "#1C2330", "#0F141C", r=8))
s8.append('<path d="M33,78 q22,-7 44,0 q4,20 -2,31 l-4,26 q-2,5 -5,0 l-6,-21 l-6,21 q-3,5 -5,0 l-4,-26 q-6,-11 -2,-31 z" fill="#E9EDF2"/>')
s8.append(text(55, 170, "224 \u00d7 224 crop", 11, GREY, "normal", "middle"))
blocks = [("7\u00d77 conv", "64", 0), ("floor 1", "64", 2), ("floor 2", "128", 2), ("floor 3", "256", 2), ("floor 4", "512", 2)]
x = 115
for name, ch, nb in blocks:
    w = 64 if nb == 0 else 105
    s8.append(box(x, 70, w, 70, BLUE_L, BLUE, r=10, sw=1.8))
    s8.append(text(x + w / 2, 98, name, 13, BLUE, "bold", "middle") + text(x + w / 2, 118, ch + " channels" if nb else "+ pool", 11, INK, "normal", "middle"))
    if nb:
        for k in range(2):
            bx = x + 8 + k * 47
            s8.append(f'<path d="M{bx},70 C{bx + 4},38 {bx + 38},38 {bx + 42},70" fill="none" stroke="{GREEN}" stroke-width="2.2"/>')
            s8.append(f'<polygon points="{bx + 42},70 {bx + 37},61 {bx + 46},62" fill="{GREEN}"/>')
    s8.append(arrow(x - 18, 105, x - 2, 105, BLUE, 1.8))
    x += w + 18
s8.append(box(x, 80, 80, 50, "#FFFFFF", BLUE, r=10, sw=1.8) + text(x + 40, 102, "average", 12, INK, "bold", "middle") + text(x + 40, 118, "\u2192 512", 11, INK, "normal", "middle"))
s8.append(arrow(x - 18, 105, x - 2, 105, BLUE, 1.8))
s8.append(box(x + 95, 70, 100, 70, "#FFF6D6", "#B8860B", r=10, sw=2) + text(x + 145, 100, "HEAD", 14, "#8A6508", "bold", "middle") + text(x + 145, 120, "swappable", 11, INK, "normal", "middle"))
s8.append(arrow(x + 81, 105, x + 93, 105, BLUE, 1.8))
s8.append(text(340, 32, "green arcs = skip slides: the picture can jump past a block", 12, GREEN, "bold", "middle"))
s8.append(lines(20, 210, ["18 layers = 1 first look  +  16 in the four floors (8 blocks of 2)  +  1 head.",
                          "Each floor makes the picture smaller but the description richer: from edges, to shapes, to \u201cthis looks like a molar with a dark spot\u201d.",
                          "At the end the whole crop is squeezed into 512 numbers: the tooth's fingerprint. The head turns the fingerprint into an answer."], 13, gap=22))
pages.append(("Inside ResNet18 \u2014 the Close-Looker", "Four floors of looking, with skip slides, ending in a 512-number fingerprint",
              svg(890, 290, "".join(s8)),
              """<div class="kid"><p><b>Why the skip slides?</b> When you stack many layers, the lesson from the answer has trouble
              travelling back down to the first layers \u2014 like a whisper passed along a long line of kids. A skip slide lets each
              block say \u201cI'll only add what I noticed\u201d, while the original picture slides straight past it. That is the
              \u201cres\u201d (residual) in ResNet, and it is why ResNets learn reliably.</p></div>""",
              """ResNet18 (He et al., 2016): 7\u00d77 convolution and max-pool, then four stages of two basic residual blocks (64, 128,
              256, 512 channels; spatial size 56, 28, 14, 7 for a 224 input), global average pooling, one fully connected layer. Every
              crop is resized to 224 \u00d7 224 and normalised with ImageNet statistics (<code>src/classifiers.py</code>). All our
              ResNet18s start from ImageNet weights and are fine-tuned per job; with a two-class head each has 11.18 M parameters."""))

# ---- 9. one body, many hats
s9 = []
s9.append(box(330, 10, 230, 80, BLUE_L, BLUE, r=16))
s9.append(text(445, 42, "ResNet18 body", 17, BLUE, "bold", "middle") + text(445, 66, "same design, trained separately per job", 12, INK, "normal", "middle"))
hats = [("Stage 2: name tag", "crop 1.5\u00d7 + 4 position numbers", "4 quadrants \u00d7 8 positions = 32", "92.8% end to end (DENTEX)", "in use"),
        ("Stage 3a (spare): cavity yes/no", "tight crop", "2 answers", "leaned on position: flagged 48.2% of molars marked cavity-free", "kept, not default"),
        ("Stage 3b: how deep?", "tight crop", "caries / deep caries", "macro-F1 0.772 vs 0.483 (guess)", "in use"),
        ("Stage 4a: odd near root?", "crop 1.5\u00d7 wide, 2.0\u00d7 tall", "2 answers", "finds 27.5% at 95.9\u201398.6% specificity", "in use, 1 sentence"),
        ("Stage 4b: how bad?", "crop 1.5\u00d7 wide, 2.0\u00d7 tall", "3 bands", "0.294 vs 0.334 for a guess", "switched off"),
        ("BRAR: bone loss", "whole X-ray 1024 \u00d7 512", "1 number (a fraction)", "error 0.104 vs 0.136 (age, sex)", "outside pipeline")]
for i in range(len(hats)):
    x, y = 10 + (i % 3) * 295, 150 + (i // 3) * 200
    s9.append(arrow(445, 91, x + 137, y - 2, "#9DB4E8", 1.5))
for i, (title, crop, out, ev, status) in enumerate(hats):
    col, row = i % 3, i // 3
    x, y = 10 + col * 295, 150 + row * 200
    good = status.startswith("in use")
    col_c = BLUE if good else (GREY if "kept" in status or "outside" in status else RED)
    s9.append(box(x, y, 275, 175, "#FFFFFF", col_c, r=14, sw=2))
    s9.append(text(x + 14, y + 28, title, 14, INK, "bold"))
    s9.append(text(x + 14, y + 54, "looks at: " + crop, 11.5))
    s9.append(text(x + 14, y + 76, "answers: " + out, 11.5))
    words, cur, rows = ev.split(), "", []
    for wd in words:
        if len(cur) + len(wd) > 38: rows.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    rows.append(cur)
    s9.append(lines(x + 14, y + 100, rows, 11.5, gap=17))
    s9.append(badge(x + 14, y + 140, status, col_c, "#FFFFFF"))
pages.append(("One body, many hats", "The same kind of ResNet18, given a different cut-out, a different head and its own training for each stage",
              svg(890, 560, "".join(s9)),
              """<div class="kid"><p>Think of six students who took the same art class (that's the shared ResNet18 design, all starting
              from the same ImageNet lessons). Afterwards each one practises a different job: one reads name tags, one judges cavity
              depth, one checks roots. They have the same kind of eyes, but they are <b>different students</b> with different
              practice. What really makes each job different is <b>what it is shown</b> (the cut-out) and <b>what it must answer</b>
              (the head).</p></div>""",
              """Stage-2 head (<code>src/fdi_head_inference.py</code>): ResNet18 features (512) + an MLP on [cx, cy, w, h] of the box,
              normalised by the full image (4 \u2192 64 \u2192 64), concatenated, then two linear heads, quadrant (4) and position (8);
              the joint log-probabilities give 32 codes, and the Hungarian algorithm makes the assignment one-to-one, so two molars can
              never both be called 17. End-to-end numbering: DENTEX 92.8% (in-domain), Tufts test 63.5%, UFBA-425 44.5% as distributed.
              Stage 4a's label is overlap with an expert abnormality mask, so it is reported as an abnormality flag, never as bone loss."""))

# ---- 10. the cut-out matters
s10 = []
s10.append('<rect x="20" y="150" width="840" height="200" fill="#C9B79C" opacity="0.5"/>')
for cx in (160, 440, 720):
    s10.append(f'<path d="M{cx-45},60 q45,-16 90,0 q9,45 -5,70 l-11,175 q-5,13 -12,0 l-17,-140 l-17,140 q-7,13 -12,0 l-11,-175 q-14,-25 -5,-70 z" fill="#E9EDF2" stroke="#1E2430" stroke-width="2"/>')
    s10.append(f'<circle cx="{cx + 22}" cy="82" r="8" fill="#3A2A1E"/>')
    for nx in (cx - 120, cx + 120):
        s10.append(f'<path d="M{nx-30},70 q30,-10 60,0 q6,30 -3,48 l-7,120 q-4,9 -8,0 l-12,-95 l-12,95 q-4,9 -8,0 l-7,-120 q-9,-18 -3,-48 z" fill="#E9EDF2" opacity="0.45"/>')
s10.append(box(110, 50, 100, 75, "none", BLUE, r=4, sw=3))
s10.append(box(370, 30, 140, 125, "none", BLUE, r=4, sw=3, dash="8,5"))
s10.append(box(650, 20, 140, 300, "none", BLUE, r=4, sw=3, dash="3,4"))
s10.append(text(160, 385, "TIGHT: just the tooth", 14, BLUE, "bold", "middle") + lines(160, 405, ["cavities live on the crown;", "bone nearby is a distraction", "(Stages 3a spare, 3b)"], 12, anchor="middle"))
s10.append(text(440, 385, "1.5\u00d7 all round", 14, BLUE, "bold", "middle") + lines(440, 405, ["see the neighbours, to know", "your seat in the row", "(Stage 2 names)"], 12, anchor="middle"))
s10.append(text(720, 385, "1.5\u00d7 wide, 2\u00d7 tall", 14, BLUE, "bold", "middle") + lines(720, 405, ["look down to the bone", "around the root", "(Stage 4)"], 12, anchor="middle"))
pages.append(("Same eyes, different windows", "Each stage cuts the tooth out differently, because each question lives in a different place",
              svg(880, 460, "".join(s10)),
              """<div class="kid"><p>If you want to know whether a tooth has a cavity, look at the tooth. If you want to know <i>which</i>
              tooth it is, you must also see its neighbours, just as you know your seat in class by who sits next to you. If you want to
              know about the bone, you must look below the tooth. So the cut-out window is part of each stage's design, and it is one of
              the biggest differences between the stages.</p></div>""",
              """Conventions read from the code (<code>src/classifiers.py</code>, <code>src/fdi_head_inference.py</code>): caries gate and
              severity use a 1.0\u00d7 tight crop; the bone-loss branch expands 1.5\u00d7 in width and 2.0\u00d7 in height (teeth are
              about three times taller than wide); the Stage-2 head expands 1.5\u00d7 both ways. Feeding a model the other stage's crop
              raises no error and silently degrades it, which is why each convention is written down in code."""))

# ---- 11. why ResNet18, and why separate bricks
s11 = []
reasons = [("Small and quick", ["11.18 M numbers;", "runs on a laptop", "with no graphics card"]),
           ("Learns from few", ["starts from ImageNet", "lessons, so hundreds to", "thousands of teeth suffice"]),
           ("Trains reliably", ["skip slides keep the", "lesson flowing back", "through all 18 layers"]),
           ("Fair to compare", ["same body everywhere, so", "differences come from the", "crop, the head and the data"])]
for i, (h, rows3) in enumerate(reasons):
    x = 10 + i * 220
    s11.append(box(x, 10, 205, 120, BLUE_L, BLUE, r=14) + text(x + 102, 40, h, 14, BLUE, "bold", "middle") + lines(x + 102, 66, rows3, 11.5, anchor="middle"))
bricks = [("1", ORANGE), ("2", BLUE), ("3a", ORANGE), ("3b", BLUE), ("4", BLUE), ("5\u20136", GREEN)]
for i, (n, c) in enumerate(bricks):
    x = 60 + i * 130
    s11.append(box(x, 190, 110, 60, c, c, r=6))
    for k in range(3): s11.append(f'<rect x="{x + 12 + k*32}" y="180" width="22" height="12" rx="3" fill="{c}"/>')
    s11.append(text(x + 55, 228, "Stage " + n, 15, "#FFFFFF", "bold", "middle"))
s11.append(text(445, 290, "Swapped on 4 Sep: Stage 3a's ResNet18 brick \u2192 a YOLOv11 brick, nothing else retrained", 13, ORANGE, "bold", "middle"))
s11.append(text(445, 312, "Switched off: Stage 4b's grade, still in the box, not in the report", 13, RED, "bold", "middle"))
pages.append(("Why ResNet18, and why separate bricks", "Not the biggest brain \u2014 the right-sized one, used the same way everywhere",
              svg(890, 330, "".join(s11)),
              """<div class="kid"><p>We could have built one giant brain that does everything at once. But then, when something goes
              wrong, you can't tell which part made the mistake, and fixing one skill means retraining everything. With separate
              bricks we tested each one on its own exam, swapped the cavity brick for a better one, and switched off a brick that did
              no better than guessing \u2014 without touching the others.</p></div>""",
              """<b>Honesty note.</b> The repository records the reason for YOLOv11 (the dental benchmark) but, for ResNet18, records what
              was done rather than why. The four reasons above are the standard ones and match the numbers: small (11.18 M) and fast on a
              CPU, ImageNet transfer for small labelled sets, stable training, and a shared backbone that keeps the stages comparable. The
              brick design is the paper's stated reason: \u201cso that each stage could be scored, swapped and audited against its own
              held-out data, and so that a weak stage can be withheld from the report without retraining the rest.\u201d"""))

# ---- 12. connect the dots
rows = [("Turn the X-ray sideways (before 1)", "a fixed rule", "the Finder learned on sideways X-rays; boxes turned back for Stage 2", "picture"),
        ("Find each tooth (1)", "YOLOv11l detect", "\u201cwhere?\u201d on the whole X-ray; dental benchmark win; fast", "boxes"),
        ("Name each tooth (2)", "ResNet18 + position", "\u201cwhat?\u201d on a cut-out, plus where it sits; no duplicate names", "class"),
        ("Find cavity spots (3a)", "YOLOv11l detect", "must point at the spot, so it can't win by guessing", "boxes"),
        ("How deep? (3b)", "ResNet18", "a close look at one crown; beat a position guess", "class"),
        ("Odd near root? (4a)", "ResNet18", "a taller window down to the bone; reported as a flag only", "class"),
        ("Bone points (pose)", "not used", "needs dentist-marked points that no public dataset has", "\u2014"),
        ("Bone loss number (BRAR)", "ResNet18 regression", "one number per patient, outside the pipeline", "number")]
tbl = "<table class='dots'><tr><th>Question</th><th>Tool</th><th>Why this tool</th><th>Gives</th></tr>" + "".join(
    f"<tr><td>{esc(a)}</td><td class='{'o' if 'YOLO' in b else 'b' if 'ResNet' in b else 'g' if 'rule' in b else 'r'}'>{esc(b)}</td><td>{esc(c)}</td><td>{esc(d)}</td></tr>" for a, b, c, d in rows) + "</table>"
pages.append(("Connecting the dots", "Every stage picks the tool that fits its question",
              tbl,
              """<div class="kid"><p><b>The intent, in one line:</b> use a <span class="o">Finder</span> where the question is
              \u201cwhere?\u201d, a <span class="b">Close-Looker</span> where the question is \u201cwhat?\u201d, keep every stage a separate
              brick you can test, and always check each answer against a lazy guess that never looks at the X-ray.</p>
              <p class="small"><b>Words:</b> <b>OPG</b> \u2014 the panoramic X-ray of the whole mouth. <b>FDI name</b> \u2014 a tooth's
              two-digit name: first digit = which quarter of the mouth, second = how far from the middle (16 = upper-right first molar).
              <b>Caries</b> \u2014 a cavity. <b>CEJ</b> \u2014 where crown meets root. <b>Detector</b> \u2014 draws boxes.
              <b>Classifier</b> \u2014 picks an answer for one picture. <b>Pose</b> \u2014 finds points.</p></div>""",
              """<b>Sources in the repository:</b> <code>scripts/run_inference.py</code>; <code>src/fdi_head_inference.py</code>;
              <code>src/classifiers.py</code>; <code>models/README.md</code> and each <code>models/&lt;NN&gt;/run_summary.txt</code>
              (05, 10, 15, 16, 18, 19, 20, 21); <code>docs/results/PAPER_MATERIAL.md</code> \u00a75.1; <code>research_paper/paper.md</code>
              (System, Results); the survey manuscript (Le et al. 2026). Generated 9 Dec 2026. A research prototype: not a medical
              device, and every finding needs a dentist's confirmation."""))

# =====================================================================================  HTML
CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Segoe UI', Arial, sans-serif; color: #1E2430; }
.page { width: 210mm; height: 297mm; padding: 13mm 14mm 11mm; page-break-after: always; position: relative; overflow: hidden; }
.page:last-child { page-break-after: auto; }
.top { display: flex; align-items: center; gap: 10px; margin-bottom: 2mm; }
.pill { background: #1E2430; color: #fff; border-radius: 999px; padding: 2px 10px; font-size: 11px; font-weight: 700; }
h1 { font-size: 25px; margin: 0; line-height: 1.15; }
h2 { font-size: 14px; font-weight: 400; color: #4A5260; margin: 2mm 0 5mm; }
.fig { margin: 0 0 4mm; }
.kid { font-size: 14.5px; line-height: 1.5; }
.kid p { margin: 0 0 3mm; } .kid ol { margin: 0 0 3mm; padding-left: 6mm; } .kid li { margin-bottom: 2mm; }
.grown { position: absolute; left: 14mm; right: 14mm; bottom: 11mm; background: #EEF2F7; border-left: 5px solid #5B6B85;
         border-radius: 8px; padding: 3mm 4mm; font-size: 11px; line-height: 1.45; color: #2A3240; }
.grown .lab { font-weight: 700; color: #5B6B85; text-transform: uppercase; font-size: 10px; letter-spacing: .06em; display: block; margin-bottom: 1mm; }
code { font-family: Consolas, monospace; font-size: 10.5px; background: #fff; padding: 0 3px; border-radius: 3px; }
.o { color: #E8781E; font-weight: 700; } .b { color: #2F64D6; font-weight: 700; } .r { color: #C93C3C; font-weight: 700; } .g { color: #6E7581; font-weight: 700; }
.plug { display: flex; gap: 4mm; margin-top: 1mm; }
.card { flex: 1; border-radius: 10px; padding: 3mm 4mm; font-size: 12.5px; line-height: 1.45; }
.card.o { background: #FFE9D2; border: 2px solid #E8781E; color: #1E2430; font-weight: 400; }
.card h3 { margin: 0 0 1mm; font-size: 14px; color: #B85A0F; }
.card p { margin: 0; }
table.dots { border-collapse: collapse; width: 100%; font-size: 13px; margin-bottom: 6mm; }
table.dots th { background: #1E2430; color: #fff; text-align: left; padding: 7px 8px; }
table.dots td { border-bottom: 1px solid #D5DAE2; padding: 8px; vertical-align: top; }
.small { font-size: 12.5px; color: #3A4250; }
.foot { position: absolute; right: 14mm; top: 8mm; font-size: 10px; color: #8A92A0; }
"""
html = ["<!DOCTYPE html><html><head><meta charset='utf-8'><title>YOLOv11 and ResNet18 in our dental X-ray helper</title><style>", CSS, "</style></head><body>"]
for i, (h, sub, fig, kid, grown) in enumerate(pages, 1):
    html.append(f"<section class='page'><div class='foot'>{i} / {len(pages)}</div><div class='top'><span class='pill'>Explainer</span></div>"
                f"<h1>{esc(h)}</h1><h2>{esc(sub)}</h2><div class='fig'>{fig}</div>{kid}"
                f"<div class='grown'><span class='lab'>For grown-ups \u2014 the exact facts</span>{grown}</div></section>")
html.append("</body></html>")
(HERE / "explainer.html").write_text("".join(html), encoding="utf-8")
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
pdf = HERE / "yolo11_resnet18_explainer.pdf"
subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                f"--print-to-pdf={pdf}", (HERE / "explainer.html").as_uri()], check=True, capture_output=True, timeout=120)
print("wrote", pdf, pdf.stat().st_size, "bytes;", len(pages), "pages")
