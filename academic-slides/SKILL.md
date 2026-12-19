---
name: academic-slides
description: Build academic slides (research report, seminar, group meeting, thesis defense, conference talk, paper reading) in the AiRA Lab template - white background, HUST and AiRA Lab logos top right, one accent color, ending with a thank-you slide. Default output is a PDF made from LaTeX Beamer (write .tex, compile); make PowerPoint (.pptx) only when the user asks for it. Use this whenever the user asks for slides, a deck, a presentation, "slide báo cáo", "làm slide", or wants to turn a paper / report / simulation results into slides, even if they do not mention PowerPoint, LaTeX or the template.
disable-model-invocation: true
---

# Academic slides in the AiRA Lab template

Goal: the audience follows the story in about 15 minutes, and recognizes the group's slides at a
glance. So every slide uses one style taken from the template, and each slide makes one point.

The slides themselves are written in the user's language (Vietnamese by default for this group:
Vietnamese text with English technical terms). The Vietnamese strings quoted below (footer
`Nguồn:`, `Cảm ơn đã lắng nghe!`, ...) are literal slide text.

## Default: LaTeX Beamer → PDF (cheapest in tokens)

**Make a PDF from LaTeX Beamer unless the user explicitly needs PowerPoint** (someone else must
edit it in PowerPoint, or video/GIF must play inline). Do not ask about the format; ask only if the
request mentions PowerPoint/pptx or "both". Why: a short `.tex` file is far smaller than python-pptx
code that places every box by coordinates, LaTeX lays out text and equations itself, and checking
needs only one contact sheet of the pages (`pdftoppm -r 40 -png`, then tile them into one image).

| | PDF from Beamer (default) | PowerPoint (`.pptx`, only on request) |
|---|---|---|
| Tools | `scripts/new_talk.sh`, `assets/beamer/beamerthemeAiRA.sty`, `scripts/check_beamer.py` | `scripts/slides_lib.py` (python-pptx), `scripts/check_deck.py` |
| Equations | LaTeX directly | editable Office Math (`equation()`, needs pandoc) |
| Video/GIF | poster frame + `\href` to the file | embedded, plays inline |

Numbers are still read from the result files: copy them into the `.tex` with a `% source: ...`
comment, or generate the `.tex` with a small script when there are many numbers. To make **both**
formats, build the pptx and generate the `.tex` from the **same** numbers and figure files.

Needs XeLaTeX + latexmk (`texlive-xetex texlive-latex-extra texlive-lang-other latexmk`, or
Overleaf with XeLaTeX). If TeX is not installed, say so and give the install/compile commands;
do not look for other workarounds.

## Template compliance is mandatory (no exceptions)

A deck that does not follow the template is the biggest failure of this skill, so:

1. **Always start with `bash ~/.claude/skills/academic-slides/scripts/new_talk.sh slides <file-name>`**:
   it copies the exact theme and the two logos into the slide folder and creates the `.tex` from
   `example.tex`. Do not write your own preamble, do not create a theme/color/font, do not use another
   `\usetheme`, `\definecolor`, `\setbeamercolor`, `\setbeamerfont`, `\setmainfont`. Only
   `\usepackage` math/figure/table packages.
2. Every frame uses the theme's blocks (see "Fixed layout frame" below): `\begin{frame}{Title}{Eyebrow}`,
   `\source`, `takeaway`, `card`, `\collabel`, `airatable`, `\flow`, `\statustag`, `\keynumber`,
   `\thanksframe`. **Never type `\fontsize`**: font sizes come only from the theme. If a new kind of
   block is needed, ask the user; do not invent one.
3. If `assets/` is missing (incomplete skill install) or `new_talk.sh` reports an error, **stop and
   tell the user** (re-clone the skill repo); do not fall back to another theme, because the slides
   would not match the template.
4. Before reporting done, run `python ~/.claude/skills/academic-slides/scripts/check_beamer.py
   slides/<file>.tex --build` and fix every `ERROR`. The check catches: another theme, own colors/fonts,
   a modified theme/logo, `\fontsize` in the body, more than 5 bullets, a missing `\thanksframe`,
   compile errors, Overfull boxes; and (from the PDF) too many distinct font sizes, text larger than the
   slide title, slides whose content stops too high and leaves the bottom empty.
5. If the project has its own `.claude/skills/academic-slides` (an old copy), it shadows the one in
   `~/.claude/skills`; tell the user and use the one in `~/.claude/skills`.

## Template

- **PowerPoint**: `assets/lab_template.pptx`. White slide master, HUST and AiRA Lab logos top right,
  no sample slides. If the project has `template/lab_template.pptx`, that file takes priority. Every slide
  is built on the **Blank** layout from text boxes, rounded cards and tables; do not use the
  placeholders of other Office layouts, because they carry other colors and fonts.
- **Beamer**: copy the whole `assets/beamer/` folder (theme + two logos + `example.tex`) into the slide
  folder and start from `example.tex`. The theme redraws the layout of the pptx file: 16:9, logos in
  the same place, the same palette and corresponding font sizes.

Do not choose colors or fonts yourself. Use exactly these values (both formats have them built in):

| Element | Convention |
|---|---|
| Font | Arial (Beamer: Arial if installed, otherwise Liberation Sans / TeX Gyre Heros) |
| Slide title | 30 pt bold, color `1B1F24`, one line (about 42 characters), must not run under the logos |
| Eyebrow (section label above the title) | 12 pt bold, uppercase, letter-spaced, accent `1F5A96`, e.g. `03 · KẾT QUẢ` |
| Body | 16–20 pt, color `4A505C`; left/right margin 54 pt; content area y = 140 → 490 pt |
| Footer | 11 pt, color `6B717C`: source or note on the left, page number on the right |
| Card | fill `F3F5F8`, rounded, no border, no shadow |
| Takeaway (key message box) | fill `D3E2F1` (one step darker than the card, so the conclusion box is not mistaken for a card), bold text `1B1F24` |
| Table | header fill `E8EDF2`, horizontal rules `D3DAE2`, no vertical rules; the user's own result row filled `EAF1F8`, accent text |
| Accent color | only one, `1F5A96`, used sparingly: eyebrow, key numbers, the row to highlight |

## Fixed layout frame (Beamer): every slide is the same where it should be

The "even" look of a deck comes from each thing always sitting in the same place and from only a few
font sizes. The theme locks these; your job is to use the right block and not adjust by hand.

- **Equal left/right margins** (exactly the margins of the GraphFES proposal: 54 pt on a 960 pt page =
  9 mm on 160 mm; the proposal's body measures 9.0 → 150.8 mm): everything (eyebrow, title, cards,
  figures, tables, diagrams, takeaway, footer) starts at x = 9 mm and ends at x = 151 mm on the 160 mm
  page. The theme turns on `onlytextwidth` for `columns` (Beamer's default lets columns overhang the
  margins by 3 mm on each side, which makes the body look "wider" than the title and takeaway); the
  columns inside one `columns` should add up to 0.93–1.0 `\textwidth`, and the remainder is spread evenly
  as gaps between columns. An `airatable` is always exactly as wide as the column that holds it. Check by
  exporting images and measuring the left/right edge of the body against the takeaway, or by drawing
  vertical lines at 9 and 151 mm over the page image.
- **Vertical frame:** eyebrow → one-line title → content starting right under the title, **top**
  aligned → `takeaway` **pinned to the bottom** of the text area (same y on every slide) → footer.
  `takeaway` goes at the top level of the frame (not inside `columns`), at most one per slide, and last.
  A slide that needs no conclusion drops the takeaway, but its content must still reach about 80% of the height.
- **Closed font scale** (Beamer units; ×2.1 ≈ pt of the pptx file), measured from the GraphFES proposal
  (title 33, body 12.7, card label 14, takeaway 15.3, caption 10.7 on a 960 pt page) and scaled to the
  Beamer page: title 14.2 · takeaway 9 · `\keynumber` 12.5 · card heading 8 · **body = card text 7.2**
  (default) · `\smalltext` 6.5 (symbol notes, secondary text) · caption 6 · `\collabel` 5.7 · footer 5.2.
  The title page and `\thanksframe` are exceptions (19). Use no other size. Needing smaller text means the
  slide has too much text: split the slide or cut words.
- **Two hierarchy rules (requested by the user):** (1) inside a card, body text is **never larger than the
  card heading** (the theme locks it: heading 8 bold, body 7.2; do not put `\large` or `\keynumber` in a
  card); (2) **no text on a slide is larger than the slide title**, big numbers included;
  `check_beamer.py` warns on a violation. The `takeaway` sentence stays at 9 pt; do not enlarge it to the
  proposal's size.
- **Figures and diagrams:** every content slide should have a figure or diagram when the content has
  structure (process, architecture, relations, comparison), but only when it helps understanding, not
  spread evenly. Priority: the original figure from the paper; a block diagram / flowchart / mini graph
  drawn in TikZ with the theme's styles (`[airadiag]`, `abox`, `abox hl`, `adot`, `aarrow`; see
  `example.tex`) or `\flow`; when only a "row of boxes with arrows" is needed use `\flow`. A diagram with
  text or symbols is never AI-generated. Text in a diagram ≤ 6.5 (already set in the styles), at most 6
  boxes per diagram; put a `\newcommand` that uses `#1` in the preamble, never inside a frame.
- **Available blocks:**

| Block | Use for |
|---|---|
| `\collabel{Column label}` | small uppercase accent label above each column / figure / table (two columns: one label each) |
| `card` | 2–3 cards side by side in `columns`; short card heading, body ≤ 30 words |
| `airatable` | table exactly as wide as its column: `\begin{airatable}{lYYY}` (`l` fits the content, `Y` text column sharing the slack, `R` right-aligned number column, `L{22mm}` fixed width); with only `l`/`r` the slack becomes white gaps in the header band. `\hdr \hc{A} & \hc{B} \\ \midrule`, the user's own row `\hit`, best value `\best{..}`; end every row with `\\` |
| `\refhead{..}` `\refitem{..}` | reference slide: groups and entries (see rule 13) |
| `\flow{Step 1,Step 2,Step 3}` | process / architecture as a row of boxes joined by arrows (no commas inside a box) |
| `\statustag{Dự kiến · chưa chạy}` | top-right label for unverified, proposed, or out-of-the-source-paper material |
| `takeaway` | one sentence the audience must remember, pinned to the bottom |
| `\keynumber{3,31 nm}{meaning}` | main number with a one-line explanation (12.5 pt, smaller than the slide title); stack 2–3 numbers in a column |

- Tables: column headers carry the unit and the better direction (↑/↓), the best number of each
  column/row uses `\best`, status is written in words ("Đạt", "Không đạt"), not by color alone.
- Spacing between blocks and card padding are set by the theme; do not add large `\vspace` to "align" things.

## Images, video and equations: prefer real sources

A scientific slide must show exactly what was done or read, so:

1. **AI-generated images are the last resort, used sparingly and only when really needed** (see
   "AI-generated images" below). Image models invent details (text, labels, symbols, structure, wrong
   physics), so result images, plots, numbers, equations and diagrams with text are **never** AI-generated.
2. Get figures in this order of priority:
   - **Figures and videos of results already in the project folder** (`outputs/`, `results/`, `figures/`,
     `.png/.pdf/.gif/.mp4` files). The footer names the presenter; the result folder goes in the notes (rule 5).
   - **Figures from the paper being presented or from reference papers**: crop directly from the PDF
     (e.g. `pdftoppm -r 300 -f N -l N` then crop, or PyMuPDF), keep the content unchanged, write
     `Nguồn: Author et al., Journal` (see rule 5).
   - **Figures drawn by script** from real data or simple diagrams: matplotlib for plots, TikZ or
     matplotlib patches for block diagrams. Keep the script next to the slide file so the figure can be redrawn.
   - **Figures found on the web** (the authors' page, the paper, Wikimedia Commons, a manufacturer's
     page...): take the original image, write `Nguồn: Author/organization, where published` and put the link
     in the speaker notes; prefer images with a reuse license.
   - **AI-generated images**: only when the sources above have no suitable figure (see below).
3. **Explanatory illustrations drawn by script are allowed and encouraged** when a slide is hard to
   understand from text alone: a process diagram (e.g. data → processing → metric), a plate/domain with
   boundary conditions and loads, a comparison of two approaches, a timeline. Draw with matplotlib
   (patches, arrows) or TikZ at the real size on the slide, text ≥ 13 pt, colors following the paper's
   convention; small images inside (e.g. a design) come from real results. The caption says `Hình minh họa`
   and the source of the data used in it; keep the script. Do not draw something that looks like a result
   without data. If no suitable result figure can be found, leave an empty frame labeled
   `[Hình: nội dung cần có]` and say so in the final report; do not create a substitute result figure.
   **AI-generated images.** Use only after searching the project, the references and the web with no
   suitable figure, and when the slide truly needs an image to be understood (e.g. an application
   background image: a composite wing, a robot, a structure). Only a few such images per talk. When used:
   - only for background/concept images; never for results, data, plots, equations, or diagrams with text;
   - look at the image carefully before using it: drop images with meaningless text, wrong labels, wrong
     structure or phenomena;
   - the footer says `Hình minh họa (AI tạo)`, the prompt and tool go in the speaker notes;
   - say in the final report which slides use AI images so the user can review or replace them with real photos.
4. **Result videos**: pptx uses `video(slide, "x.mp4", poster="frame.png", ...)`; the poster is an
   existing frame or one extracted with `ffmpeg -i x.mp4 -frames:v 1 frame.png`. A GIF is embedded with
   `figure()` and PowerPoint plays it in slideshow mode. Beamer does not play video reliably in every PDF
   reader: put a poster frame and link to the video file with `\href`.
5. **Result figures must be readable from the back of the room.** A paper figure is drawn for 183 mm
   with 5–7 pt text; placing a whole multi-panel figure on a slide leaves text at about 4–6 pt and
   images as small as stamps. Therefore:
   - **Pick the standout results**: 1–4 cases that say exactly what the title says (e.g. the best case,
     the worst case, the case that shows the difference most clearly). Put the numbers of the other cases
     in the caption or notes.
   - **Prefer redrawing from data at the real slide size**: `fig = plot_figure(w, h)` creates a figure of
     exactly w × h pt, `plot_axes(fig, x, y, w, h)` places the axes; text 13–14 pt, lines 2 pt, markers
     7 pt; then `figure(slide, png, w=w, h=h)` places it 1:1. Write the main number (error, ΔJ, ...) right
     under each image at 12–14 pt instead of the paper's small text lines. Keep the plotting script.
   - If it cannot be redrawn (a figure from a reference paper, an experiment photo), **crop exactly one panel**
     with `crop_pdf(pdf, page, box, out)` and enlarge it; if text inside the panel is still smaller than
     about 11 pt, crop that text away and rewrite it in a text box.
   - Place a whole figure only when it is a diagram (overview, architecture) and the text is still legible at
     slide size.
   - **Figure size consistent across slides**, not too big or too small: a figure takes about one half to
     two thirds of the content area, leaving room for text. Use the two standard layouts of `slides_lib`:
     `FIG_WIDE` (full-width figure, about 245 pt high, then the caption and a one-line conclusion box) and
     `FIG_LEFT` (figure on the left 520 pt wide, `TEXT_RIGHT` on the right for 2–3 bullets or a conclusion
     box). When redrawing from data, create the figure at the layout's size (e.g. `plot_figure(852, 245)`).
     `check_deck.py` warns when a figure takes too much room or is much bigger/smaller than the other slides.
   - Colors in the figure **keep the colors of the original figure in the paper** (e.g. DPNN blue, FEM
     orange), do not change them to the slide accent, so the audience sees the same color for the same
     method on the slide and in the paper. Use **nameable** colors (`PLOT_COLORS`), one meaning per color, so
     captions and speech can refer to them: "the blue line is DPNN".
6. **Equations must have the right symbols and a source.** Copy from the paper or manuscript, keeping
   the source's symbols (italic for variables, upright for descriptive subscripts like $V_\mathrm{f}$,
   bold vectors/matrices as in the source). Define every symbol on the slide itself. Do not write an
   equation "to make sense"; where unsure, mark `[kiểm tra]` and tell the user.
   **Equations must be editable**: in pptx, `equation(slide, latex, png)` creates a real PowerPoint
   equation (Office Math, editable in the Equation Editor) from a LaTeX string, and
   `math_text(slide, lines, png)` writes lines of symbol definitions with inline `$...$` formulas, also
   editable. Both need pandoc (`apt install pandoc` or `pip install pypandoc_binary`); the PNG file is
   only a fallback image for viewers without Office Math (LibreOffice, preview images). Do not insert
   equations as images. In Beamer, write LaTeX directly.

## Content rules (and why)

1. **The title is a short conclusion sentence** ("Thêm ràng buộc vật lý giảm sai số 40%"), not a topic name
   ("Kết quả"). The audience reads the title first; reading only the titles should convey the flow of the
   whole talk.
2. **One point per slide.** Two points mean two slides.
3. **At most 5 bullets, each under 12 words; a card (`card`) at most about 30 words.** A slide is not a
   reading text: put long explanations in the speaker notes (`notes()`); prefer figures, tables and
   equations over text. But **every slide has a little text saying what the slide wants to say**: 1–3 short
   lines (a bullet next to the figure, or a conclusion sentence). A slide with only a figure and a caption
   leaves someone re-reading it after the meeting not knowing where to look.
4. **Black/gray text on white, one accent color** (colors in data plots follow item 5 above). No
   gradients, no decorative images, no clip-art.
5. **Every figure has a caption and a source**: `Hình N. What the figure shows (unit, conditions).`, with
   alt text. The footer line `Nguồn: ...` is **short, names only**, no paths. For paper reading add the
   location in the paper (`· Fig. 3`, `· Table 2`, `· Mục 4.1`) so the audience can look it up:
   - The presenter's own results (the project's result folder): `Nguồn: Nguyen Van A`.
   - From a manuscript being written: `Nguồn: Nguyen Van A et al., Manuscript` (first author of the manuscript).
   - From a published paper: first author and journal, `Nguồn: Zang et al., Nature`.
   - An explanatory figure drawn from the user's own data: `Hình minh họa · Nguồn: Nguyen Van A`.
   Names are written English style, without diacritics (`Nguyen Van A`), as on the paper.
   If the name is unknown, leave `[Tên người trình bày]` / `[Tác giả]` and say so in the final report; do
   not guess a name from an email, account or folder. The result folder, files and plotting scripts go in
   the speaker notes (`Dữ liệu: ...`) so they can be traced. Numbers always carry units; table headers give
   the unit and the better direction (↑/↓).
6. **No slide transitions or animation**, unless the user asks.
7. **Prefer figures, just enough text.** A result slide has a figure or video, one caption sentence with
   the main number, and the slide's conclusion **in a box** (`takeaway()`, light accent fill).
   For a group report the opening takes only 2–3 slides (context, model, equation) and then goes to the
   results. Include only the results the user mentioned.
8. **At most one main equation per slide**, centered (pptx: `equation(..., x=(960 − w)/2, w ≈ 500–700,
   h ≈ 60–70)`), with the symbols defined right below using `math_text()`.
   **Equation size 22–26 pt, never above 28 pt** (always smaller than the 30 pt title); `equation()`
   refuses a larger size and `check_deck.py` reports an error. Symbol definitions 16 pt. In Beamer the
   equation uses the body font size (no `\Large`, `\huge`).
9. **Do not invent numbers, author names or sources.** If information is missing, leave `[Tên]`, `[Ngày]`
   and say so in the final report. Numbers must be read from the result files, not from memory.
   **A conclusion is never stronger than its evidence.** If the project has a conclusion table (a claim
   registry, e.g. `CLAIMS.md`: each claim with status, numbers, source file, limits), then titles,
   takeaways and numbers on the slides come from it, keeping its scope and conditions; a claim marked
   "not established" or "rejected" must not be presented as a result. Without such a table, self-check:
   every conclusion-style title must point to the result file that proves it. In particular:
   - Clearly separate "verified" from "planned / running / unverified" (write it on the slide, e.g.
     `(dự kiến)`).
   - Compare two methods only with the same metric and the same evaluation conditions; when comparing time,
     state each side's hardware.
   - One seed, one case or one run is said to be one; with statistics over several runs use the statistics
     (mean ± standard deviation, min–max range).
10. **Keep negative results and limits.** Failed cases, results worse than the baseline and the method's
    limits are presented as results (at least one slide or one box on the conclusion slide), not dropped to
    make the story prettier. The audience trusts the positive part more when the negative part is stated
    plainly.
11. **You may fetch extra figures/numbers from the project** when the user gives only a few ideas, provided
    every extra item has a source path and is listed separately in the final report for the user to review.
12. **Title page** states the meeting name and date exactly as the user wrote them (e.g.
    `ORIGAMI TECHNOLOGY MEETING · 26/12/10`), and the presenter's name with affiliation
    (`presenter="Nguyen Van A · AiRA Lab, Đại học Bách khoa Hà Nội"`). Ask the user for these three items
    in step 1 of the workflow; do not guess a name from an email, account name or folder name.
13. **The reference slide comes before the thank-you slide, and the thank-you slide is always last**
    (`thanks_slide()` / `\thanksframe`). The thank-you slide reads "Cảm ơn đã lắng nghe!" (works for any
    audience; no "thầy cô", "các bạn" addressing) with the line "Câu hỏi và thảo luận"; add an email or
    website only if the user gives one. An English talk uses "Thank you for your attention" / "Questions".
    The reference slide (papers, figure sources, related methods) follows the GraphFES proposal: two
    columns, groups with `\refhead{..}`, entries with `\refitem{..}` (a `columns[t]` frame, the footer says
    where the full list is). Every talk that cites or takes figures from outside sources must have this
    slide; `check_beamer.py` warns when it is missing. List only works that were read or used, copied
    exactly from the source paper's own bibliography; never invent page numbers or years.

## Talk structure (12–15 slides for 15 minutes, about 1 minute per slide)

1. Title page
2. Context and problem (1–2 slides)
3. Research gap: what is missing, why it matters
4. Goal and contributions (at most three, one sentence each)
5. Method: one diagram and one main equation
6. Results: one slide per main result, the title answering "so what?"
7. Conclusion and next steps (take-aways, limits, upcoming work)
8. References
9. Thank-you slide (always last)

A longer talk (thesis defense, 30–45 minutes) adds slides in items 5–6; do not pack in more text.

## Paper reading: how to present the content

Learned from the group's reference decks (`Lab/Template/PointZero_paper_reading.pptx`,
`GraphFES_DNA_Research_Proposal.pdf`). A flow of 12–15 slides:

1. **Title page**: eyebrow with the venue (`PAPER READING · NeurIPS 2026 · Oral`), paper title, author
   list, affiliation, links (arXiv, project page, code), presenter and date. The notes of slide 1 state the
   flow of the talk (e.g. "I go through 6 parts: …").
2. **Motivation**: 3 cards (why this problem is hard, who did what) and the paper's central question,
   in quotation marks.
3. **Research gap**: a table `Approach | Representative | Limitation`, ending with a takeaway that states
   exactly the gap the paper fills.
4. **Main idea**: the paper's overview figure + three cards `INPUT / OUTPUT / WHY IT MATTERS`.
5. **Contributions**: three numbered cards 1, 2, 3, with a line "evaluated on: …".
6. **Method**: architecture diagram (cropped from the paper or `\flow`) + cards explaining each component;
   one slide per main equation; data/dataset gets its own slide with big numbers (`\keynumber`).
7. **Results**: one slide per main table/figure; the title is the conclusion ("Vượt mọi baseline trên cùng
   dữ liệu"), the best value in bold accent, and **one line on the evaluation protocol** (same data?
   baselines retrained? mean or best sample?).
8. **Three-column conclusion**: `Take-aways` · `Hạn chế (tác giả nêu)` · `Câu hỏi cho nhóm` (one question
   tied to the group's research direction; if unknown, leave `[bài toán của nhóm]`).

**Critical reading.** The presenter does not only summarize: in the notes, every result slide has one
sentence "where to ask questions" (is the baseline fair, which number is an oracle, are the authors in the
same group as the baseline). What the paper has not proven is said to be unproven.

**Speaker notes** are written in full sentences as speech (3–6 sentences per slide), not bullet points.
In Beamer put `\note{...}` inside the frame; to export the notes as a PDF add
`\setbeameroption{show only notes}` before `\begin{document}` and recompile.

## Workflow

1. **Ask the user before making slides** (once, in a single question), except for what they already gave
   in the request:
   - the **meeting title** (e.g. `ORIGAMI TECHNOLOGY MEETING`, `Họp nhóm AiRA Lab`),
   - the presentation **date**,
   - the **presenter's name** (without diacritics, English style, e.g. `Nguyen Van A`); if the deck uses a
     manuscript, also ask for the manuscript's first author,
   - (the default format is a PDF from LaTeX; ask only if they mention PowerPoint.)
   Do not build the file before you have these: they appear on the title page and in the `Nguồn` line of
   almost every slide. If the user wants to leave them blank, use `[Tên buổi họp]`, `[Ngày]`,
   `[Tên người trình bày]` and repeat that in the final report.
   Also **read the inputs**: outline, paper, report, data, existing figures. For simulation or experiment
   results, find the figures, videos and tables in the result folder yourself before asking. If there is a
   conclusion table (`CLAIMS.md` or similar), read it first (rule 9).
2. **Propose an outline and wait for the user's approval.** Each line has a number, a conclusion-style
   title, and what goes on the slide (which figure, from where; which table; which equation). Do not build
   the file before approval: editing an outline is much faster than editing slides.
3. **Build the file** `slides/YYYY-MM-DD_report-name.tex` (default; `.pptx` only on request) (today's
   date, name without diacritics, joined by hyphens).

   **PowerPoint** (needs `python-pptx`, `pillow`, `matplotlib`; if missing, create a venv and `pip install`):
   ```python
   import os, sys
   sys.path.insert(0, os.path.expanduser("~/.claude/skills/academic-slides/scripts"))
   from slides_lib import *
   prs = open_deck()            # the project's template if there is one, else assets/lab_template.pptx
   title_slide(prs, tag="HỌP NHÓM · [Ngày]", title="...", authors="...", affiliation="...",
               presenter="[Tên người trình bày] · AiRA Lab, Đại học Bách khoa Hà Nội")
   s = content_slide(prs, "03 · KẾT QUẢ", "Conclusion sentence",
                     "Nguồn: [Tên người trình bày]")
   figure(s, "results/fig.png", caption="Hình 1. ...", alt="...")
   # other blocks: bullets, cards, table, equation, takeaway, big_number, video
   # result figure redrawn at the real slide size: fig = plot_figure(852, 280); ax = plot_axes(fig, 60, 30, 780, 200)
   # (colors from PLOT_COLORS); or crop_pdf(...) to cut one panel
   notes(s, "Speech for the presentation ...")
   thanks_slide(prs)
   save(prs, "slides/2026-01-31_report-name.pptx")
   ```
   The parameters of each block are in the docstrings of `slides_lib.py`. Two-column layout: put
   `figure(..., x=, w=)` next to `bullets(..., w=)`.

   **Beamer**: copy `assets/beamer/*` into the slide folder and edit from `example.tex`. Each frame looks
   like `\begin{frame}{Conclusion sentence}{03 · Kết quả}` (the second argument is the eyebrow) with
   `\source{...}` for the footer. Available blocks: `takeaway`, `card`, `\keynumber`, `booktabs` tables
   (highlight your own row with `\rowcolor{airaTint}`), `\thanksframe` at the end. Figures are inserted
   with `\includegraphics` from existing files or files drawn by a script.
4. **Check.**
   - pptx: `python ~/.claude/skills/academic-slides/scripts/check_deck.py <file.pptx>`. Fix every
     `ERROR` (layout, font/color outside the palette, effects, more than 5 bullets or a bullet of 12 words
     or more, a figure without caption/alt text, a missing source footer, a title running under the logos)
     and weigh each `WARN` (too much text on a slide, a long title, a box overflowing into the footer, a
     last slide that is not the thank-you slide). If LibreOffice is available, export to images to look at
     the layout; if not, say plainly that it was not checked visually.
   - Beamer: `latexmk -xelatex <file.tex>`, fix every error and `Overfull` warning, then look at the PDF
     pages on one contact sheet (e.g. `pdftoppm -r 40 -png talk.pdf p`, then tile 4×4 with PIL), opening
     only the pages that look wrong.
   - Content check (both formats): compare every number on the slides against the source file named in
     the notes; reread the titles and takeaways, and any sentence stronger than the evidence (or stronger
     than the matching line of the conclusion table) gets its wording fixed, not its number. A passing layout
     check does not mean the content is right: report the two separately.
5. **Short report** to the user: number of slides, the file path, the points they need to decide (remaining
   `[...]`, missing figures, numbers or equations needing confirmation, slides cut, items fetched on your own).

## Notes

- Text must fit in its box; text boxes do not shrink. The title box by default fits only **one line**: at
  30 pt, 754 pt of width holds about 40–45 characters, so shorten the sentence instead of lowering the font
  size. `check_deck.py` measures text with the real Arial font and reports an `ERROR` when a title does not
  fit. Body text is not smaller than 14 pt (caption 12 pt).
- Arial lacks some math characters (overbar on V̄, subscript ₀, superscript ˢ): in a text box rewrite the
  sentence in words, and write symbols with `math_text()` (Office Math, Cambria Math font).
- The conclusion slide only repeats results already shown and adds no new claims; the study's limits are
  stated plainly, next to the next steps.
