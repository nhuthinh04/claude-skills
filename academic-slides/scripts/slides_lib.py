"""Building blocks that reproduce the design of template/lab_template.pptx.

The template is a finished example deck, not an empty Office template: every slide sits on the
"Blank" layout and is built from plain text boxes and rounded rectangles in one fixed style
(Arial, one accent colour, thin grey rules).  These helpers copy that style so new decks look
like the group's own slides.  All geometry is in points on a 960 x 540 pt slide.

    from slides_lib import *
    prs = open_deck()                      # template with its sample slides removed
    title_slide(prs, tag=..., title=..., authors=..., affiliation=..., ref=..., presenter=...)
    s = content_slide(prs, "02 · BỐI CẢNH", "Một câu kết luận", "Nguồn · ghi chú")
    bullets(s, ["...", "..."]);  cards(s, [(head, body), ...]);  takeaway(s, "...")
    table(s, rows);  figure(s, "fig.png", caption="Hình 1 ...", alt="mô tả")
    video(s, "result.mp4", poster="frame.png", caption="Video 1 ...", alt="mô tả")
    thanks_slide(prs)                      # closing slide, always last
    save(prs, "slides/2026-01-01_ten.pptx")

HUST look (the university's PowerPoint template 2026): prs = open_deck("hust"). The same calls then use the
HUST backgrounds, red instead of blue, and put the source line inside the red bar at the bottom.

The template (white, HUST logo + AiRA Lab logo in the top-right corner) ships with the skill in
assets/lab_template.pptx; a template/lab_template.pptx in the project takes precedence.
"""

import copy
import os
import re

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

# --- design tokens taken from the template -------------------------------------------------
FONT = "Arial"
INK = "1B1F24"        # titles, strong text
BODY = "4A505C"       # body text
MUTED = "6B717C"      # footer, captions
ACCENT = "1F5A96"     # the single accent colour (eyebrow, key numbers, highlights)
ACCENT_TINT = "EAF1F8"  # highlighted table row
TAKE_FILL = "D3E2F1"    # key-takeaway box: one step darker than ACCENT_TINT, so it never looks like a card
CARD = "F3F5F8"       # card background
HEADER_FILL = "E8EDF2"  # table header
RULE = "D3DAE2"       # table rules
PALETTE = {INK, BODY, MUTED, ACCENT, ACCENT_TINT, TAKE_FILL, CARD, HEADER_FILL, RULE, "FFFFFF"}

SLIDE_W, SLIDE_H = 960, 540
MARGIN = 54
CONTENT_W = SLIDE_W - 2 * MARGIN      # 852
TOP = 140                              # content starts here, below the title block
BOTTOM = 490                           # content must end above the footer (y = 500)
LOGO_LEFT = 808                        # the two logos occupy x > 820 pt, y < 80 pt (slide master)
HEAD_W = LOGO_LEFT - MARGIN            # width of eyebrow and title, so they never run under the logos
TITLE_SIZE = 30                        # content-slide title (pt); one line holds ~42 characters
EQ_MAX = 28                            # equations stay below the title size (display maths 22-26 pt)

# Standard layouts (pt), so figures have the same weight on every slide and there is room for words:
#   FIG_WIDE : figure over the full width, caption, then a one-line takeaway(y=TAKE_Y, h=TAKE_H)
#   FIG_LEFT : figure on the left, TEXT_RIGHT holds 2-3 short bullets or a takeaway beside it
FIG_WIDE = dict(x=MARGIN, y=TOP, w=CONTENT_W, h=245)
FIG_LEFT = dict(x=MARGIN, y=TOP, w=520, h=290)
TEXT_RIGHT = dict(x=MARGIN + 520 + 24, y=TOP, w=CONTENT_W - 520 - 24)
TAKE_Y, TAKE_H = 426, 58

# HUST look: red in place of the blue accent and its tints (applied by save()), gold rule on the closing slide
HUST_RED = "C51A2A"
HUST_GOLD = "F6C66B"
HUST_SWAP = {ACCENT: HUST_RED, ACCENT_TINT: "FCEDEE", TAKE_FILL: "F9E0E2", HEADER_FILL: "F4E6E7"}

_HERE = os.path.dirname(os.path.abspath(__file__))


def find_template():
    """template/lab_template.pptx of the project (searched upwards from the cwd) if there is one,
    otherwise the copy shipped with the skill (assets/lab_template.pptx)."""
    for start in (os.getcwd(),):
        d = start
        for _ in range(8):
            for name in ("template", "templates"):
                p = os.path.join(d, name, "lab_template.pptx")
                if os.path.exists(p):
                    return p
            d = os.path.dirname(d)
    p = os.path.join(_HERE, "..", "assets", "lab_template.pptx")
    if os.path.exists(p):
        return os.path.normpath(p)
    raise FileNotFoundError("lab_template.pptx not found; pass its path to open_deck()")


def open_deck(template=None):
    """Open the template and delete its sample slides (keeps master, theme and logo).
    template: None or "aira" (lab template), "hust", or the path of a .pptx."""
    if template == "hust":
        template = os.path.normpath(os.path.join(_HERE, "..", "assets", "hust_template.pptx"))
    prs = Presentation(find_template() if template in (None, "aira") else template)
    ids = prs.slides._sldIdLst
    for sld in list(ids):
        prs.part.drop_rel(sld.rId)
        ids.remove(sld)
    return prs


def _blank(prs):
    return _layout(prs, "Blank")


def _layout(prs, name):
    return next(l for l in prs.slide_layouts if l.name == name)


def _is_hust(prs):
    return any(l.name == "HUST Cover" for l in prs.slide_layouts)


def _rgb(hexs):
    return RGBColor.from_string(hexs)


def text(slide, x, y, w, h, content, size=12, bold=False, color=BODY, align="l", anchor="t",
         line=1.15, spc=None, name=None, italic=False):
    """Text box with zero insets (as in the template). content: str or list of str (paragraphs)."""
    tb = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "ctr": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    paras = [content] if isinstance(content, str) else list(content)
    for i, t in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "ctr": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.line_spacing = line
        r = p.add_run()
        r.text = t
        f = r.font
        f.name, f.size, f.bold, f.italic = FONT, Pt(size), bold, italic
        f.color.rgb = _rgb(color)
        if spc:
            r._r.get_or_add_rPr().set("spc", str(spc))
    return tb


def _rounded(slide, x, y, w, h, fill, adj=0.05, name=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Pt(x), Pt(y), Pt(w), Pt(h))
    s.adjustments[0] = adj
    s.fill.solid()
    s.fill.fore_color.rgb = _rgb(fill)
    s.line.fill.background()
    s.shadow.inherit = False
    if name:
        s.name = name
    return s


# --- slide frames --------------------------------------------------------------------------

def title_slide(prs, tag, title, authors, affiliation, ref="", presenter=""):
    """tag: small caps line in accent colour, e.g. 'BÁO CÁO SEMINAR · 2026'. title may hold \\n."""
    if _is_hust(prs):
        # text stays in the left 2/3: logo on top, campus drawing top right, ribbon bottom right
        s = prs.slides.add_slide(_layout(prs, "HUST Cover"))
        text(s, MARGIN, 112, 620, 22, tag, 13, True, MUTED, spc=200, name="Eyebrow")
        text(s, MARGIN, 142, 620, 122, title.split("\n"), 34, True, HUST_RED, line=1.0, name="Title")
        text(s, MARGIN, 276, 600, 60, [authors, affiliation], 16, False, BODY, name="Authors")
        if ref:
            text(s, MARGIN, 342, 420, 22, ref, 13, False, MUTED, name="Reference")
        if presenter:
            text(s, MARGIN, 368, 420, 22, presenter, 13, False, MUTED, name="Presenter")
        return s
    s = prs.slides.add_slide(_blank(prs))
    text(s, MARGIN, 104, CONTENT_W, 25, tag, 13, True, ACCENT, spc=200, name="Eyebrow")
    text(s, MARGIN, 140, CONTENT_W, 122, title.split("\n"), 40, True, INK, line=1.0, name="Title")
    text(s, MARGIN, 284, CONTENT_W, 68, [authors, affiliation], 16, False, BODY, name="Authors")
    if ref:
        text(s, MARGIN, 371, CONTENT_W, 25, ref, 14, False, MUTED, name="Reference")
    if presenter:
        text(s, MARGIN, 403, CONTENT_W, 25, presenter, 14, False, MUTED, name="Presenter")
    return s


def content_slide(prs, eyebrow, title, footer):
    """Standard frame: eyebrow (section tag), conclusion-style title, footer with source, page number."""
    s = prs.slides.add_slide(_blank(prs))
    n = len(prs.slides)
    text(s, MARGIN, 40, HEAD_W, 22, eyebrow.upper(), 11, True, ACCENT, spc=200, name="Eyebrow")
    hust = _is_hust(prs)
    text(s, MARGIN, 63, HEAD_W, 50, title, TITLE_SIZE, True, HUST_RED if hust else INK, anchor="ctr", line=1.0,
         name="Title")
    # HUST: white text inside the red bar, right of the university logo (the bar starts at y = 496 pt)
    x, y, w, c = (282, 508, 546, "FFFFFF") if hust else (MARGIN, 500, 684, MUTED)
    text(s, x, y, w, 22, footer, 10, False, c, name="Footer")
    text(s, 834, y, 72, 22, str(n), 10, False, c, align="r", name="Slide number")
    return s


# --- content blocks ------------------------------------------------------------------------

def bullets(slide, items, x=MARGIN, y=TOP, w=CONTENT_W, h=None, size=12, gap=8):
    """At most 5 items, each under 12 words (enforced by check_deck.py). A leading '**a** rest'
    colours the first part in the accent colour."""
    h = h or BOTTOM - y
    tb = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    tb.name = "Bullets"
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.15
        p.space_after = Pt(gap)
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(int(Pt(18)))); pPr.set("indent", str(-int(Pt(18))))
        bc = etree.SubElement(pPr, qn("a:buClr")); etree.SubElement(bc, qn("a:srgbClr")).set("val", ACCENT)
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", FONT)
        etree.SubElement(pPr, qn("a:buChar")).set("char", "•")
        m = re.match(r"\*\*(.+?)\*\*\s*(.*)", it)
        parts = [(m.group(1) + " ", True, ACCENT), (m.group(2), False, BODY)] if m else [(it, False, BODY)]
        for t, b, c in parts:
            r = p.add_run(); r.text = t
            r.font.name, r.font.size, r.font.bold = FONT, Pt(size), b
            r.font.color.rgb = _rgb(c)
    return tb


def cards(slide, items, y=TOP, h=184, size_head=14, size_body=12):
    """2-3 side by side cards: items = [(heading, body), ...]."""
    n = len(items)
    gap = 21
    w = (CONTENT_W - gap * (n - 1)) / n
    for i, (head, body) in enumerate(items):
        x = MARGIN + i * (w + gap)
        _rounded(slide, x, y, w, h, CARD, 0.047, name=f"Card {i+1}")
        text(slide, x + 22, y + 18, w - 44, 22, head, size_head, True, INK, name=f"Card {i+1} head")
        text(slide, x + 22, y + 46, w - 44, h - 58, body, size_body, False, BODY, line=1.2, name=f"Card {i+1} body")


def takeaway(slide, content, y=TAKE_Y, h=TAKE_H, size=15, label=None, x=MARGIN, w=CONTENT_W):
    """Boxed conclusion of the slide (tinted box): the one sentence the audience should remember.
    Default: one line under a FIG_WIDE figure; pass x/w (e.g. TEXT_RIGHT) to box it beside a figure."""
    _rounded(slide, x, y, w, h, TAKE_FILL, 0.077 if w > 500 else 0.05, name="Key message")
    pad = 22 if w > 500 else 16
    if label:
        text(slide, x + pad, y + 12, w - 2 * pad, 20, label.upper(), 11, True, ACCENT, spc=150)
    text(slide, x + pad, y + (32 if label else 8), w - 2 * pad, h - (40 if label else 16),
         content, size, True, INK, anchor="ctr", line=1.15, name="Key message text")


def table(slide, rows, x=MARGIN, y=TOP, w=CONTENT_W, col_w=None, size=12, row_h=28, highlight_row=None,
          align_numbers=True):
    """rows[0] is the header. highlight_row: index of the row to tint and set in the accent colour
    (use for 'ours'/best). Units belong in the header, e.g. 'MDE (cm) ↓'."""
    nr, nc = len(rows), len(rows[0])
    gf = slide.shapes.add_table(nr, nc, Pt(x), Pt(y), Pt(w), Pt(row_h * nr))
    gf.name = "Table"
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    for a in ("bandRow", "firstRow"):
        tblPr.set(a, "0" if a == "bandRow" else "1")
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is not None:
        sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"   # "No Style, No Grid": we draw our own rules
    col_w = col_w or [1] * nc
    tot = float(sum(col_w))
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Pt(w * cw / tot)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Pt(row_h)
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.margin_top = c.margin_bottom = Emu(36576)
            fill = HEADER_FILL if i == 0 else (ACCENT_TINT if i == highlight_row else None)
            if fill:
                c.fill.solid(); c.fill.fore_color.rgb = _rgb(fill)
            else:
                c.fill.background()
            p = c.text_frame.paragraphs[0]
            is_num = align_numbers and j > 0 and re.fullmatch(r"[\s\d.,±+\-−%×/()↑↓]+", str(val) or "x")
            p.alignment = PP_ALIGN.RIGHT if is_num else PP_ALIGN.LEFT
            r = p.add_run(); r.text = str(val)
            r.font.name, r.font.size = FONT, Pt(size)
            r.font.bold = i == 0 or i == highlight_row
            r.font.color.rgb = _rgb(ACCENT if i == highlight_row else INK)
            tcPr = c._tc.get_or_add_tcPr()
            for tag in ("a:lnL", "a:lnR", "a:lnT"):
                ln = etree.SubElement(tcPr, qn(tag)); ln.set("w", "0"); etree.SubElement(ln, qn("a:noFill"))
            ln = etree.SubElement(tcPr, qn("a:lnB")); ln.set("w", "9525")
            etree.SubElement(etree.SubElement(ln, qn("a:solidFill")), qn("a:srgbClr")).set("val", RULE)
            # schema order inside tcPr: borders first, then fill
            fills = [e for e in tcPr if e.tag in (qn("a:solidFill"), qn("a:noFill"))]
            for e in fills:
                tcPr.remove(e); tcPr.append(e)
    return gf


def figure(slide, path, caption, alt, x=MARGIN, y=TOP, w=CONTENT_W, h=300, size=11):
    """Picture scaled to fit (w, h) without distortion, centred in its box, caption below it.
    caption: 'Hình N. what it shows (unit, condition). Nguồn: ...'.  alt: screen-reader description."""
    from PIL import Image
    iw, ih = Image.open(path).size
    k = min(w / iw, h / ih)
    pw, ph = iw * k, ih * k
    pic = slide.shapes.add_picture(path, Pt(x + (w - pw) / 2), Pt(y), Pt(pw), Pt(ph))
    pic.name = "Figure"
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    text(slide, x, y + ph + 8, w, 40, caption, size, False, MUTED, name="Caption")
    return pic


# Named plot colours: a caption or the speaker can say "đường xanh dương", "ô vuông cam".
# Plots keep the colours of the paper's own figures (e.g. DPNN blue, FEM orange), whatever the slide
# accent colour is: the audience should see the same colour for the same method on slide and in paper.
PLOT_COLORS = {"xanh dương": "#0050B0", "cam": "#D35400", "xanh lá": "#2CA02C", "đỏ": "#D62728",
               "tím": "#7B3294", "đen": "#1B1F24", "xám": "#A0A4AB"}


def plot_figure(w, h):
    """A matplotlib figure exactly w x h pt, so it is placed 1:1 by figure(..., w=w, h=h) and 12 pt text
    stays 12 pt on the slide. Draw the plot from the data (not a shrunken paper figure); add axes with
    plot_axes(). Save with fig.savefig(path, dpi=300, facecolor="white") (no bbox_inches="tight")."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": FONT, "font.size": 11, "axes.labelsize": 12, "xtick.labelsize": 11,
        "ytick.labelsize": 11, "legend.fontsize": 11, "text.color": "#" + BODY,
        "axes.labelcolor": "#" + BODY, "xtick.color": "#" + BODY, "ytick.color": "#" + BODY,
        "axes.edgecolor": "#9A9FA8", "axes.linewidth": 0.8, "lines.linewidth": 1.6, "lines.markersize": 5,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "both",
        "grid.color": "#" + RULE, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "mathtext.fontset": "custom", "mathtext.rm": FONT, "mathtext.it": FONT + ":italic"})
    return plt.figure(figsize=(w / 72, h / 72), dpi=300)


def plot_axes(fig, x, y, w, h):
    """Axes box in pt measured from the top-left corner of a plot_figure()."""
    W, H = fig.get_size_inches() * 72
    return fig.add_axes([x / W, 1 - (y + h) / H, w / W, h / H])


def crop_pdf(pdf, page, box, out, dpi=300):
    """Cut ONE panel out of a figure PDF (paper or reference) when it cannot be redrawn from data.
    box = (left, top, right, bottom) as fractions of the page. Needs pdftoppm (poppler)."""
    import subprocess
    import tempfile
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page), "-png", pdf,
                        os.path.join(d, "p")], check=True)
        im = Image.open(os.path.join(d, sorted(os.listdir(d))[0]))
        W, H = im.size
        l, t, r, b = box
        im.crop((round(l * W), round(t * H), round(r * W), round(b * H))).save(out)
    return out


_NS = dict(a="http://schemas.openxmlformats.org/drawingml/2006/main",
           p="http://schemas.openxmlformats.org/presentationml/2006/main",
           m="http://schemas.openxmlformats.org/officeDocument/2006/math",
           mc="http://schemas.openxmlformats.org/markup-compatibility/2006",
           a14="http://schemas.microsoft.com/office/drawing/2010/main",
           w="http://schemas.openxmlformats.org/wordprocessingml/2006/main")


def _pandoc():
    import shutil
    exe = shutil.which("pandoc")
    if not exe:
        try:
            import pypandoc
            exe = pypandoc.get_pandoc_path()
        except Exception:
            raise RuntimeError("equation(): needs pandoc (apt install pandoc, or pip install pypandoc_binary)")
    return exe


def latex_to_omml(latex, display=True, size=24, color=INK):
    r"""LaTeX -> Office Math (OMML) element for a PowerPoint text box, via pandoc (LaTeX -> docx math).
    Runs get Cambria Math, italic unless upright (\mathrm, digits), at `size` pt."""
    import subprocess, tempfile, zipfile
    with tempfile.TemporaryDirectory() as d:
        md, dx = os.path.join(d, "e.md"), os.path.join(d, "e.docx")
        open(md, "w", encoding="utf-8").write(("$$%s$$" if display else "$%s$") % latex)
        subprocess.run([_pandoc(), md, "-o", dx], check=True)
        doc = etree.fromstring(zipfile.ZipFile(dx).read("word/document.xml"))
    tag = "oMathPara" if display else "oMath"
    om = doc.find(".//{%s}%s" % (_NS["m"], tag))
    if om is None:
        raise ValueError("pandoc could not read the formula: " + latex)
    for e in list(om.iter()):                      # Word run properties are not valid in PowerPoint
        if e.tag.startswith("{%s}" % _NS["w"]):
            e.getparent().remove(e)
    for r in om.iter("{%s}r" % _NS["m"]):
        sty = r.find("{%s}rPr/{%s}sty" % (_NS["m"], _NS["m"]))
        st = sty.get("{%s}val" % _NS["m"]) if sty is not None else "i"
        t = r.find("{%s}t" % _NS["m"])
        upright = st in ("p", "b") or (t is not None and re.fullmatch(r"[\d.,+\-−=()\[\] ]*", t.text or ""))
        rpr = etree.Element("{%s}rPr" % _NS["a"], lang="en-US", sz=str(int(size * 100)),
                            i="0" if upright else "1", b="1" if st in ("b", "bi") else "0")
        fill = etree.SubElement(rpr, "{%s}solidFill" % _NS["a"])
        etree.SubElement(fill, "{%s}srgbClr" % _NS["a"], val=color)
        etree.SubElement(rpr, "{%s}latin" % _NS["a"], typeface="Cambria Math")
        etree.SubElement(rpr, "{%s}cs" % _NS["a"], typeface="Cambria Math")
        r.insert(1 if r.find("{%s}rPr" % _NS["m"]) is not None else 0, rpr)
    om = etree.fromstring(etree.tostring(om))      # detach from the Word document ...
    etree.cleanup_namespaces(om)                    # ... and drop its unused namespace declarations
    return om


def _mathtext_png(lines, path, size, width_pt):
    """Picture of text/maths lines (Arial words, STIX maths): the fallback shown by viewers that
    cannot render Office Math (LibreOffice, previews)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fix = lambda t: re.sub(r"\\boldsymbol\{([^}]*)\}", r"\\mathbf{\1}", t).replace(r"\dfrac", r"\frac")
    with matplotlib.rc_context({"font.family": FONT, "mathtext.fontset": "stix"}):
        fig = plt.figure(figsize=(width_pt / 72, max(1, len(lines)) * size * 1.9 / 72), dpi=300)
        for i, t in enumerate(lines):
            fig.text(0, 1 - (i + 0.5) / len(lines), fix(t), fontsize=size, color="#" + BODY, va="center")
        fig.savefig(path, dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.02)
        plt.close(fig)


def _alternate(slide, sp, pic):
    """Wrap an Office Math text box (shown by PowerPoint) and its picture fallback in
    mc:AlternateContent, the way PowerPoint itself stores equations."""
    ac = etree.Element("{%s}AlternateContent" % _NS["mc"], nsmap={"mc": _NS["mc"]})
    ch = etree.SubElement(ac, "{%s}Choice" % _NS["mc"], nsmap={"a14": _NS["a14"]}, Requires="a14")
    fb = etree.SubElement(ac, "{%s}Fallback" % _NS["mc"])
    sp._element.addprevious(ac)
    ch.append(sp._element)
    fb.append(pic._element)
    return ac


def _math_box(slide, paras, x, y, w, h, size, align, name, fallback_png):
    """paras: list of paragraphs, each a list of ('t', text) or ('m', latex) pieces (inline maths) or
    one ('M', latex) piece (display maths). Returns the AlternateContent element."""
    tb = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for k, pieces in enumerate(paras):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "ctr": PP_ALIGN.CENTER}[align]
        p.line_spacing = 1.3
        for kind, val in pieces:
            if kind == "t":
                r = p.add_run(); r.text = val
                r.font.name, r.font.size = FONT, Pt(size)
                r.font.color.rgb = _rgb(BODY)
            else:
                m = etree.SubElement(p._p, "{%s}m" % _NS["a14"], nsmap={"a14": _NS["a14"]})
                m.append(latex_to_omml(val, display=(kind == "M"), size=size,
                                       color=INK if kind == "M" else BODY))
    lines = ["".join(v if k == "t" else f"${v}$" for k, v in pieces) for pieces in paras]
    _mathtext_png(lines, fallback_png, size, w)
    from PIL import Image
    iw, ih = Image.open(fallback_png).size
    kk = min(72 / 300, w / iw, h / ih)               # true size; shrink only if it does not fit
    pic = slide.shapes.add_picture(fallback_png, Pt(x + (w - iw * kk) / 2 if align == "ctr" else x), Pt(y),
                                   Pt(iw * kk), Pt(ih * kk))
    pic.name = name + " (fallback)"
    pic._element.nvPicPr.cNvPr.set("descr", " / ".join(lines))
    return _alternate(slide, tb, pic)


def equation(slide, latex, path, x=MARGIN, y=TOP, w=CONTENT_W, h=60, size=17):
    """ONE key formula, centred, as an EDITABLE PowerPoint equation (Office Math, made from LaTeX by
    pandoc); `path` is the PNG fallback for viewers without Office Math. Copy the LaTeX from the paper.
    Define every symbol right below it with math_text(). size <= EQ_MAX (below the 30 pt title)."""
    assert size <= EQ_MAX, f"equation size {size} pt: keep it at most {EQ_MAX} pt, below the title"
    return _math_box(slide, [[("M", latex)]], x, y, w, h, size, "ctr", "Equation", path)


def math_text(slide, lines, path, x=MARGIN, y=TOP, w=CONTENT_W, h=160, size=12):
    r"""Editable lines of text with inline maths, e.g. symbol definitions:
    lines = [r"$W_{\mathrm{ext}}$: công ngoại lực; $U_{\mathrm{int}}$: năng lượng biến dạng", ...]."""
    paras = []
    for ln in lines:
        parts = re.split(r"(\$[^$]+\$)", ln)
        paras.append([("m", q[1:-1]) if q.startswith("$") else ("t", q) for q in parts if q])
    return _math_box(slide, paras, x, y, w, h, size, "l", "Equation", path)


def video(slide, path, poster, caption, alt, x=MARGIN, y=TOP, w=CONTENT_W, h=300, size=11):
    """Embed an existing result video (mp4) with a poster frame (a PNG, e.g. its first frame, taken
    from the result folder or extracted with ffmpeg). Plays when presenting; the poster is what a
    PDF export or print shows. caption: 'Video N. what it shows. Nguồn: path'."""
    from PIL import Image
    iw, ih = Image.open(poster).size
    k = min(w / iw, h / ih)
    pw, ph = iw * k, ih * k
    mime = "video/mp4" if path.lower().endswith(".mp4") else "video/unknown"
    mv = slide.shapes.add_movie(path, Pt(x + (w - pw) / 2), Pt(y), Pt(pw), Pt(ph),
                                poster_frame_image=poster, mime_type=mime)
    mv.name = "Video"
    mv._element.nvPicPr.cNvPr.set("descr", alt)
    text(slide, x, y + ph + 8, w, 40, caption, size, False, MUTED, name="Caption")
    return mv


def thanks_slide(prs, message="Cảm ơn đã lắng nghe!", sub="Câu hỏi và thảo luận",
                 contact=""):
    """Closing slide (always the last slide): a large centred thank-you line, an accent rule and a
    small line for questions; contact (e-mail, lab website) only if the user gives it."""
    hust = _is_hust(prs)
    s = prs.slides.add_slide(_layout(prs, "HUST Closing") if hust else _blank(prs))
    ink, body, muted = ("FFFFFF",) * 3 if hust else (INK, BODY, MUTED)
    text(s, MARGIN, 190, CONTENT_W, 60, message, 40, True, ink, align="ctr", anchor="ctr", name="Title")
    rule = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(SLIDE_W / 2 - 40), Pt(268), Pt(80), Pt(3))
    rule.fill.solid(); rule.fill.fore_color.rgb = _rgb(HUST_GOLD if hust else ACCENT); rule.line.fill.background()
    rule.shadow.inherit = False; rule.name = "Accent rule"
    text(s, MARGIN, 290, CONTENT_W, 30, sub, 20, False, body, align="ctr", name="Subtitle")
    if contact:
        text(s, MARGIN, 330, CONTENT_W, 24, contact, 14, False, muted, align="ctr", name="Contact")
    return s


def big_number(slide, value, label, x, y, w=250, size=26):
    """A headline number in the accent colour with its unit/label underneath."""
    text(slide, x, y, w, size * 1.2, value, size, True, ACCENT, name="Big number")
    text(slide, x, y + size * 1.25, w, 50, label, 12, False, BODY, name="Big number label")


def notes(slide, content):
    """Speaker notes (what to say; the slide itself stays sparse)."""
    ns = slide.notes_slide
    tf = ns.notes_text_frame
    if tf is None:
        # the template's notes master has no body placeholder, so add one to this notes page
        sp = parse_xml(
            '<p:sp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            '<p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/>'
            '<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>')
        ns.shapes._spTree.append(sp)
        tf = ns.notes_text_frame
    tf.text = content


def save(prs, path):
    if _is_hust(prs):
        for s in prs.slides:
            for e in s._element.iter(qn("a:srgbClr")):
                e.set("val", HUST_SWAP.get(e.get("val").upper(), e.get("val")))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    prs.save(path)
    return path
