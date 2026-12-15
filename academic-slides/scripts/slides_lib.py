"""Building blocks that reproduce the design of template/lab_template.pptx.

The template is a finished example deck, not an empty Office template: every slide sits on the
"Blank" layout and is built from plain text boxes and rounded rectangles in one fixed style
(Arial, one cool accent colour, thin grey rules, no filled boxes).  These helpers copy that style so new decks look
like the group's own slides.  All geometry is in points on a 960 x 540 pt slide.

    from slides_lib import *
    prs = open_deck()                      # template with its sample slides removed
    title_slide(prs, tag=..., title=..., authors=..., affiliation=..., ref=..., presenter=...)
    s = content_slide(prs, "", "Một câu kết luận", "Nguồn · ghi chú")   # section tag optional
    bullets(s, ["...", "..."]);  cards(s, [(head, body), ...]);  takeaway(s, "...")  # sparingly
    table(s, rows);  figure(s, "fig.png", caption="Hình 1 ...", alt="mô tả")
    video(s, "result.mp4", poster="frame.png", caption="Video 1 ...", alt="mô tả")
    thanks_slide(prs)                      # closing slide, always last
    save(prs, "slides/2026-01-01_ten.pptx")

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
INK = "1B2430"        # titles, strong text (cool near-black)
BODY = "3E4856"       # body text
MUTED = "6B7685"      # footer, captions, section tag
ACCENT = "1F5A96"     # the single accent colour: sea blue (bullets, key numbers, highlighted row)
ACCENT_TINT = "EAF1F8"  # highlighted table row
CARD = "F3F5F8"       # light panel (rarely needed)
HEADER_FILL = "E8EDF2"  # table header
RULE = "D3DAE2"       # thin rules (under titles, tables, column tops)
PALETTE = {INK, BODY, MUTED, ACCENT, ACCENT_TINT, CARD, HEADER_FILL, RULE, "FFFFFF"}

SLIDE_W, SLIDE_H = 960, 540
MARGIN = 54
CONTENT_W = SLIDE_W - 2 * MARGIN      # 852
TOP = 140                              # content starts here, below the title block
BOTTOM = 490                           # content must end above the footer (y = 500)
LOGO_LEFT = 808                        # the two logos occupy x > 820 pt, y < 80 pt (slide master)
HEAD_W = LOGO_LEFT - MARGIN            # width of eyebrow and title, so they never run under the logos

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
    """Open the template and delete its sample slides (keeps master, theme and logo)."""
    prs = Presentation(template or find_template())
    ids = prs.slides._sldIdLst
    for sld in list(ids):
        prs.part.drop_rel(sld.rId)
        ids.remove(sld)
    return prs


def _blank(prs):
    return next(l for l in prs.slide_layouts if l.name == "Blank")


def _rgb(hexs):
    return RGBColor.from_string(hexs)


def text(slide, x, y, w, h, content, size=16, bold=False, color=BODY, align="l", anchor="t",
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


def _bar(slide, x, y, w, h, fill, name):
    """Plain rectangle used as a rule or bar (no outline, no shadow)."""
    r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(x), Pt(y), Pt(w), Pt(h))
    r.fill.solid(); r.fill.fore_color.rgb = _rgb(fill); r.line.fill.background()
    r.shadow.inherit = False; r.name = name
    return r


# --- slide frames --------------------------------------------------------------------------

def title_slide(prs, tag, title, authors, affiliation, ref="", presenter=""):
    """tag: meeting and date as the user wrote them, e.g. 'Họp nhóm AiRA · 15/12/2026'.
    title may hold \\n. presenter: 'Tên · đơn vị' (ask the user; '[Tên người trình bày]' if unknown)."""
    s = prs.slides.add_slide(_blank(prs))
    text(s, MARGIN, 104, CONTENT_W, 25, tag, 14, False, MUTED, name="Eyebrow")
    text(s, MARGIN, 140, CONTENT_W, 122, title.split("\n"), 38, True, INK, line=1.0, name="Title")
    _bar(s, MARGIN, 270, 56, 2.5, ACCENT, "Title rule")
    text(s, MARGIN, 288, CONTENT_W, 68, [authors, affiliation], 16, False, BODY, name="Authors")
    if ref:
        text(s, MARGIN, 371, CONTENT_W, 25, ref, 14, False, MUTED, name="Reference")
    if presenter:
        text(s, MARGIN, 403, CONTENT_W, 25, presenter, 16, True, INK, name="Presenter")
    return s


def content_slide(prs, eyebrow, title, footer):
    """Standard frame: optional section tag (plain small text, no numbering; pass "" for none),
    conclusion-style title, a thin rule under it, footer with source, page number."""
    s = prs.slides.add_slide(_blank(prs))
    n = len(prs.slides)
    if eyebrow:
        text(s, MARGIN, 38, HEAD_W, 20, eyebrow, 13, False, MUTED, name="Eyebrow")
    text(s, MARGIN, 61, HEAD_W, 54, title, 34, True, INK, anchor="ctr", line=1.0, name="Title")
    _bar(s, MARGIN, 119, CONTENT_W, 0.75, RULE, "Title rule")
    text(s, MARGIN, 500, 684, 22, footer, 11, False, MUTED, name="Footer")
    text(s, 834, 500, 72, 22, str(n), 11, False, MUTED, align="r", name="Slide number")
    return s


# --- content blocks ------------------------------------------------------------------------

def bullets(slide, items, x=MARGIN, y=TOP, w=CONTENT_W, h=None, size=20, gap=10):
    """At most 5 items, each under 12 words (enforced by check_deck.py). A leading '**a** rest'
    sets the first part in bold; use it rarely (a 'Head: text' pattern on every bullet looks templated)."""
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
        parts = [(m.group(1) + " ", True, INK), (m.group(2), False, BODY)] if m else [(it, False, BODY)]
        for t, b, c in parts:
            r = p.add_run(); r.text = t
            r.font.name, r.font.size, r.font.bold = FONT, Pt(size), b
            r.font.color.rgb = _rgb(c)
    return tb


def cards(slide, items, y=TOP + 16, h=184, size_head=18, size_body=16):
    """2-3 text columns side by side: items = [(heading, body), ...]. Plain columns under a thin
    accent rule (no filled, rounded boxes). Use for genuinely parallel points, not on every slide."""
    n = len(items)
    gap = 36
    w = (CONTENT_W - gap * (n - 1)) / n
    for i, (head, body) in enumerate(items):
        x = MARGIN + i * (w + gap)
        _bar(slide, x, y, w, 1.5, ACCENT, f"Card {i+1} rule")
        text(slide, x, y + 14, w, 43, head, size_head, True, INK, name=f"Card {i+1} head")
        text(slide, x, y + 60, w, h - 60, body, size_body, False, BODY, line=1.2, name=f"Card {i+1} body")


def takeaway(slide, content, y=349, h=112, size=20, label=None):
    """The one sentence to remember: bold text beside a thin accent bar, no filled box.
    Use on 2-3 slides of a deck at most (results, conclusion), not on every slide."""
    _bar(slide, MARGIN, y, 3, h, ACCENT, "Key message")
    if label:
        text(slide, MARGIN + 20, y, CONTENT_W - 20, 20, label, 12, False, MUTED)
    text(slide, MARGIN + 20, y + (20 if label else 0), CONTENT_W - 20, h - (20 if label else 0),
         content, size, True, INK, anchor="ctr", line=1.15, name="Key message text")


def table(slide, rows, x=MARGIN, y=TOP, w=CONTENT_W, col_w=None, size=14, row_h=32, highlight_row=None,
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


def figure(slide, path, caption, alt, x=MARGIN, y=TOP, w=CONTENT_W, h=300, size=12):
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


# Named plot colours: a caption or the speaker can say "đường xanh dương", "ô vuông xám".
# Cool hues first; red only to flag a problem. One hue per meaning (never two shades of blue).
PLOT_COLORS = {"xanh dương": "#1F5A96", "xanh ngọc": "#2A9D8F", "tím": "#6A4C93", "xám": "#8A94A3",
               "đen": "#1B2430", "đỏ": "#C0392B"}


def plot_figure(w, h):
    """A matplotlib figure exactly w x h pt, so it is placed 1:1 by figure(..., w=w, h=h) and 14 pt text
    stays 14 pt on the slide. Draw the plot from the data (not a shrunken paper figure); add axes with
    plot_axes(). Save with fig.savefig(path, dpi=300, facecolor="white") (no bbox_inches="tight")."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": FONT, "font.size": 13, "axes.labelsize": 14, "xtick.labelsize": 13,
        "ytick.labelsize": 13, "legend.fontsize": 13, "text.color": "#" + BODY,
        "axes.labelcolor": "#" + BODY, "xtick.color": "#" + BODY, "ytick.color": "#" + BODY,
        "axes.edgecolor": "#9A9FA8", "axes.linewidth": 0.8, "lines.linewidth": 2.0, "lines.markersize": 7,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "y",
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


def equation(slide, latex, path, x=MARGIN, y=TOP, w=CONTENT_W, h=90, size=26):
    """Render a formula with matplotlib mathtext (no LaTeX install needed) and place it centred.
    Keep to ONE key formula per slide; define every symbol in the caption or next to it."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(8, 1.2))
    fig.text(0.5, 0.5, f"${latex}$", fontsize=size, ha="center", va="center", color="#" + INK)
    fig.savefig(path, dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    from PIL import Image
    iw, ih = Image.open(path).size
    k = min(w / iw, h / ih)
    pic = slide.shapes.add_picture(path, Pt(x + (w - iw * k) / 2), Pt(y), Pt(iw * k), Pt(ih * k))
    pic.name = "Equation"
    pic._element.nvPicPr.cNvPr.set("descr", f"Công thức: {latex}")
    return pic


def video(slide, path, poster, caption, alt, x=MARGIN, y=TOP, w=CONTENT_W, h=300, size=12):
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


def thanks_slide(prs, message="Cảm ơn thầy cô và các bạn đã lắng nghe!", sub="Câu hỏi và thảo luận",
                 contact=""):
    """Closing slide (always the last slide): a large centred thank-you line, an accent rule and a
    small line for questions; contact (e-mail, lab website) only if the user gives it."""
    s = prs.slides.add_slide(_blank(prs))
    text(s, MARGIN, 190, CONTENT_W, 60, message, 40, True, INK, align="ctr", anchor="ctr", name="Title")
    _bar(s, SLIDE_W / 2 - 28, 268, 56, 2.5, ACCENT, "Accent rule")
    text(s, MARGIN, 290, CONTENT_W, 30, sub, 20, False, BODY, align="ctr", name="Subtitle")
    if contact:
        text(s, MARGIN, 330, CONTENT_W, 24, contact, 14, False, MUTED, align="ctr", name="Contact")
    return s


def big_number(slide, value, label, x, y, w=250, size=54):
    """A headline number in the accent colour with its unit/label underneath."""
    text(slide, x, y, w, size * 1.2, value, size, True, ACCENT, name="Big number")
    text(slide, x, y + size * 1.25, w, 50, label, 14, False, BODY, name="Big number label")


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
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    prs.save(path)
    return path
