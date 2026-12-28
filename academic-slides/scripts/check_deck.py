#!/usr/bin/env python3
"""Check a deck against the academic-slides rules.  Usage: check_deck.py deck.pptx

Prints one line per problem and a summary; exit code 1 if anything must be fixed.
Hard rules (ERROR): Blank layout only, Arial only, colours from the palette, no animation or
transition, <= 5 bullets of < 12 words, every picture has alt text and a caption, a footer
with the source on every content slide.  Soft checks (WARN): crowded slides, long titles,
text boxes running past the footer line, shapes off the slide, eyebrow/title running under the
logos in the top-right corner, last slide not a thank-you slide, a figure that fills most of the
slide or is much larger/smaller than the other figures, a figure slide with no words besides the
caption.
Text fit: every text box is wrapped with the real Arial metrics (found with fc-match; skipped
with a note if Arial is missing). A title that needs more lines than its box holds is an ERROR
(shorten the sentence); any other box whose text runs past its height is a WARN.
"""
import os
import re
import shutil
import sys

from pptx import Presentation
from pptx.util import Pt

PALETTE = {"1B1F24", "4A505C", "6B717C", "1F5A96", "EAF1F8", "D3E2F1", "F3F5F8", "E8EDF2", "D3DAE2", "FFFFFF"}
MAX_WORDS_SLIDE = 90
MAX_TITLE_WORDS = 16
CAPTION_RE = re.compile(r"^(Hình|Figure|Fig\.|Bảng|Table|Phương trình|Equation)\s*\d*", re.I)


def words(t):
    return len(re.findall(r"\S+", t))


_FONTS = {}


def _font(bold, size):
    """Arial (bold) at `size` pt via PIL, or None when Arial is not installed."""
    key = (bold, size)
    if key not in _FONTS:
        try:
            import subprocess
            from PIL import ImageFont
            path = subprocess.run(["fc-match", "-f", "%{file}", "Arial:bold" if bold else "Arial"],
                                  capture_output=True, text=True).stdout.strip()
            _FONTS[key] = ImageFont.truetype(path, int(size * 10)) if "rial" in path else None
        except Exception:
            _FONTS[key] = None
    return _FONTS[key]


def text_height(tf, width_pt):
    """Height (pt) the text frame needs at its width, wrapping words with Arial metrics; None if
    Arial is not available. Uses each paragraph's first run for size/bold and its line spacing."""
    total = 0.0
    for p in tf.paragraphs:
        runs = [r for r in p.runs if r.text]
        if not runs:
            continue
        size = runs[0].font.size.pt if runs[0].font.size else 18
        f = _font(bool(runs[0].font.bold), size)
        if f is None:
            return None
        indent = 18 if p._p.pPr is not None and p._p.pPr.get("marL") else 0
        lines, cur = 1, ""
        for w in "".join(r.text for r in runs).split():
            trial = (cur + " " + w).strip()
            if f.getlength(trial) / 10 > width_pt - indent and cur:
                lines += 1
                cur = w
            else:
                cur = trial
        ls = p.line_spacing if isinstance(p.line_spacing, float) else 1.0
        after = p.space_after.pt if p.space_after is not None else 0
        total += lines * size * 1.17 * ls + after
    return total


def deliver(path):
    """Copy a finished deck into <project>/final/slides/, a folder that holds results only. The project is
    the parent of a slides/ folder, else the folder of the file. A project that already has slides_pdf/
    keeps using it."""
    src = os.path.dirname(os.path.abspath(path))
    root = os.path.dirname(src) if os.path.basename(src) == "slides" else src
    out = os.path.join(root, "final", "slides")
    if os.path.isdir(os.path.join(root, "slides_pdf")):
        out = os.path.join(root, "slides_pdf")
    os.makedirs(out, exist_ok=True)
    print("result copied to " + shutil.copy2(path, out))


def main(path):
    prs = Presentation(path)
    errors, warns = [], []
    W, H = prs.slide_width, prs.slide_height

    # HUST template (open_deck("hust")): its own three layouts and red instead of blue
    hust = any(l.name == "HUST Cover" for l in prs.slide_layouts)
    layouts = ("Blank", "HUST Cover", "HUST Closing") if hust else ("Blank",)
    palette = PALETTE | ({"C51A2A", "FCEDEE", "F9E0E2", "F4E6E7", "F6C66B"} if hust else set())
    fig_h = []
    for n, s in enumerate(prs.slides, 1):
        def err(m): errors.append(f"slide {n}: {m}")
        def warn(m): warns.append(f"slide {n}: {m}")

        if s.slide_layout.name not in layouts:
            err(f"layout '{s.slide_layout.name}' (template slides use Blank)")
        xml = s._element.xml
        if "<p:timing" in xml or "<p:transition" in xml:
            err("has animation/transition (not allowed unless requested)")
        for f in set(re.findall(r'typeface="([^"]+)"', xml)):
            if f not in ("Arial", "+mn-lt", "+mj-lt", "Cambria Math"):   # Cambria Math: Office Math
                err(f"font '{f}' (only Arial)")
        for c in set(re.findall(r'srgbClr val="([0-9A-Fa-f]{6})"', xml)):
            if c.upper() not in palette:
                err(f"colour {c} outside the palette")
        if "gradFill" in xml:
            err("gradient fill")
        for z in set(re.findall(r'<a14:m\b.*?</a14:m>', xml, re.S)):     # Office Math runs
            for sz in re.findall(r'<a:rPr[^>]*\bsz="(\d+)"', z):
                if int(sz) > 2800:
                    err(f"equation text {int(sz) / 100:.0f} pt: keep equations at most 28 pt, below the 30 pt title")
                    break

        total, titles, captions, pics = 0, [], [], []
        for sh in s.shapes:
            if sh.left is not None and (sh.left < 0 or sh.top < 0 or sh.left + sh.width > W or sh.top + sh.height > H):
                warn(f"'{sh.name}' extends beyond the slide")
            if sh.shape_type == 13:
                if sh.name != "Equation":
                    pics.append(sh)
                if not sh._element.nvPicPr.cNvPr.get("descr"):
                    err(f"picture '{sh.name}' has no alt text")
            if sh.name in ("Eyebrow", "Title") and n > 1 and sh.top < Pt(80) \
                    and sh.left + sh.width > Pt(812):
                err(f"'{sh.name}' runs under the logos (keep x + w <= 808 pt above y = 80 pt)")
            if not sh.has_text_frame:
                continue
            t = sh.text_frame.text.strip()
            need = text_height(sh.text_frame, sh.width.pt) if t else 0
            if need is None:
                if not any("text fit not checked" in m for m in warns):
                    warns.append("Arial not found: text fit not checked (install Arial, see paper-figures skill)")
            elif need > sh.height.pt + 4:
                msg = f"'{sh.name}' needs ~{need:.0f} pt but its box is {sh.height.pt:.0f} pt high"
                if sh.name == "Title" and n > 1:
                    err(msg + " (title does not fit on one line: shorten the sentence)")
                elif sh.name not in ("Footer", "Slide number"):
                    warn(msg)
            if sh.name in ("Title",):
                titles.append(t)
            elif sh.name not in ("Eyebrow", "Footer", "Slide number"):
                total += words(t)
            if sh.name == "Caption" or CAPTION_RE.match(t):
                captions.append(t)
            if sh.name == "Bullets":
                paras = [p for p in sh.text_frame.paragraphs if p.text.strip()]
                if len(paras) > 5:
                    err(f"{len(paras)} bullets (max 5)")
                for p in paras:
                    if words(p.text) >= 12:
                        err(f"bullet has {words(p.text)} words (max 11): '{p.text[:50]}…'")
            if sh.top is not None and sh.name not in ("Footer", "Slide number", "Eyebrow") \
                    and sh.top + sh.height > Pt(498) and sh.top < Pt(498):
                warn(f"'{sh.name}' reaches into the footer zone")

        is_title_slide = n == 1
        if not is_title_slide:
            if not titles:
                err("no Title shape")
            elif words(titles[0]) > MAX_TITLE_WORDS:
                warn(f"title has {words(titles[0])} words (aim for one short conclusion sentence)")
            foot = [sh for sh in s.shapes if sh.name == "Footer" and sh.text_frame.text.strip()]
            closing = titles and re.search(r"cảm ơn|thank|câu hỏi|question", titles[0], re.I)
            if not foot and not closing:
                err("no footer/source line")
        if pics and not captions:
            err("picture without a caption ('Hình N. … Nguồn: …')")
        if not is_title_slide and pics:
            big = max(pics, key=lambda p: p.width * p.height)
            frac = big.width.pt * big.height.pt / (852 * 350)
            if frac > 0.75:
                warn(f"figure fills {frac:.0%} of the content area: shrink it (FIG_WIDE h≈245) "
                     "and leave room for a line of message")
            fig_h.append((n, big.height.pt))
            said = [sh for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip()
                    and sh.name not in ("Title", "Eyebrow", "Footer", "Slide number", "Caption")
                    and not CAPTION_RE.match(sh.text_frame.text.strip())]
            if not said:
                warn("only a figure and its caption: add 1-2 lines (takeaway or bullets) saying what it shows")
        if total > MAX_WORDS_SLIDE:
            warn(f"{total} words of body text (limit ~{MAX_WORDS_SLIDE}); move detail to speaker notes")

    if len(fig_h) >= 3:
        hs = sorted(h for _, h in fig_h)
        med = hs[len(hs) // 2]
        odd = [f"{n} ({h:.0f} pt)" for n, h in fig_h if h > 1.35 * med or h < med / 1.6]
        if odd:
            warns.append(f"figure size differs from the rest of the deck (median {med:.0f} pt high) on slides "
                         + ", ".join(odd))
    if len(prs.slides) > 1:
        last = prs.slides[len(prs.slides) - 1]
        lt = " ".join(sh.text_frame.text for sh in last.shapes if sh.has_text_frame)
        if not re.search(r"cảm ơn|thank", lt, re.I):
            warns.append("last slide is not a thank-you slide (thanks_slide())")
    for m in errors:
        print("ERROR", m)
    for m in warns:
        print("WARN ", m)
    print(f"{len(prs.slides)} slides, {len(errors)} errors, {len(warns)} warnings")
    if not errors:
        deliver(path)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
