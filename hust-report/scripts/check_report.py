#!/usr/bin/env python3
"""Check a HUST LaTeX report: sources, log and the finished PDF.

    python check_report.py <report_dir> [--build] [--final] [--main main.tex] [--out <folder>]

--build  regenerate so_lieu.tex, run latexmk, then check
--final  placeholders ([điền], [Họ và tên]...) count as errors; use it before handing in
With --build or --final a PDF without errors is copied to <project>/final/report/ (or --out), away from the LaTeX files:
<name>_ban_nhap.pdf while placeholders are left or --final is not given, <name>.pdf after --final.
ERROR = fix it.  WARN = look at it.  Limits come from yeu_cau.json in the report folder.
Needs latexmk and poppler (pdftotext, pdftohtml, pdftoppm, pdfimages).
"""
import argparse, collections, html, json, os, re, shutil, struct, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_numbers

PLACEHOLDER = re.compile(r"\[[^\[\]\n]{0,40}điền[^\[\]\n]{0,120}\]|\[Họ và tên\]")
FLOATS = r"figure|table|sidewaysfigure|sidewaystable|algorithm"


def run(*a, cwd=None):
    r = subprocess.run(a, cwd=cwd, capture_output=True)
    return r.returncode, r.stdout


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def strip_comments(s):
    return re.sub(r"(?<!\\)%.*", "", s)


def sources(d, main):
    """[(file name, text without comments)] for main and everything it \\input's."""
    out, seen = [], set()

    def add(f):
        p = os.path.join(d, f)
        if not os.path.exists(p) and os.path.exists(p + ".tex"):
            f, p = f + ".tex", p + ".tex"
        if f in seen or not os.path.exists(p):
            return
        seen.add(f)
        s = strip_comments(read(p))
        out.append((f, s))
        for g in re.findall(r"\\(?:input|include)\{([^}#\\]+)\}", s):
            add(g)
    add(main)
    return out


def png_dpi(p):
    """Resolution stored in a PNG (matplotlib writes it); None if absent."""
    with open(p, "rb") as f:
        b = f.read(4096)
    i = b.find(b"pHYs")
    if i < 0 or b[i + 12] != 1:
        return None
    return struct.unpack(">I", b[i + 4:i + 8])[0] * .0254


def check_sources(src, d, cfg, E, W):
    allt = "\n".join(s for _, s in src)
    refs = set()
    for m in re.findall(r"\\(?:ref|autoref|cref|Cref|eqref|pageref|nameref)\*?\{([^}]*)\}", allt):
        refs.update(x.strip() for x in m.split(","))
    for f, s in src:
        for m in re.finditer(r"\\begin\{(%s)\}(.*?)\\end\{\1\}" % FLOATS, s, re.S):
            body, where = m[2], f"{f}:~{s[:m.start()].count(chr(10)) + 1}"
            lab = re.findall(r"\\label\{([^}]*)\}", body)
            if r"\caption" not in body:
                E.append(f"{where}: {m[1]} without \\caption")
            elif not lab:
                E.append(f"{where}: {m[1]} without \\label, so the text cannot refer to it")
            elif not refs & set(lab):
                E.append(f"{where}: {m[1]} '{lab[0]}' is never mentioned in the text")
        if re.search(r"(?:Figure|Table|Fig\.)~?\s*\\ref", s) and cfg.get("ngon_ngu", "vi") == "vi":
            E.append(f"{f}: 'Figure/Table \\ref' in a Vietnamese report: write Hình, Bảng")
        if re.search(r"(?:Hình|Bảng|Chương|mục)~?\s*\d+(?:\.\d+)?", re.sub(r"\\(?:chuong|caption)\b.*", "", s)):
            n = re.search(r"(?:Hình|Bảng|Chương|mục)~?\s*\d+(?:\.\d+)?", re.sub(r"\\(?:chuong|caption)\b.*", "", s))[0]
            W.append(f"{f}: '{n}' is typed by hand; if it points inside this report, use \\ref")
    for f, s in src:
        lab = re.findall(r"(?:\\item|\n[ \t]*\n|\\noindent)\s*\\(?:textbf|textit|emph)\{(?!\d+[.)])([^{}]*)\}[ \t.:,]*\n?[ \t]*(?=[^\s\\&])", s)
        if lab:
            W.append(f"{f}: {len(lab)} paragraphs or items open with a bold or italic label ('{lab[0]}'): bold is for headings, "
                     "write 'Nhãn: nội dung' in plain text")
    other = {"sinh viên": "học viên", "học viên": "sinh viên"}.get(cfg.get("goi"))
    for f, s in src:
        if other and re.search(other, s, re.I):
            W.append(f"{f}: says '{other}' but yeu_cau.json has '{cfg['goi']}'")
    # bibliography
    bibs = [b.strip() for m in re.findall(r"\\(?:bibliography|tailieu)\{([^}#]+)\}", allt) for b in m.split(",")]
    ent = {}
    for b in bibs:
        p = os.path.join(d, b if b.endswith(".bib") else b + ".bib")
        if os.path.exists(p):
            ent.update({k.strip(): t.lower() for t, k in re.findall(r"^\s*@(\w+)\{([^,\s]+),", read(p), re.M)})
    cited = {k.strip() for m in re.findall(r"\\cite\w*\*?(?:\[[^\]]*\])*\{([^}]+)\}", allt) for k in m.split(",")}
    if ent:
        for k in sorted(cited - set(ent)):
            E.append(f"\\cite{{{k}}}: no such entry in the .bib file")
        for k in sorted(set(ent) - cited):
            W.append(f"reference '{k}' is in the .bib file but never cited, so it is not printed")
        used = [k for k in cited if k in ent]
        lo, hi = cfg.get("tai_lieu", [None, None])
        if lo and len(used) < lo or hi and len(used) > hi:
            E.append(f"{len(used)} references cited, required {lo or 0}-{hi or '...'}")
        books = sum(ent[k] in ("book", "inbook", "incollection") for k in used)
        if books < cfg.get("sach_toi_thieu", 0):
            E.append(f"{books} textbooks cited, required at least {cfg['sach_toi_thieu']}")


def check_log(log, E, W):
    log = re.sub(r"(?<=.{79})\n", "", log)          # TeX wraps log lines at 79 characters
    for m in sorted(set(re.findall(r"(?:Reference|Citation) `[^']*'[^\n]{0,20} undefined|Label `[^']*' multiply defined", log))):
        E.append(re.sub(r"\s+", " ", m))
    for pt, kind, ln in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)([^\n]*?)(?:at lines? (\d+)|\n|$)", log):
        if float(pt) > 5:
            (E if float(pt) > 20 else W).append(f"line sticks out {float(pt):.0f} pt into the margin (source line ~{ln or '?'})")
    for pt in re.findall(r"Overfull \\vbox \(([\d.]+)pt too high\)", log):
        if float(pt) > 5:
            W.append(f"a page or box is {float(pt):.0f} pt too high")


def chapters(d, job, npages):
    """{chapter number: (first page, last page)} and the set of pages on which a new part starts."""
    p = os.path.join(d, job + ".toc")
    if not os.path.exists(p):
        return {}, set()
    it = []
    for line in read(p).splitlines():
        m = re.match(r"\\contentsline\s*\{(?:section|chapter)\}.*\}\{(\d+)\}\{([\w.*\-]+)\}%?$", line)
        if m:
            it.append((int(m[1]), m[2]))
    out = {}
    for (a, anchor), nxt in zip(it, it[1:] + [(npages + 1, "")]):
        m = re.fullmatch(r"(?:section|chapter)\.(\d+)", anchor)
        if m:
            out[m[1]] = (a, max(a, nxt[0] - 1))
    return out, {a for a, _ in it}


def check_pdf(pdf, d, job, src, cfg, final, E, W):
    txt = run("pdftotext", "-layout", pdf, "-")[1].decode("utf-8", "replace")
    pages = txt.split("\f")[:-1]
    n = len(pages)
    for i, t in enumerate(pages, 1):
        if "??" in t:
            E.append(f"page {i}: '??' (broken reference)")
    left = [(i, m) for i, t in enumerate(pages, 1) for m in PLACEHOLDER.findall(re.sub(r"\s+", " ", t))]
    if left:
        c = collections.Counter(i for i, _ in left)
        (E if final else W).append(f"{len(left)} placeholders still to fill: " + ", ".join(f"page {i} ({k})" for i, k in c.items()))
    chap, starts = chapters(d, job, n)
    print(f"{n} pages; " + "; ".join(f"chapter {k}: {b - a + 1} (p. {a}-{b})" for k, (a, b) in chap.items()))

    def limit(name, val, lim):
        lo, hi = (lim or [None, None])
        if lo and val < lo or hi and val > hi:
            E.append(f"{name}: {val} pages, required {lo or 0}-{hi or '...'}")
    limit("whole report", n, cfg.get("trang_tong"))
    for k, lim in cfg.get("trang_chuong", {}).items():
        if k in chap:
            limit(f"chapter {k}", chap[k][1] - chap[k][0] + 1, lim)
        elif any(lim or []):
            E.append(f"chapter {k} not found in the table of contents")

    # font sizes: pdftohtml cuts to whole units and caps -zoom at 3, so this resolves 1/3 pt
    x = html.unescape(run("pdftohtml", "-xml", "-i", "-hidden", "-zoom", "3", "-stdout", pdf)[1].decode("utf-8", "replace"))
    size = {k: (int(s) + .5) / 3 for k, s in re.findall(r'<fontspec id="(\d+)" size="(\d+)"', x)}
    use, tiny = collections.Counter(), collections.defaultdict(collections.Counter)
    for pg in re.split(r"<page ", x)[1:]:
        num = int(re.search(r'number="(\d+)"', pg)[1])
        for fid, t in re.findall(r'<text [^>]*font="(\d+)"[^>]*>(.*?)</text>', pg, re.S):
            t = re.sub(r"<[^>]+>|\s+", "", t)
            s = size.get(fid, 0)
            use[s] += len(t)
            if 0 < s < 5.5 and len(t) > 2:
                tiny[num][s] += len(t)
    if use:
        body = use.most_common(1)[0][0]
        if cfg.get("co_chu") and abs(body * 1.00375 - cfg["co_chu"]) > .5:
            E.append(f"body text is about {body * 1.00375:.1f} pt, required {cfg['co_chu']:g} pt")
    for p, c in sorted(tiny.items()):
        W.append(f"page {p}: text of only {min(c):.1f} pt (vector figure scaled down too much?)")

    # raster figures: printed size against the size they were drawn at
    want, minpt = {}, cfg.get("chu_hinh_toi_thieu", 7)
    for f, s in src:
        for g in re.findall(r"\\includegraphics\*?(?:\[[^\]]*\])?\{([^}#\\]+)\}", s):
            for q in (g, g + ".png"):
                q = os.path.join(d, q)
                if q.endswith(".png") and os.path.exists(q):
                    with open(q, "rb") as fh:
                        h = fh.read(24)
                    want.setdefault(struct.unpack(">II", h[16:24]), (os.path.relpath(q, d), png_dpi(q)))
    done = set()
    for line in run("pdfimages", "-list", pdf)[1].decode().splitlines()[2:]:
        c = line.split()
        if len(c) < 14 or c[2] != "image":
            continue
        wh, ppi = (int(c[3]), int(c[4])), float(c[12])
        if wh not in want or wh in done:
            continue
        done.add(wh)
        name, dpi = want[wh]
        if ppi < 150 and "logo" not in name:
            W.append(f"page {c[0]}: {name} prints at only {ppi:.0f} dpi (blurred); draw it at 200+ dpi")
        if dpi and dpi > 90 and 10 * dpi / ppi < minpt:
            W.append(f"page {c[0]}: {name} is shrunk to {dpi / ppi:.0%}: 10 pt text in it prints at {10 * dpi / ppi:.1f} pt "
                     f"(minimum {minpt:g}); draw it with a smaller figsize")

    # pages with a large empty bottom, unless a new part starts on the next page
    raw = run("pdftoppm", "-gray", "-r", "20", pdf)[1]
    pos = 0
    for i in range(1, n + 1):
        m = re.compile(rb"P5\s+(\d+)\s+(\d+)\s+(\d+)\s").match(raw, pos)
        if not m:
            break
        w, h = int(m[1]), int(m[2])
        img = raw[m.end():m.end() + w * h]
        pos = m.end() + w * h
        rows = [r for r in range(int(h * .915)) if min(img[r * w:(r + 1) * w]) < 200]
        if i + 1 in starts or i == n or not chap or i < min(a for a, _ in chap.values()):
            continue
        if not rows or rows[-1] < .68 * h:
            W.append(f"page {i}: empty below {(rows[-1] if rows else 0) / h:.0%} of the height (a float moved on? reorder or resize)")


def deliver(pdf, d, name, final, out=None):
    """Copy the PDF into a folder that holds results only. The project is the folder above bao_cao/latex."""
    if not out:
        root = os.path.abspath(d)
        for names in (("latex", "tex"), ("bao_cao", "baocao", "report")):
            if os.path.basename(root).lower() in names:
                root = os.path.dirname(root)
        out = os.path.join(root, "final", "report")
    os.makedirs(out, exist_ok=True)
    draft, done = (os.path.join(out, name + x) for x in ("_ban_nhap.pdf", ".pdf"))
    print("result copied to " + shutil.copy2(pdf, done if final else draft))
    if final and os.path.exists(draft):
        os.remove(draft)
    elif not final and os.path.exists(done):
        print(f"note: {done} is from an earlier --final run and was not changed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir")
    ap.add_argument("--main", default="main.tex")
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--out", help="folder for the finished PDF (default: <project>/final/report)")
    a = ap.parse_args()
    d, job = a.dir, os.path.splitext(a.main)[0]
    if a.out and not (a.build or a.final):
        ap.error("--out needs --build or --final")
    if not os.path.exists(os.path.join(d, a.main)):
        sys.exit(f"ERROR: {d}/{a.main} not found")
    E, W = [], []
    p = os.path.join(d, "yeu_cau.json")
    cfg = json.loads(read(p)) if os.path.exists(p) else {}
    if not cfg:
        W.append("no yeu_cau.json: page, font and reference limits are not checked")
    name = cfg.get("ten_tep") or "bao_cao"
    if not re.fullmatch(r"[\w\- ]+(?:\.[\w\- ]+)*", name):
        sys.exit(f"ERROR: yeu_cau.json: ten_tep '{name}' must be a file name without folder")
    numbers = os.path.exists(os.path.join(d, "so_lieu.json"))
    if a.build:
        if numbers:
            make_numbers.build(d)
        rc, _ = run("latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", a.main, cwd=d)
        if rc:
            log = read(os.path.join(d, job + ".log")) if os.path.exists(os.path.join(d, job + ".log")) else ""
            i = log.find("\n!")
            sys.exit("ERROR: LaTeX stopped\n" + (log[i:i + 900] if i >= 0 else log[-900:]))
    elif numbers and not make_numbers.fresh(d):
        E.append("so_lieu.tex is out of date: run with --build")
    src = sources(d, a.main)
    check_sources(src, d, cfg, E, W)
    pdf, logf = os.path.join(d, job + ".pdf"), os.path.join(d, job + ".log")
    if not os.path.exists(pdf):
        sys.exit(f"ERROR: {pdf} not found: run with --build")
    newer = [f for f, _ in src if os.path.getmtime(os.path.join(d, f)) > os.path.getmtime(pdf) + 1]
    if newer and not a.build:
        E.append(f"the PDF is older than {', '.join(newer)}: run with --build")
    if os.path.exists(logf):
        check_log(open(logf, encoding="latin-1").read(), E, W)
    check_pdf(pdf, d, job, src, cfg, a.final, E, W)
    for x in dict.fromkeys(E):
        print("ERROR", x)
    for x in dict.fromkeys(W):
        print("WARN ", x)
    print(f"{len(set(E))} errors, {len(set(W))} warnings")
    if (a.build or a.final) and not E:
        deliver(pdf, d, name, a.final, a.out)
    elif a.build or a.final:
        print("not copied to the result folder: fix the errors first (a copy there may be older)")
    sys.exit(bool(E))


if __name__ == "__main__":
    main()
