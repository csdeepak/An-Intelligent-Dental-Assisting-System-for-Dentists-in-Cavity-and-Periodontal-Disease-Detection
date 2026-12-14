"""
Layout engine for the final-review deck: one slide model, two renderers.

Every slide is a list of elements placed in inches on the 10 x 5.625 in canvas of the PES
Phase-3 template. `render_pptx` writes them onto that template's own master (so the theme,
fonts and layouts are the template's), and `render_html` writes the same elements into a
single self-contained HTML file whose 16:9 stage is sized in the same units (CSS `in` and
`pt`), so both files carry the same design, the same coordinates and the same words.
"""
import base64
import html
import io
import json
import re
from pathlib import Path

from PIL import Image
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt
from pptx.dml.color import RGBColor

# ---------------------------------------------------------------- design tokens
NAVY, ORANGE, INK, INK2, MUTED, FOOT = "002060", "E86A16", "0F172A", "334155", "64748B", "94A3B8"
CARD, LAV, RULE, WHITE = "F1F5F9", "ECEFFB", "CBD5E1", "FFFFFF"
GOOD, BAD, WARN = "1F7A5C", "C1121F", "B06A00"
PEACH, MINT, NAVYT, ROSE = "FDF1E8", "E7F3EE", "E3EAF6", "FBEAEC"
FONT, MONO = "Roboto", "Consolas"
W_IN, H_IN = 10.0, 5.625
TEAM = "ARCHANA | SRUJAN | GUNADEEP | DEEPAK"

# ---------------------------------------------------------------- inline markup
# **bold**  ^^orange bold^^  ~~navy bold~~  ``monospace``  [[text|url]] link
_TOK = re.compile(r"(\*\*.+?\*\*|\^\^.+?\^\^|~~.+?~~|``.+?``|\[\[.+?\]\])")


def runs(s):
    out = []
    for part in _TOK.split(s):
        if not part:
            continue
        if part.startswith("**"):
            out.append(dict(t=part[2:-2], b=True))
        elif part.startswith("^^"):
            out.append(dict(t=part[2:-2], b=True, c=ORANGE))
        elif part.startswith("~~"):
            out.append(dict(t=part[2:-2], b=True, c=NAVY))
        elif part.startswith("``"):
            out.append(dict(t=part[2:-2], f=MONO))
        elif part.startswith("[["):
            t, u = part[2:-2].split("|", 1)
            out.append(dict(t=t, u=u, c="1D4ED8"))
        else:
            out.append(dict(t=part))
    return out


def paras(items):
    """A string or a list of strings/dicts -> paragraph dicts. '- ' starts a bullet,
    '-- ' a second-level bullet."""
    if isinstance(items, str):
        items = [items]
    out = []
    for it in items:
        if isinstance(it, dict):
            out.append(it)
            continue
        lvl = 0
        if it.startswith("-- "):
            lvl, it = 2, it[3:]
        elif it.startswith("- "):
            lvl, it = 1, it[2:]
        out.append(dict(runs=runs(it), bullet=lvl))
    return out


# ---------------------------------------------------------------- slide model
class Slide:
    def __init__(self, kind="content", title="", kicker="", notes="", section=None):
        self.kind, self.title, self.kicker, self.notes, self.section = kind, title, kicker, notes, section
        self.els = []

    # primitives ---------------------------------------------------------------
    def rect(self, x, y, w, h, fill=CARD, line=None, lw=0.75, r=0.0, oval=False, name=None):
        self.els.append(dict(k="rect", x=x, y=y, w=w, h=h, fill=fill, line=line, lw=lw, r=r,
                             oval=oval, name=name))

    def text(self, x, y, w, h, body, size=11, color=INK, bold=False, italic=False, align="l",
             anchor="t", margin=(0.04, 0.03, 0.04, 0.03), sa=0, font=FONT, fill=None, ls=1.0,
             name=None):
        self.els.append(dict(k="text", x=x, y=y, w=w, h=h, paras=paras(body), size=size,
                             color=color, bold=bold, italic=italic, align=align, anchor=anchor,
                             margin=margin, sa=sa, font=font, fill=fill, ls=ls, name=name))

    def line(self, x1, y1, x2, y2, color=RULE, lw=1.0):
        self.els.append(dict(k="line", x1=x1, y1=y1, x2=x2, y2=y2, color=color, lw=lw))

    def image(self, path, x, y, w, h, align="c", valign="m", link=None, live=None, border=None,
              name=None):
        iw, ih = Image.open(path).size
        s = min(w / iw, h / ih)
        dw, dh = iw * s, ih * s
        dx = x + {"l": 0, "c": (w - dw) / 2, "r": w - dw}[align]
        dy = y + {"t": 0, "m": (h - dh) / 2, "b": h - dh}[valign]
        self.els.append(dict(k="image", path=str(path), x=dx, y=dy, w=dw, h=dh, link=link,
                             live=live, border=border, name=name))
        return dx, dy, dw, dh

    def video(self, path, poster, x, y, w, h, name=None, captions=None):
        """An embedded MP4: a movie shape in the PPTX, an inline <video> in the HTML.
        captions: an .srt file, offered in the HTML player as an English captions track."""
        self.els.append(dict(k="video", path=str(path), poster=str(poster), x=x, y=y, w=w, h=h,
                             name=name, captions=str(captions) if captions else None))

    def table(self, x, y, col_w, rows, size=8.5, row_h=0.3, head_fill=NAVY, head_color=WHITE,
              zebra=(WHITE, CARD), highlight=None, aligns=None, bold_first_col=False,
              margin=(0.05, 0.03, 0.05, 0.03), head_size=None, name=None):
        """rows[0] is the header. highlight: {row_index: fill}. Cells take inline markup."""
        self.els.append(dict(k="table", x=x, y=y, col_w=col_w, rows=rows, size=size, row_h=row_h,
                             head_fill=head_fill, head_color=head_color, zebra=zebra,
                             highlight=highlight or {}, aligns=aligns, bfc=bold_first_col,
                             margin=margin, head_size=head_size or size, name=name))

    def bars(self, x, y, w, h, cats, vals, colors, fmt="{:.3f}", vmax=None, label_w=2.2,
             size=9.5, title=None, name=None):
        self.els.append(dict(k="bars", x=x, y=y, w=w, h=h, cats=cats, vals=vals, colors=colors,
                             fmt=fmt, vmax=vmax, label_w=label_w, size=size, title=title,
                             name=name))

    # composites ---------------------------------------------------------------
    def card(self, x, y, w, h, head, body, fill=CARD, head_color=NAVY, size=9.5, head_size=11,
             accent=None, line=None, gap=0.3, sa=3):
        self.rect(x, y, w, h, fill=fill, r=0.07, line=line)
        if accent:
            self.rect(x, y + 0.1, 0.05, h - 0.2, fill=accent)
        self.text(x + 0.1, y + 0.06, w - 0.2, 0.3, f"**{head}**" if head else "", size=head_size,
                  color=head_color)
        self.text(x + 0.1, y + 0.06 + gap, w - 0.2, h - 0.12 - gap, body, size=size, color=INK2,
                  sa=sa)

    def tile(self, x, y, w, h, big, label, color=NAVY, fill=WHITE, big_size=24, label_size=8.5,
             line=RULE, big_h=None):
        self.rect(x, y, w, h, fill=fill, r=0.07, line=line)
        bh = big_h or big_size / 72 * 1.35
        self.text(x + 0.08, y + 0.06, w - 0.16, bh, f"**{big}**", size=big_size, color=color)
        self.text(x + 0.08, y + 0.06 + bh, w - 0.16, h - 0.1 - bh, label, size=label_size,
                  color=INK2)

    def chip(self, x, y, w, h, label, fill=ORANGE, color=WHITE, size=9, bold=True):
        self.rect(x, y, w, h, fill=fill, r=min(h / 2, 0.12))
        self.text(x, y, w, h, f"**{label}**" if bold else label, size=size, color=color,
                  align="c", anchor="m", margin=(0, 0, 0, 0))

    def numdot(self, x, y, d, label, fill=NAVY, color=WHITE, size=10):
        self.rect(x, y, d, d, fill=fill, oval=True)
        self.text(x, y, d, d, f"**{label}**", size=size, color=color, align="c", anchor="m",
                  margin=(0, 0, 0, 0))


# ---------------------------------------------------------------- media
class Media:
    """Downscale every source image once, so the PPTX and the HTML embed identical bytes."""

    def __init__(self, out_dir):
        self.dir = Path(out_dir) / "_media"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.cache = {}

    def get(self, src, max_w=1800, crop=None, key=None, quality=86):
        k = key or (str(src), crop, max_w)
        if k in self.cache:
            return self.cache[k]
        im = Image.open(src)
        if crop:
            im = im.crop(crop)
        if im.width > max_w:
            im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
        stem = Path(src).stem + (f"_crop{abs(hash(crop)) % 10000}" if crop else "")
        photo = Path(src).suffix.lower() in (".jpg", ".jpeg")
        if photo:
            out = self.dir / f"{stem}.jpg"
            im.convert("RGB").save(out, quality=quality, optimize=True)
        else:
            out = self.dir / f"{stem}.png"
            if im.mode == "P":
                im = im.convert("RGBA")
            im.save(out, optimize=True)
        self.cache[k] = out
        return out


# ---------------------------------------------------------------- chrome per slide kind
def chrome(slide, n, total, logo):
    """The template's frame, added to every slide before its own elements."""
    e = []
    if slide.kind == "content":
        e.append(dict(k="rect", x=0, y=0, w=W_IN, h=0.83, fill=NAVY, line=None, lw=0, r=0,
                      oval=False, name="Title bar"))
        size = 24 if len(slide.title) <= 46 else (21 if len(slide.title) <= 58 else 19)
        e.append(dict(k="text", x=0.42, y=0.0, w=8.45, h=0.83, paras=paras(slide.title), size=size,
                      color=WHITE, bold=True, italic=False, align="l", anchor="m",
                      margin=(0, 0, 0, 0), sa=0, font=FONT, fill=None, ls=0.95, name="Title"))
        e.append(dict(k="rect", x=8.98, y=0.05, w=0.81, h=0.93, fill=WHITE, line=None, lw=0,
                      r=0.06, oval=False, name="Logo plate"))
        e.append(dict(k="image", path=str(logo), x=8.98, y=0.05, w=0.81, h=0.93, link=None,
                      live=None, border=None, name="PES logo"))
        if slide.kicker:
            e.append(dict(k="text", x=0.42, y=0.88, w=7.5, h=0.26, paras=paras(slide.kicker),
                          size=8.5, color=ORANGE, bold=True, italic=False, align="l", anchor="m",
                          margin=(0, 0, 0, 0), sa=0, font=FONT, fill=None, ls=1.0, name="Kicker"))
    if slide.kind in ("content", "outline"):
        e.append(dict(k="text", x=0, y=5.31, w=W_IN, h=0.28, paras=paras(TEAM), size=8,
                      color=FOOT, bold=False, italic=False, align="c", anchor="m",
                      margin=(0, 0, 0, 0), sa=0, font=FONT, fill=None, ls=1.0, name="Footer"))
        e.append(dict(k="text", x=9.0, y=5.31, w=0.62, h=0.28, paras=paras(f"{n}"), size=8,
                      color=FOOT, bold=False, italic=False, align="r", anchor="m",
                      margin=(0, 0, 0, 0), sa=0, font=FONT, fill=None, ls=1.0, name="Slide number"))
    return e


# ================================================================= PPTX renderer
def _rgb(h):
    return RGBColor.from_string(h)


def _I(v):
    return Emu(int(round(v * 914400)))


def _bullet(p, level, color):
    pPr = p._p.get_or_add_pPr()
    mar = {1: 0.17, 2: 0.34}[level]
    pPr.set("marL", str(int(mar * 914400)))
    pPr.set("indent", str(int(-0.15 * 914400)))
    bc = etree.SubElement(pPr, qn("a:buClr"))
    etree.SubElement(bc, qn("a:srgbClr")).set("val", color)
    etree.SubElement(pPr, qn("a:buFont")).set("typeface", "Arial")
    etree.SubElement(pPr, qn("a:buChar")).set("char", "•" if level == 1 else "–")


def _fill_runs(p, rr, size, color, bold, italic, font):
    for r in rr:
        run = p.add_run()
        run.text = r["t"]
        f = run.font
        f.size = Pt(r.get("s", size))
        f.bold = r.get("b", bold)
        f.italic = italic
        f.name = r.get("f", font)
        f.color.rgb = _rgb(r.get("c", color))
        if r.get("u"):
            run.hyperlink.address = r["u"]
            f.underline = True


def _pp_text(sl, e):
    tb = sl.shapes.add_textbox(_I(e["x"]), _I(e["y"]), _I(e["w"]), _I(e["h"]))
    if e.get("name"):
        tb.name = e["name"]
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    ml, mt, mr, mb = e["margin"]
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = map(_I, (ml, mt, mr, mb))
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[e["anchor"]]
    if e.get("fill"):
        tb.fill.solid()
        tb.fill.fore_color.rgb = _rgb(e["fill"])
    for i, pd in enumerate(e["paras"]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[pd.get("align", e["align"])]
        if e["ls"] != 1.0:
            p.line_spacing = e["ls"]
        sa = pd.get("sa", e["sa"])
        if sa and i < len(e["paras"]) - 1:
            p.space_after = Pt(sa)
        if pd.get("bullet"):
            _bullet(p, pd["bullet"], ORANGE if pd["bullet"] == 1 else MUTED)
        _fill_runs(p, pd["runs"], pd.get("size", e["size"]), pd.get("color", e["color"]),
                   e["bold"], e["italic"], e["font"])


def _pp_rect(sl, e):
    shape = MSO_SHAPE.OVAL if e["oval"] else (MSO_SHAPE.ROUNDED_RECTANGLE if e["r"] else MSO_SHAPE.RECTANGLE)
    s = sl.shapes.add_shape(shape, _I(e["x"]), _I(e["y"]), _I(e["w"]), _I(e["h"]))
    if e.get("name"):
        s.name = e["name"]
    if e["r"] and not e["oval"]:
        s.adjustments[0] = min(0.5, e["r"] / min(e["w"], e["h"]))
    if e["fill"]:
        s.fill.solid()
        s.fill.fore_color.rgb = _rgb(e["fill"])
    else:
        s.fill.background()
    if e["line"]:
        s.line.color.rgb = _rgb(e["line"])
        s.line.width = Pt(e["lw"])
    else:
        s.line.fill.background()
    s.shadow.inherit = False


def _pp_image(sl, e):
    pic = sl.shapes.add_picture(e["path"], _I(e["x"]), _I(e["y"]), _I(e["w"]), _I(e["h"]))
    if e.get("name"):
        pic.name = e["name"]
    if e.get("border"):
        pic.line.color.rgb = _rgb(e["border"])
        pic.line.width = Pt(0.75)
    url = e.get("link") or e.get("live")
    if url:
        pic.click_action.hyperlink.address = url


def _pp_video(sl, e):
    mv = sl.shapes.add_movie(e["path"], _I(e["x"]), _I(e["y"]), _I(e["w"]), _I(e["h"]),
                             poster_frame_image=e["poster"], mime_type="video/mp4")
    if e.get("name"):
        mv.name = e["name"]


def _pp_table(sl, e):
    rows, cw = e["rows"], e["col_w"]
    rh = e["row_h"] if isinstance(e["row_h"], (list, tuple)) else [e["row_h"]] * len(rows)
    gf = sl.shapes.add_table(len(rows), len(cw), _I(e["x"]), _I(e["y"]), _I(sum(cw)),
                             _I(sum(rh)))
    if e.get("name"):
        gf.name = e["name"]
    t = gf.table
    t.first_row = True
    t.horz_banding = False
    for j, w in enumerate(cw):
        t.columns[j].width = _I(w)
    rh = e["row_h"] if isinstance(e["row_h"], (list, tuple)) else [e["row_h"]] * len(rows)
    for i, h in enumerate(rh):
        t.rows[i].height = _I(h)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j)
            ml, mt, mr, mb = e["margin"]
            c.margin_left, c.margin_top, c.margin_right, c.margin_bottom = map(_I, (ml, mt, mr, mb))
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            fill = e["head_fill"] if i == 0 else e["highlight"].get(i, e["zebra"][(i - 1) % 2])
            c.fill.solid()
            c.fill.fore_color.rgb = _rgb(fill)
            tf = c.text_frame
            tf.word_wrap = True
            align = (e["aligns"][j] if e["aligns"] else "l")
            pl = paras(val if isinstance(val, list) else str(val))
            for k, pd in enumerate(pl):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
                color = e["head_color"] if i == 0 else INK
                bold = (i == 0) or (e["bfc"] and j == 0)
                _fill_runs(p, pd["runs"], e["head_size"] if i == 0 else e["size"], color, bold, False, FONT)


def _pp_bars(sl, e):
    cd = CategoryChartData()
    cats, vals, cols = list(reversed(e["cats"])), list(reversed(e["vals"])), list(reversed(e["colors"]))
    cd.categories = cats
    cd.add_series("F1", vals)
    gf = sl.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, _I(e["x"]), _I(e["y"]), _I(e["w"]),
                             _I(e["h"]), cd)
    if e.get("name"):
        gf.name = e["name"]
    ch = gf.chart
    ch.has_legend = False
    ch.font.name = FONT
    ch.font.size = Pt(e["size"])
    ch.font.color.rgb = _rgb(INK2)
    if e.get("title"):
        ch.has_title = True
        ch.chart_title.text_frame.text = e["title"]
        tp = ch.chart_title.text_frame.paragraphs[0]
        tp.runs[0].font.size = Pt(e["size"] + 0.5)
        tp.runs[0].font.bold = True
        tp.runs[0].font.color.rgb = _rgb(NAVY)
    else:
        ch.has_title = False
    plot = ch.plots[0]
    plot.gap_width = 55
    plot.vary_by_categories = False
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = "0.000"
    dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(e["size"])
    dl.font.bold = True
    ser = plot.series[0]
    for i, c in enumerate(cols):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = _rgb(c)
    va = ch.value_axis
    va.minimum_scale = 0
    va.maximum_scale = e["vmax"] or max(vals) * 1.2
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = _rgb("E2E8F0")
    va.tick_labels.font.size = Pt(e["size"] - 1.5)
    va.tick_labels.number_format = "0.0"
    va.tick_labels.number_format_is_linked = False
    va.format.line.fill.background()
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(e["size"])
    ca.format.line.color.rgb = _rgb(RULE)
    ca.has_major_gridlines = False


def _pp_line(sl, e):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, _I(e["x1"]), _I(e["y1"]), _I(e["x2"]), _I(e["y2"]))
    c.line.color.rgb = _rgb(e["color"])
    c.line.width = Pt(e["lw"])


def render_pptx(slides, template, out_path, logo, meta):
    prs = Presentation(template)
    lst = prs.slides._sldIdLst
    for sid in list(lst):                     # drop the template's own 34 slides; keep its master
        prs.part.drop_rel(sid.rId)
        lst.remove(sid)
    blank = [l for l in prs.slide_layouts if l.name == "BLANK"][0]
    total = len(slides)
    for n, s in enumerate(slides, 1):
        sl = prs.slides.add_slide(blank)
        for ph in list(sl.placeholders):
            ph._element.getparent().remove(ph._element)
        for e in chrome(s, n, total, logo) + s.els:
            {"rect": _pp_rect, "text": _pp_text, "image": _pp_image, "table": _pp_table,
             "bars": _pp_bars, "line": _pp_line, "video": _pp_video}[e["k"]](sl, e)
        if s.notes:
            sl.notes_slide.notes_text_frame.text = s.notes
    cp = prs.core_properties
    cp.title, cp.author, cp.subject = meta["title"], meta["author"], meta["subject"]
    cp.keywords = "OPG; dental caries; tooth numbering; image-blind baseline; external validation"
    prs.save(out_path)


# ================================================================= HTML renderer
def _esc(s):
    return html.escape(s, quote=True)


def _css_color(h):
    return "#" + h


def _h_runs(rr, size, color, bold, font):
    out = []
    for r in rr:
        st = []
        if r.get("b", bold):
            st.append("font-weight:700")
        if r.get("c") and r.get("c") != color:
            st.append(f"color:#{r['c']}")
        if r.get("f"):
            st.append("font-family:Consolas,'Roboto Mono',monospace")
        if r.get("s"):
            st.append(f"font-size:{r['s']}pt")
        t = _esc(r["t"])
        span = f'<span style="{";".join(st)}">{t}</span>' if st else t
        if r.get("u"):
            span = f'<a href="{_esc(r["u"])}" target="_blank" rel="noopener">{span}</a>'
        out.append(span)
    return "".join(out)


def _h_text(e):
    ml, mt, mr, mb = e["margin"]
    jc = {"t": "flex-start", "m": "center", "b": "flex-end"}[e["anchor"]]
    st = (f"left:{e['x']}in;top:{e['y']}in;width:{e['w']}in;height:{e['h']}in;"
          f"padding:{mt}in {mr}in {mb}in {ml}in;justify-content:{jc};font-size:{e['size']}pt;"
          f"color:#{e['color']};text-align:{ {'l': 'left', 'c': 'center', 'r': 'right'}[e['align']] };"
          f"line-height:{round(1.17 * e['ls'], 3)};")
    if e["bold"]:
        st += "font-weight:700;"
    if e["italic"]:
        st += "font-style:italic;"
    if e["font"] == MONO:
        st += "font-family:Consolas,'Roboto Mono',monospace;"
    if e.get("fill"):
        st += f"background:#{e['fill']};"
    ps = []
    for i, pd in enumerate(e["paras"]):
        pst = []
        sa = pd.get("sa", e["sa"])
        if sa and i < len(e["paras"]) - 1:
            pst.append(f"margin-bottom:{sa}pt")
        if pd.get("align"):
            pst.append(f"text-align:{ {'l': 'left', 'c': 'center', 'r': 'right'}[pd['align']] }")
        if pd.get("size"):
            pst.append(f"font-size:{pd['size']}pt")
        cls = f' class="b{pd["bullet"]}"' if pd.get("bullet") else ""
        inner = _h_runs(pd["runs"], e["size"], e["color"], e["bold"], e["font"]) or "&nbsp;"
        ps.append(f'<p{cls} style="{";".join(pst)}">{inner}</p>')
    return f'<div class="el tx" style="{st}">{"".join(ps)}</div>'


def _h_rect(e):
    st = f"left:{e['x']}in;top:{e['y']}in;width:{e['w']}in;height:{e['h']}in;"
    st += f"background:#{e['fill']};" if e["fill"] else ""
    st += f"border:{e['lw']}pt solid #{e['line']};" if e["line"] else ""
    if e["oval"]:
        st += "border-radius:50%;"
    elif e["r"]:
        st += f"border-radius:{e['r']}in;"
    return f'<div class="el" style="{st}"></div>'


def _h_line(e):
    import math
    dx, dy = e["x2"] - e["x1"], e["y2"] - e["y1"]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx))
    st = (f"left:{e['x1']}in;top:{e['y1']}in;width:{L}in;height:0;border-top:{e['lw']}pt solid "
          f"#{e['color']};transform-origin:0 0;transform:rotate({ang}deg);")
    return f'<div class="el" style="{st}"></div>'


def _data_uri(path):
    p = Path(path)
    mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def _h_image(e, uris):
    uri = uris.setdefault(e["path"], _data_uri(e["path"]))
    st = f"left:{e['x']}in;top:{e['y']}in;width:{e['w']}in;height:{e['h']}in;"
    if e.get("border"):
        st += f"outline:0.75pt solid #{e['border']};"
    img = f'<img src="{uri}" alt="{_esc(e.get("name") or "")}" style="width:100%;height:100%">'
    if e.get("live"):
        u = _esc(e["live"])
        return (f'<div class="el live" style="{st}" data-live="{u}">{img}'
                f'<button class="livebtn" type="button">&#9654; Run the live demo here</button></div>')
    if e.get("link"):
        img = f'<a href="{_esc(e["link"])}" target="_blank" rel="noopener">{img}</a>'
    return f'<div class="el" style="{st}">{img}</div>'


def _h_video(e, uris, blobs):
    """The MP4 rides in the same file as base64 in an inert <script>; web.JS turns it into a
    blob: URL after load, so the HTML stays one self-contained file and seeking still works."""
    poster = uris.setdefault(e["poster"], _data_uri(e["poster"]))
    vid = f"vid{len(blobs) + 1}"
    blobs.append(f'<script type="application/octet-stream" id="{vid}">'
                 f'{base64.b64encode(Path(e["path"]).read_bytes()).decode()}</script>')
    cc = ""
    if e.get("captions"):
        srt = Path(e["captions"]).read_text(encoding="utf-8").replace("\r\n", "\n")
        vtt = "WEBVTT\n\n" + re.sub(r"(\d\d:\d\d:\d\d),(\d\d\d)", r"\1.\2", srt)
        blobs.append(f'<script type="text/vtt" id="{vid}cc">{_esc(vtt)}</script>')
        cc = f' data-cc="{vid}cc"'
    st = f"left:{e['x']}in;top:{e['y']}in;width:{e['w']}in;height:{e['h']}in;"
    return (f'<div class="el vid" style="{st}"><video controls playsinline preload="none" '
            f'poster="{poster}" data-b64="{vid}"{cc} title="{_esc(e.get("name") or "Video")}">'
            f'</video></div>')


def _h_table(e):
    rows, cw = e["rows"], e["col_w"]
    rh = e["row_h"] if isinstance(e["row_h"], (list, tuple)) else [e["row_h"]] * len(rows)
    ml, mt, mr, mb = e["margin"]
    cols = "".join(f'<col style="width:{w}in">' for w in cw)
    trs = []
    for i, row in enumerate(rows):
        tds = []
        for j, val in enumerate(row):
            fill = e["head_fill"] if i == 0 else e["highlight"].get(i, e["zebra"][(i - 1) % 2])
            color = e["head_color"] if i == 0 else INK
            bold = (i == 0) or (e["bfc"] and j == 0)
            align = (e["aligns"][j] if e["aligns"] else "l")
            pl = paras(val if isinstance(val, list) else str(val))
            inner = "<br>".join(_h_runs(pd["runs"], 0, color, bold, FONT) for pd in pl)
            tds.append(f'<td style="background:#{fill};color:#{color};'
                       f'{"font-weight:700;" if bold else ""}text-align:'
                       f'{ {"l": "left", "c": "center", "r": "right"}[align] };'
                       f'font-size:{e["head_size"] if i == 0 else e["size"]}pt;'
                       f'padding:{mt}in {mr}in {mb}in {ml}in">{inner}</td>')
        trs.append(f'<tr style="height:{rh[i]}in">{"".join(tds)}</tr>')
    st = f"left:{e['x']}in;top:{e['y']}in;width:{sum(cw)}in;"
    return f'<table class="el tb" style="{st}"><colgroup>{cols}</colgroup>{"".join(trs)}</table>'


def _h_bars(e):
    vmax = e["vmax"] or max(e["vals"]) * 1.2
    n = len(e["cats"])
    top = 0.32 if e.get("title") else 0.05
    rowh = (e["h"] - top - 0.25) / n
    out = [f'<div class="el bars" style="left:{e["x"]}in;top:{e["y"]}in;width:{e["w"]}in;'
           f'height:{e["h"]}in;font-size:{e["size"]}pt">']
    if e.get("title"):
        out.append(f'<div class="btitle" style="font-size:{e["size"] + 0.5}pt">{_esc(e["title"])}</div>')
    plot_w = e["w"] - e["label_w"] - 0.55
    for i, (c, v, col) in enumerate(zip(e["cats"], e["vals"], e["colors"])):
        y = top + i * rowh
        bw = plot_w * v / vmax
        out.append(f'<div class="blab" style="top:{y}in;height:{rowh}in;width:{e["label_w"] - 0.08}in">{_esc(c)}</div>')
        out.append(f'<div class="bbar" style="top:{y + rowh * 0.2}in;height:{rowh * 0.6}in;'
                   f'left:{e["label_w"]}in;width:{bw}in;background:#{col}"></div>')
        out.append(f'<div class="bval" style="top:{y}in;height:{rowh}in;left:{e["label_w"] + bw + 0.06}in">'
                   f'{e["fmt"].format(v)}</div>')
    out.append(f'<div class="baxis" style="left:{e["label_w"]}in;top:{top}in;height:{n * rowh}in"></div>')
    out.append("</div>")
    return "".join(out)


def render_html(slides, out_path, logo, meta, css, js):
    uris = {}
    blobs = []
    secs = []
    total = len(slides)
    for n, s in enumerate(slides, 1):
        parts = []
        for e in chrome(s, n, total, logo) + s.els:
            k = e["k"]
            parts.append(_h_text(e) if k == "text" else _h_rect(e) if k == "rect" else
                         _h_line(e) if k == "line" else _h_image(e, uris) if k == "image" else
                         _h_video(e, uris, blobs) if k == "video" else
                         _h_table(e) if k == "table" else _h_bars(e))
        label = re.sub(r"[*^~`\[\]]", "", s.title or s.kind.title())
        notes = _esc(s.notes).replace("\n", "<br>") if s.notes else ""
        secs.append(
            f'<section class="slide" id="s{n}" data-n="{n}" data-title="{_esc(label)}">'
            f'<div class="frame"><div class="stage">{"".join(parts)}</div></div>'
            f'<div class="notes"><b>Speaker notes · slide {n}</b><br>{notes}</div></section>')
    logo_uri = uris.setdefault(str(logo), _data_uri(logo))
    toc = "".join(
        f'<a href="#s{i}">{i:02d} · {_esc(re.sub(r"[*^~`]", "", s.title or s.kind.title()))}</a>'
        for i, s in enumerate(slides, 1))
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(meta['title'])}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Roboto:ital,wght@0,400;0,500;0,700;1,400&family=Roboto+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>{css}</style>
</head>
<body>
<header class="topbar">
  <img class="tlogo" src="{logo_uri}" alt="PES University">
  <div class="ttl"><b>{_esc(meta['title'])}</b><span>{_esc(meta['subject'])}</span></div>
  <nav>
    <span class="count" id="count">1 / {total}</span>
    <button type="button" id="btnToc" title="Slide list (L)">Slides</button>
    <button type="button" id="btnNotes" title="Speaker notes (N)">Notes</button>
    <button type="button" id="btnPresent" class="primary" title="Present (P) · arrows to move · Esc to leave">&#9654; Present</button>
  </nav>
</header>
<aside class="toc" id="toc">{toc}</aside>
<main id="deck">{''.join(secs)}</main>
<footer class="pagefoot">{_esc(meta['footer'])}</footer>
{''.join(blobs)}
<script>{js}</script>
</body>
</html>"""
    Path(out_path).write_text(doc, encoding="utf-8")
