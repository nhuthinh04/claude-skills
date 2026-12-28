#!/usr/bin/env python3
"""Check a Beamer talk against the AiRA template and (optionally) build it.

    python check_beamer.py talk.tex [--build]

ERROR = leaves the template; fix it.  WARN = look at it.
"""
import argparse, collections, hashlib, os, re, shutil, subprocess, sys

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(SK, "assets", "beamer")
THEME_FILES = ["beamerthemeAiRA.sty", "hust_logo.png", "aira_logo.png"]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

MAX_SIZES = 12          # distinct text sizes allowed in one deck (measured: GraphFES proposal = 12, example.tex = 7)
MIN_FILL = 0.78        # lowest content line should reach at least this fraction of the slide height


def pdf_checks(pdf, frames_src, warn):
    """Layout uniformity from the compiled PDF (pdftotext -bbox-layout)."""
    r = subprocess.run(["pdftotext", "-bbox-layout", pdf, "-"], capture_output=True, text=True)
    if r.returncode != 0:
        warn.append("pdftotext not available: skipped size/fill checks")
        return
    pages = r.stdout.split("<page ")[1:]
    sizes = collections.Counter()
    for n, pg in enumerate(pages, 1):
        H = float(re.search(r'height="([\d.]+)"', pg).group(1))
        lines = [(float(a), float(b)) for a, b in re.findall(r'<line xMin="[\d.]+" yMin="([\d.]+)" xMax="[\d.]+" yMax="([\d.]+)"', pg)]
        for m in re.finditer(r'<word xMin="[\d.]+" yMin="([\d.]+)" xMax="[\d.]+" yMax="([\d.]+)"', pg):
            sizes[round((float(m.group(2)) - float(m.group(1))) / H * 540 * 2) / 2] += 1
        # nothing below the title may be set larger than the title (big numbers, card text, ...)
        words = [(float(a), float(b)) for a, b in re.findall(r'<word xMin="[\d.]+" yMin="([\d.]+)" xMax="[\d.]+" yMax="([\d.]+)"', pg)]
        title_h = max([b - a for a, b in words if b < 0.2 * H], default=0)
        big = [b - a for a, b in words if a > 0.2 * H and b - a > 1.15 * title_h > 0]
        if 1 < n < len(pages) and big:
            warn.append(f"page {n}: {len(big)} word(s) larger than the slide title ({max(big)/H*540:.1f} vs {title_h/H*540:.1f}): "
                        f"\\keynumber/body text must stay at or below the title size")
        body_lines = [y1 for y0, y1 in lines if y1 < 0.93 * H]      # exclude the footer band
        is_refs = n - 1 < len(frames_src) and "\\refitem" in frames_src[n - 1]   # reference page may be sparse
        if 1 < n < len(pages) and title_h > 0 and not is_refs and body_lines and max(body_lines) < MIN_FILL * H:
            warn.append(f"page {n}: content stops at {max(body_lines)/H:.0%} of the height - bottom is empty "
                        f"(enlarge the figure, add the takeaway, or merge slides)")
    # word-box heights include accents/descenders (Vietnamese!), so merge sizes within 1.5pt into one cluster
    common = {}
    for k, v in sorted(sizes.items(), key=lambda x: -x[1]):
        if v < 15:
            continue
        near = [c for c in common if abs(c - k) <= 1.5]
        if near:
            common[near[0]] += v
        else:
            common[k] = v
    if len(common) > MAX_SIZES:
        warn.append(f"{len(common)} distinct text sizes (max {MAX_SIZES}): sizes vary between slides; "
                    f"use only the theme sizes. Most used: " + ", ".join(f"{k:g}pt x{v}" for k, v in sorted(common.items(), key=lambda x: -x[1])[:6]))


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tex"); ap.add_argument("--build", action="store_true")
    a = ap.parse_args()
    tex, d = os.path.abspath(a.tex), os.path.dirname(os.path.abspath(a.tex))
    src = open(tex, encoding="utf-8").read()
    pre, _, body = src.partition(r"\begin{document}")
    pre_nc = re.sub(r"(?m)(?<!\\)%.*$", "", pre)
    err, warn = [], []

    if not re.search(r"\\documentclass\[[^\]]*aspectratio=169", pre_nc):
        err.append("documentclass must be beamer with aspectratio=169")
    hust = re.search(r"\\usetheme\{HUST\}", pre_nc) is not None
    if not hust and not re.search(r"\\usetheme\{AiRA\}", pre_nc):
        err.append(r"preamble must use \usetheme{AiRA}")
    for pat, why in [(r"\\usetheme\{(?!(AiRA|HUST)\})", "other theme"), (r"\\usecolortheme", "colour theme"),
                     (r"\\usefonttheme", "font theme"), (r"\\definecolor", "own colours (use the theme palette)"),
                     (r"\\setbeamercolor", "own beamer colours"), (r"\\setbeamerfont", "own beamer fonts"),
                     (r"\\set(main|sans|mono)font", "own fonts"), (r"\\usepackage(\[[^\]]*\])?\{(times|palatino|mathptmx|helvet|fontspec)\}", "font package"),
                     (r"\\geometry|\\setbeamersize|\\usepackage\{geometry\}", "page/margin change")]:
        if re.search(pat, pre_nc):
            err.append(f"preamble has {why} - the template fixes this")
    theme_files = [(ASSETS, f) for f in THEME_FILES]
    if hust:
        hdir = os.path.join(SK, "assets", "beamer-hust")
        theme_files += [(hdir, f) for f in ("beamerthemeHUST.sty", "hust_cover.jpg", "hust_content.jpg", "hust_dark.jpg")]
    for assets, f in theme_files:
        p = os.path.join(d, f)
        if not os.path.isfile(p):
            err.append(f"{f} missing next to the .tex (run scripts/new_talk.sh)")
        elif os.path.isfile(os.path.join(assets, f)) and sha(p) != sha(os.path.join(assets, f)):
            err.append(f"{f} differs from the skill's template copy - do not edit the theme")
    body_nc = re.sub(r"(?m)(?<!\\)%.*$", "", body)
    if re.search(r"\\fontsize\s*\{", body_nc):
        err.append(r"\fontsize in the body: use the theme sizes (body, \smalltext, captions) - the type scale is closed")
    if re.search(r"\\(tiny|scriptsize|footnotesize|small|large|normalsize)\b", body_nc):
        warn.append(r"\tiny/\small/\large in the body: prefer \smalltext or the default size")
    if re.search(r"\\(Large|LARGE|huge|Huge)\b", body):
        warn.append(r"\Large/\huge in the body: keep body text size")
    frames = re.findall(r"\\begin\{frame\}(.*?)\\end\{frame\}", body, re.S)
    # figures drawn by slidefig.py are made at their final size: scaling them changes the text size
    for opts, path in re.findall(r"\\includegraphics\s*\[([^\]]*)\]\s*\{([^}]*)\}", body_nc):
        if re.search(r"\b(width|height|scale)\s*=", opts):
            f = os.path.join(d, path if path.lower().endswith(".pdf") else path + ".pdf")
            if os.path.isfile(f) and b"slidefig" in open(f, "rb").read():
                warn.append(f"{path} is a slidefig figure but is rescaled ({opts}): include it without "
                            "width/height and change the size in the figure script")
    if "\\thanksframe" not in body.split("\\end{document}")[0][-400:]:
        err.append(r"last slide must be \thanksframe (put the reference slide before it)")
    if "\\refitem" not in body:
        warn.append("no reference slide: add a frame with \\refhead / \\refitem (papers, figure sources) before \\thanksframe")
    for i, fr in enumerate(frames, 1):
        head = fr.splitlines()[0] if fr else ""
        for env in re.findall(r"\\begin\{(?:itemize|enumerate)\}(.*?)\\end\{(?:itemize|enumerate)\}", fr, re.S):
            items = re.split(r"\\item", env)[1:]
            if len(items) > 5:
                err.append(f"frame {i}: {len(items)} bullets (max 5)")
            for it in items:
                if len(re.sub(r"\$[^$]*\$|\\[a-zA-Z]+", "", it).split()) >= 12:
                    warn.append(f"frame {i}: bullet with >= 12 words")
        if "\\source" not in fr and "[plain]" not in head and "\\thanksframe" not in fr:
            warn.append(f"frame {i}: no \\source{{...}} footer")
        if "\\includegraphics" in fr and "\\captionof" not in fr and "\\caption" not in fr:
            warn.append(f"frame {i}: figure without caption")
        elif "\\includegraphics" in fr and not re.search(r"\\fig(real|illus)\b", fr):
            warn.append(f"frame {i}: caption has no \\figreal / \\figillus tag (data or illustration?)")

    if a.build:
        r = subprocess.run(["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error", os.path.basename(tex)],
                           cwd=d, capture_output=True, text=True)
        log = os.path.join(d, os.path.splitext(os.path.basename(tex))[0] + ".log")
        if r.returncode != 0:
            err.append("latexmk failed; see " + log)
        elif os.path.isfile(log):
            n = len(re.findall(r"Overfull \\[hv]box", open(log, errors="ignore").read()))
            if n:
                warn.append(f"{n} Overfull box(es) in the log: text or figure sticks out")
            print("built", os.path.splitext(tex)[0] + ".pdf")
            pdf_checks(os.path.splitext(tex)[0] + ".pdf", frames, warn)
    print(f"{len(frames)} frames")
    for w in warn: print("WARN ", w)
    for e in err: print("ERROR", e)
    if a.build and not err:
        deliver(os.path.splitext(tex)[0] + ".pdf")
    sys.exit(1 if err else 0)


main()
