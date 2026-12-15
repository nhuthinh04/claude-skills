#!/usr/bin/env python3
"""Check a deck against the academic-slides rules.  Usage: check_deck.py deck.pptx

Prints one line per problem and a summary; exit code 1 if anything must be fixed.
Hard rules (ERROR): Blank layout only, Arial only, colours from the palette, no animation or
transition, <= 5 bullets of < 12 words, every picture has alt text and a caption, a footer
with the source on every content slide.  Soft checks (WARN): crowded slides, long titles,
text boxes running past the footer line, shapes off the slide, eyebrow/title running under the
logos in the top-right corner, last slide not a thank-you slide.
"""
import re
import sys

from pptx import Presentation
from pptx.util import Pt

PALETTE = {"1B1F24", "4A505C", "6B717C", "B5501E", "FBEDE3", "F3F3F0", "ECECE7", "DCDCD6", "FFFFFF"}
MAX_WORDS_SLIDE = 90
MAX_TITLE_WORDS = 16
CAPTION_RE = re.compile(r"^(Hình|Figure|Fig\.|Bảng|Table|Phương trình|Equation)\s*\d*", re.I)


def words(t):
    return len(re.findall(r"\S+", t))


def main(path):
    prs = Presentation(path)
    errors, warns = [], []
    W, H = prs.slide_width, prs.slide_height

    for n, s in enumerate(prs.slides, 1):
        def err(m): errors.append(f"slide {n}: {m}")
        def warn(m): warns.append(f"slide {n}: {m}")

        if s.slide_layout.name != "Blank":
            err(f"layout '{s.slide_layout.name}' (template slides use Blank)")
        xml = s._element.xml
        if "<p:timing" in xml or "<p:transition" in xml:
            err("has animation/transition (not allowed unless requested)")
        for f in set(re.findall(r'typeface="([^"]+)"', xml)):
            if f not in ("Arial", "+mn-lt", "+mj-lt"):
                err(f"font '{f}' (only Arial)")
        for c in set(re.findall(r'srgbClr val="([0-9A-Fa-f]{6})"', xml)):
            if c.upper() not in PALETTE:
                err(f"colour {c} outside the palette")
        if "gradFill" in xml:
            err("gradient fill")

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
        if total > MAX_WORDS_SLIDE:
            warn(f"{total} words of body text (limit ~{MAX_WORDS_SLIDE}); move detail to speaker notes")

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
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
