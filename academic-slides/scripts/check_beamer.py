#!/usr/bin/env python3
"""Check a Beamer talk against the AiRA template and (optionally) build it.

    python check_beamer.py talk.tex [--build]

ERROR = leaves the template; fix it.  WARN = look at it.
"""
import argparse, hashlib, os, re, subprocess, sys

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(SK, "assets", "beamer")
THEME_FILES = ["beamerthemeAiRA.sty", "hust_logo.png", "aira_logo.png"]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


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
    if not re.search(r"\\usetheme\{AiRA\}", pre_nc):
        err.append(r"preamble must use \usetheme{AiRA}")
    for pat, why in [(r"\\usetheme\{(?!AiRA)", "other theme"), (r"\\usecolortheme", "colour theme"),
                     (r"\\usefonttheme", "font theme"), (r"\\definecolor", "own colours (use the theme palette)"),
                     (r"\\setbeamercolor", "own beamer colours"), (r"\\setbeamerfont", "own beamer fonts"),
                     (r"\\set(main|sans|mono)font", "own fonts"), (r"\\usepackage(\[[^\]]*\])?\{(times|palatino|mathptmx|helvet|fontspec)\}", "font package"),
                     (r"\\geometry|\\setbeamersize|\\usepackage\{geometry\}", "page/margin change")]:
        if re.search(pat, pre_nc):
            err.append(f"preamble has {why} - the template fixes this")
    for f in THEME_FILES:
        p = os.path.join(d, f)
        if not os.path.isfile(p):
            err.append(f"{f} missing next to the .tex (run scripts/new_talk.sh)")
        elif os.path.isfile(os.path.join(ASSETS, f)) and sha(p) != sha(os.path.join(ASSETS, f)):
            err.append(f"{f} differs from the skill's template copy - do not edit the theme")
    if re.search(r"\\(Large|LARGE|huge|Huge)\b", body):
        warn.append(r"\Large/\huge in the body: keep body text size")
    frames = re.findall(r"\\begin\{frame\}(.*?)\\end\{frame\}", body, re.S)
    if "\\thanksframe" not in body.split("\\end{document}")[0][-400:]:
        err.append(r"last slide must be \thanksframe")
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
    print(f"{len(frames)} frames")
    for w in warn: print("WARN ", w)
    for e in err: print("ERROR", e)
    sys.exit(1 if err else 0)


main()
