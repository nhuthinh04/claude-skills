---
name: hust-report
description: Write, build and check a report in LaTeX (PDF) in the layout commonly used at Hanoi University of Science and Technology (HUST) - course project ("bài tập lớn"), graduation project ("đồ án") or master's thesis ("luận văn") - with cover, work split, numbers read from result files, checked references and a print version with the cited papers attached. Use this when the user asks to write, format, review or finish such a report, e.g. "viết báo cáo theo template HUST", "làm quyển báo cáo bài tập lớn", "review lại báo cáo PDF", even if they do not mention LaTeX.
disable-model-invocation: true
---

# Reports in the HUST layout

Goal: a report the lecturer can grade without stumbling, and that the students can defend line by line.
The report is written in Vietnamese unless the user says otherwise; talk to the user in their language.

`SK` below is this skill's folder (Claude Code: `~/.claude/skills/hust-report`).

## Rules that come first

1. **The lecturer's or faculty's requirements override this template.** The layout is a common one, not an
   official regulation. For a graduation project or a thesis, ask for the current rules of the school or faculty
   before writing, and follow them where they differ.
2. **Never invent** names, student IDs, class codes, who did what, percentages, measurements or references.
   Unknown things stay `[điền]`; the checker counts them. Report them to the user at the end.
3. **No result number is typed by hand** in the text. Numbers come from result files through `so_lieu.json` and
   `\SL{name}`. Say plainly what is simulated, assumed, taken from a paper or measured.
4. **Every reference is real and was looked at.** Check it with `check_refs.py`; do not cite a paper for a claim that
   you have not seen in it.
5. **AI use is declared, not hidden.** If the course asks for a statement, fill `khai_bao_ai.tex` with what really
   happened and switch it on in `main.tex`. Do not reword text to get past AI detectors, and do not name a
   "% AI" that no tool has measured. Never upload the report to an outside service without the user's permission.

## Workflow

### 1. Ask what is missing, once
Skip what the user already said or what the files show. Needed: kind of report; "sinh viên" or "học viên"; the
lecturer's requirements (chapters, pages per chapter, font size, line spacing, number of references, what to
hand in); where the results are; exact course name. Names and work split can wait.

### 2. Create the folder
```bash
python3 $SK/scripts/new_report.py bao_cao/latex --kind btl --who hv --size 12 --spacing 1.0 --chapters 4 --members 3
```
| `--kind` | Cover | Front pages switched on | Default person |
|---|---|---|---|
| `btl` | BÁO CÁO BÀI TẬP LỚN | work split | sinh viên |
| `doan` | ĐỒ ÁN TỐT NGHIỆP | lecturer's remarks, pledge, abstract, abbreviations | sinh viên |
| `luanvan` | LUẬN VĂN THẠC SĨ | pledge, abstract, abbreviations | học viên |

Defaults: 13 pt, spacing 1.2. `--who hv` for a master's course project. Other pages: (un)comment them in `main.tex`.
If the user already has a report folder or their own template, work in that one and use only the scripts
(`check_report.py` needs a main file that uses `\section` or `\chapter` and keeps the `.toc` and `.log`).

Then fill `thong_tin.tex` (cover data, one place for the whole report) and put the lecturer's limits in
`yeu_cau.json`, e.g. `"trang_chuong": {"1": [8, 10]}`, `"tai_lieu": [5, 10]`, `"sach_toi_thieu": 1`; `null` = no limit.

### 3. Outline before text
Show the user the chapters and sections with one line each on what they will say, mapped to the lecturer's list.
Write after they agree. A usual order for a design project: overview → theory and chosen structure → hand
calculation, then simulation that checks it → how to make or build it → conclusion that answers the goals of
chapter 1 one by one. Plan the argument of each section with `references/writing.md`, part 1.

### 4. Write
Read `references/writing.md` first: what each kind of section needs, how strong a claim may be, figures and terms.
- Commands: `\chuong{TÊN}` for chapters, `\muckhongso{TÊN}` for unnumbered parts, `\phuluc{TÊN}` for appendices,
  then `\subsection`, `\subsubsection`. Column types `L{} C{} R{}` in `tabularx` take relative widths whose sum equals the
  number of such columns.
- Each figure and table: `\caption`, `\label`, and a sentence in the text that refers to it with `\ref` and says what to
  see. Table captions above, figure captions below. Chapters have labels too: `Chương~\ref{ch:1}`.
- Decimal comma (`3,5`), a thin space before units (`3,5\,mm`), upright units, each symbol explained at first use.
- Bold for headings only: list items are written "Nhãn: nội dung" in plain text, never "\textbf{Nhãn.} Nội dung" (`writing.md`, part 3).
- Short sentences. One claim per sentence, with its number, source or equation. Define a term once and keep it.
- Give the assumptions of each formula and check that the case at hand meets them.
- A table row that starts with `[` must be written `{[...]}`: LaTeX reads it as an option of `\midrule` or `\\`.
- Vietnamese authors in the `.bib` file go in their own braces, `author = {{Nguyễn Văn A} and {Trần Thị B}}`:
  BibTeX cuts given names after one byte, and an accented initial stops the build.

**Numbers.** In `so_lieu.json`: `"do_nhay": {"file": "../../ket_qua/C.json", "key": "S", "digits": 2}`; also `.csv` and
`.npz`, `scale`, `sign`, or `value` with a `source` (format: header of `scripts/make_numbers.py`). Print with `\SL{do_nhay}`;
an unknown name stops the build. When a result changes, rebuild and re-read the sentences around the number.

**Figures.** Use the `paper-figures` skill for its plotting rules if it is installed, but not its 183 mm width: the
text here is 160 mm wide. Draw at the printed size, so that text in the figure prints at 7 pt or more; for
`[width=14cm]` use `figsize=(5.5, ...)`. Put figures in `hinh/`. Slides about the report: `academic-slides`.

### 5. Build and check
```bash
python3 $SK/scripts/check_report.py bao_cao/latex --build          # fix every ERROR, look at every WARN
python3 $SK/scripts/check_refs.py bao_cao/latex/ref_thesis.bib     # asks Crossref; sends DOIs and titles only
```
`check_report.py` finds: pages per chapter and font size against `yeu_cau.json`; `??`; undefined, duplicate or unused
labels and references; figures and tables never mentioned; placeholders; lines sticking out into the margin; text in
figures that prints too small; bold used in running text; blurred pictures; half-empty pages; numbers or a PDF that are out of date. It cannot judge
content, so **also look at the pages** (`pdftoppm -r 70 -png`): overlapping labels, clipped colour bars, wrong figure.

### 6. Review the content
Follow `references/review.md`: recompute the formulas, units, the same number in different chapters, assumptions,
claims against sources. Do this before every hand-in, and when the user asks for a review.
Then do the language pass of `references/writing.md`, part 5, and build again. When the user asks only to edit the wording
("sửa câu chữ", "hiệu đính"), do only that pass.

### 7. Hand over
```bash
python3 $SK/scripts/check_report.py bao_cao/latex --final          # placeholders now count as errors
python3 $SK/scripts/make_print.py bao_cao/latex bao_cao/bai_bao final/report/ban_in.pdf   # only if papers must be attached
```
**Result folder.** `check_report.py --build` or `--final` copies a PDF without errors into `<project>/final/report/`, which
holds only files to read or hand in, never `.tex`, logs, data or scripts (`bao_cao/latex` → the folder above `bao_cao`; `--out` for another place):
- placeholders left: `bao_cao_ban_nhap.pdf`, a draft, not to be handed in;
- `--final` without errors: `bao_cao.pdf`, and the draft is removed.

Set another name with `"ten_tep": "Nhom4_IoT"` in `yeu_cau.json`. With errors nothing is copied, so an older copy may remain:
the script says so. Give the user the path in this folder, not the one among the LaTeX files.

`make_print.py` merges report + list page + papers named after their `.bib` keys, and lists the missing ones. Paper PDFs are for
the printed copy; do not publish them or put them in a public repository.

Tell the user: what was made and where, what the checks found and what was fixed, what they must still fill in, which
results are weak or unverified, and the 3-5 questions the lecturer is most likely to ask, with honest answers.

## Needs
pdfLaTeX with Vietnamese (`texlive-latex-extra texlive-fonts-recommended texlive-lang-other latexmk`), poppler-utils, Python 3.8+
(standard library only; numpy only for `.npz` numbers). `algorithm` environments need `texlive-science`. Overleaf works for
building: upload the folder, choose pdfLaTeX.
