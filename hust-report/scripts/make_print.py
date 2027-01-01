#!/usr/bin/env python3
"""Print version: report + list of attached papers + the paper PDFs, in the order of the reference list.

    python make_print.py <report_dir> <papers_dir> <output.pdf>

Name each paper after its .bib key: wang2026.pdf or wang2026_anything.pdf. For a book give only the pages
that the report uses, in <papers_dir>/trich.json:  {"allen": {"file": "allen_full.pdf", "pages": "1,9-10,88-93"}}
Missing papers are listed and marked "--"; the rest is still merged. Needs poppler and pdflatex.
"""
import glob, json, os, re, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_refs import entries


def run(*a, **k):
    r = subprocess.run(a, capture_output=True, text=True, errors="replace", **k)
    if r.returncode:
        sys.exit(f"ERROR: {a[0]}: {(r.stderr or r.stdout)[-600:]}")
    return r.stdout


def npages(p):
    return int(re.search(r"Pages:\s+(\d+)", run("pdfinfo", p))[1])


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    d, papers, out = sys.argv[1:]
    for f in ("main.pdf", "main.bbl"):
        if not os.path.exists(os.path.join(d, f)):
            sys.exit(f"ERROR: {d}/{f} not found: build the report first")
    if not os.path.isdir(papers):
        sys.exit(f"ERROR: {papers} is not a folder")
    keys = re.findall(r"\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}", open(os.path.join(d, "main.bbl"), encoding="utf-8").read())
    bib = {k: f for b in glob.glob(os.path.join(d, "*.bib")) for _, k, f in entries(open(b, encoding="utf-8").read())}
    p = os.path.join(papers, "trich.json")
    cut = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    with tempfile.TemporaryDirectory() as tmp:
        rows, parts, missing = [], [], []
        for n, k in enumerate(keys, 1):
            hit = sorted(q for q in glob.glob(os.path.join(papers, "*.pdf")) if re.fullmatch(re.escape(k) + r"(_.*)?\.pdf", os.path.basename(q)))
            note, count = "", "--"
            if k in cut:
                src, sel = os.path.join(papers, cut[k]["file"]), []
                if os.path.exists(src):
                    for r in cut[k]["pages"].split(","):
                        a, _, b = r.strip().partition("-")
                        sel += range(int(a), int(b or a) + 1)
                    for i, q in enumerate(sel):
                        run("pdfseparate", "-f", str(q), "-l", str(q), src, f"{tmp}/{n}_{i}.pdf")
                    hit = [f"{tmp}/{n}_{i}.pdf" for i in range(len(sel))]
                    note, count = " (trích các trang được dùng)", len(sel)
                else:
                    hit = []
            elif len(hit) > 1:
                sys.exit(f"ERROR: more than one PDF for '{k}': " + ", ".join(map(os.path.basename, hit)))
            elif hit:
                count = npages(hit[0])
            parts += hit
            if not hit:
                missing.append(k)
            rows.append(f"{{{{[{n}]}}}} & {bib.get(k, {}).get('title', k)}{note} & {count}\\\\")
        with open(f"{tmp}/ds.tex", "w", encoding="utf-8") as o:
            o.write(r"\documentclass[12pt,a4paper]{article}\usepackage[utf8]{inputenc}\usepackage[T5]{fontenc}\usepackage{amsmath,tabularx,booktabs}"
                    r"\usepackage[margin=2.5cm]{geometry}\pagestyle{empty}\begin{document}\begin{center}\textbf{\large TÀI LIỆU ĐÍNH KÈM}\end{center}"
                    "\n\n\\noindent Số thứ tự theo danh mục Tài liệu tham khảo.\\par\\vspace{.5cm}\n\\noindent\\renewcommand{\\arraystretch}{1.3}"
                    "\\begin{tabularx}{\\textwidth}{@{}lXr@{}}\\toprule TT & Tài liệu & Số trang\\\\\\midrule\n"
                    + "\n".join(rows) + "\n\\bottomrule\\end{tabularx}\\end{document}")
        run("pdflatex", "-interaction=nonstopmode", "-halt-on-error", "ds.tex", cwd=tmp)
        allp = [os.path.join(d, "main.pdf"), f"{tmp}/ds.pdf", *parts]
        want = sum(map(npages, allp))
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        run("pdfunite", *allp, out)
    got = npages(out)
    print(f"{out}: {got} pages, {len(keys) - len(missing)} of {len(keys)} references attached")
    if want != got:
        print(f"WARN  expected {want} pages")
    for k in missing:
        print(f"MISSING {k}: {re.sub(r'[{}]', '', bib.get(k, {}).get('title', ''))}")


if __name__ == "__main__":
    main()
