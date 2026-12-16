---
name: paper-figures
description: Build, redraw or propose multi-panel figures for the user's journal papers in their house style - 183 mm wide PDF, Arial with fixed font sizes, bold panel letters a, b, c, aligned subfigures, units on every axis. Use this whenever the user asks to make, assemble ("ghép"), redraw, resize or fix a paper figure, to combine subfigures/results into a figure, to export figures for a manuscript, or to suggest which figures a paper should have - even if they only say "vẽ hình cho bài báo", "ghép kết quả thành figure" or name a figure number.
disable-model-invocation: true
---

# Paper figures in the user's house style

The user assembles every result figure of a paper from several small subfigures that all belong to
one experiment (e.g. the proposed method vs a baseline for the same load case, then that case's convergence curves). This
skill reproduces that by drawing every panel from the saved data into ONE matplotlib canvas whose
size is fixed in millimetres, instead of pasting separately exported images. Drawing from data is
what keeps fonts at their true size and lets columns and rows line up exactly.

Reference figures the user made by hand (look at them before a new layout, if present):
`figures/*.png` in the paper folder.

## House style (fixed unless the user says otherwise)

| Element | Rule |
|---|---|
| Figure width | **183 mm exactly** (full page width). Every row of subfigures spans this width. |
| Figure height | As needed, at most ~3/4 of a page (`figkit.MAX_HEIGHT_MM` = 220 mm). Split the figure if more is needed. Journals set their own limits for width and maximum height: once the target journal is known, read its artwork guidelines and pass its limit to the checker (`check_figure.py --max-height <mm>`, `Canvas(max_height_mm=...)`); report every figure over the limit. |
| Font | Arial, regular (not italic, not bold) for all text except panel letters and math symbols. |
| Math symbols | Quantity symbols in italic, as in the manuscript: *J*, *V*<sub>f</sub>, *θ*, *E*<sub>1</sub>, *x*. Upright: descriptive subscripts (the f in *V*<sub>f</sub>, "min", "max"), units, numbers, words (Iter, Time) and function names (sin, exp). In matplotlib write them as mathtext: `'$J$ = 0.019 N·m'`, `r'$V_\mathrm{f}$'`, `'$θ$'` (Unicode θ inside `$...$` keeps Arial; `\theta` may switch to another font). |
| Axis names | 7 pt, always with the unit in parentheses: `Time (s)`, `Compliance (N·m)`. Dimensionless quantities get no unit (`Iteration`, `Volume fraction`). |
| Tick numbers | 6 pt |
| Labels inside a subfigure (legend or annotation inside a plot) | 5 pt, in the same light-gray rounded frame as the shared labels outside (`use_style()` frames every `ax.legend`; for a text label use `ax.text(..., bbox=figkit.LABEL_BOX)`), so they stand apart from the data. Place the frame where it covers no data. |
| Shared labels outside the subfigures (e.g. one legend row for the whole figure) | 7 pt, inside one light-gray rounded frame (`legend_row` draws it), so the labels do not float on the page |
| Text lines under image panels (result values such as *J*, Iter, Time) | 7 pt |
| Panel letters | a, b, c ... lower case, **Arial bold 8 pt**, top-left corner of each subfigure. |
| Subfigure titles | None by default. Add a short one (7 pt) only when it makes the panel easier to read, e.g. method names over compared columns or the case of a plot ("Isotropic, SSSS"). **Every subfigure or column title sits LOWER than the panel letters, never on their line**: the bold letter stands alone in the corner and the title's top is `TITLE_DROP` = 2.4 mm below the top of the letter, the same in every figure of the paper. Use `cv.subfig_title(x, y_letter, s)`; it returns the y where the plot or image under it starts (`y_letter + TITLE_BELOW`). A header row of column titles over a grid gets the first row's letter at the header's level, so the titles still sit lower than it. Row titles written vertically on the left are not affected. |
| Schematic figures (overview, workflow, model architecture) | All text inside boxes, next to arrows and on drawings is 7 pt (not 5 pt) - these figures are read for their text; panel titles 7 pt, panel letters bold 8 pt. Make boxes big enough for 7 pt rather than shrinking the font. |
| Output | PDF (vector, fonts embedded as TrueType, images inside rasterized at 600 dpi). |
| Plot frame | Result plots (curves, bars, scatter) show only the left and bottom axes: **no top and right spines**, so the frame does not box in the data (`use_style()` sets this). Keep a right spine only where it carries a second y-axis (`twinx`), and then drop the left one on that twin. Image panels (density fields) have no axes at all. |
| Alignment | Panels in the same row share top and height; panels in the same column share left edge and width; axes boxes of plots in a column line up even when their tick labels differ in width. |

Why fixed sizes: the journal prints the figure at 183 mm, so a font chosen at that size is the size
the reader sees. Scaling a figure afterwards changes every font, which is why the old figures were
rebuilt by hand.

## Tools

`scripts/figkit.py` (import it with `sys.path.insert(0, '<this skill>/scripts')`):
- `use_style()` - Arial, the sizes above, `pdf.fonttype=42`. Warns if Arial is missing.
- `Canvas()` - 183 mm wide figure. `cv.axes(x, y_top, w, h)` places an axes box in mm measured
  from the top-left corner; `cv.text(...)`, `cv.panel_label('a', x, y)`; `cv.save('fig.pdf')` sets
  the height from the content, saves at the exact page size and runs the checker.
- `columns(n, gap, left, right, weights)` - x positions and widths of n columns that add up to 183 mm.
- `cv.subfig_title(x, y_letter, s, ha)` - a 7 pt subfigure/column title set `TITLE_DROP` mm lower than the panel letters; returns where the content below starts. (`panel_title` is the same, kept for older scripts.)
- `legend_column(cv, x, y, items)` - the same framed legend as one column, to fill an empty corner (e.g. below a single image) instead of adding a row under the figure.
- `legend_row(cv, y, items)` - one centred legend line (7 pt) shared by the whole figure, placed outside the panels.
- `LABEL_BOX`, `FRAME` - the frame style of all label blocks; pass `bbox=LABEL_BOX` to a text label inside a plot.
- `SIZE`, `LW` - the house sizes, use them instead of literal numbers.

`scripts/check_figure.py fig.pdf ...` - checks width = 183 mm, height limit, every font Arial and
embedded, and writes `fig_preview.png` (200 dpi). It runs automatically from `Canvas.save`.

## Workflow

1. **Understand the experiment** the figure shows: which runs/cases, which quantities, where the
   data files are (arrays, CSV histories, JSON metrics). Read the values from the result files; do
   not retype numbers.
2. **Plan the panels** before drawing: list a, b, c ... with what each shows and how it relates to
   the others (same case, same scale, same colours). Keep related panels next to each other and use
   one shared legend instead of repeating it.
3. **Plan the grid in mm.** Choose column widths with `columns()` so each row sums to 183 mm.
   Reserve room outside each plot box for its labels: about 9-11 mm on the left for 6 pt tick numbers
   plus a 7 pt axis name, about 7 mm below for ticks plus axis name, 3.5 mm above a panel for its
   letter. Images keep their true aspect ratio (set the box height from the width).
4. **Draw from data** into the canvas. If a subfigure only exists as an image/PDF exported at another
   size, re-export it from its data at the final size rather than scaling it, so fonts stay correct.
5. **Save as PDF** with `cv.save(...)`, never with `bbox_inches='tight'` or `tight_layout()` (both
   change the page width).
6. **Look at the preview PNG** (open it) and fix overlaps, clipped text, misaligned boxes, empty
   space, unreadable labels. Re-run until the check prints OK and the preview looks right.
7. **Check the science, not only the layout**: compare one or two numbers printed in the figure
   (values under images, annotated points, axis ranges) with the result file they came from, and
   read the caption against the evidence (next section). A figure can pass `check_figure` and still
   say something wrong.
8. Report to the user: file paths, size of each figure, anything that deviates from the house style
   or any value choice they should confirm. Report layout checks and content checks separately.

## Evidence and integrity

A paper figure is evidence, so its message can be no stronger than the data behind it.

- **Data, analysis and drawing stay separate.** Experiments write result files; analysis scripts
  turn them into metrics files; the figure script only reads saved files and draws. Restyling or
  resizing a figure must never rerun an experiment or retrain a model. Keep one script per figure
  (or one script with an option per figure) next to the results, so every figure can be redrawn.
- **One style source.** All figures of a paper import the same style module (`figkit`); do not
  copy sizes or colours into each script. A style change is made once and every figure redrawn.
- **Same numbers everywhere.** Values printed in a figure come from the same metrics file as the
  paper's tables. If the project keeps a claim registry (a table of claims with status, numbers,
  sources and limits, e.g. `CLAIMS.md`), the figure's message and caption must match a claim in it
  and keep its limits; a claim marked not established or refuted is not shown as a result.
- **Fair comparisons.** Compared methods are evaluated with the same metric under the same
  conditions, and the caption says which (e.g. "both designs evaluated on the same reference model").
  Timing plots name the hardware of each method.
- **Do not hide what went wrong.** Failure cases and cases where the proposed method is worse stay
  in the figure set when they are part of the results. If a figure shows a selected run (one seed,
  one case), the caption says how it was selected and where the statistics are.
- **Image integrity.** Result images (fields, photos, micrographs) may only be cropped or changed
  as a whole (same colour map and limits for all compared panels). No local retouching, no
  splicing that is not marked by a gap or line, no AI-generated or AI-edited result images.
  Illustrations are drawn by script and are recognisably drawings.
- **Captions** say what is shown, under which conditions (case, parameters, run or seed) and how
  the plotted numbers were computed; they do not add claims the panels do not show.

## Schematic figures (overview, architecture)

These show how the method works, not what it achieved. Keep them free of result data: no J values,
iteration counts, run times, specific fibre angles, volume fractions or layer widths (hyper-parameters
belong in the parameter table of the paper). Use symbols instead (θ<sub>1</sub>, θ<sub>2</sub>, ...,
h<sub>k</sub>, N<sub>ρ</sub>). Result images may appear only as illustrations (e.g. density snapshots of
one run) without iteration labels or captions that invite reading them as results; if a sequence of
snapshots is drawn as a loop, do not number them, because a closed loop of numbered states is
contradictory. Use the paper's colour scheme consistently with the result figures: a colour that
means a method in the result figures (e.g. orange = the baseline method) must not mark a different part of the
schematic. Draw the schematic with matplotlib patches/arrows on mm axes (no generated images).
An overview that reads as one diagram (input -> loop -> output) gets no panel letters at all; its
part titles then sit at the top. Use letters only when the text refers to parts separately (e.g. an
architecture figure with a loop and two network details).

## Proposing figures for a paper

When the user asks which figures a paper should have, give for each figure: its message in one
sentence, the panels (a, b, c ... with content), the grid with widths in mm that add up to 183 mm,
estimated height, and the data files it needs. Prefer one experiment per figure, with the comparison
and its supporting curves together.

## Practical details

- Images (density fields, photos): `ax.imshow(..., interpolation='nearest', origin='lower',
  extent=...)`, `ax.set_aspect('equal')`, `ax.axis('off')`; these are rasterized inside the vector PDF.
- Lines 0.8-1.0 pt, axes 0.5 pt, light dotted grid only if it helps reading values.
- Number formats: keep 3-4 significant digits; use the same format for all values in one figure.
- Scientific notation in text: `1.908×10⁻²` (Unicode superscripts) or mathtext `$1.908\times10^{-2}$`.
- Colours: see "Colours that can be named" below.

## Colours that can be named

The text of the paper refers to the figure by colour ("the blue curve", "orange squares mark FEM-TO",
"đường màu xanh lá"), so every colour that carries meaning must be one a reader names the same way
at first sight. Rules:

- Use `figkit.COLORS` (blue, orange, green, red, purple, brown, gray, black): plain hues that are far
  apart. Do not use two shades of one hue for two different things (light blue vs dark blue), nor
  colours sampled from a colormap (viridis, tab20) for categories, because the text cannot say which
  is which.
- One colour = one meaning in every figure of the paper (e.g. blue = DPNN-TO, orange = FEM-TO). Write
  the mapping as a dict in the figure script (`METHOD_COLOR = {'DPNN': 'blue', ...}`) and look colours
  up by name, so the caption and the plot cannot drift apart.
- At most ~5 named colours in one panel; more categories → split the panel or use gray for the
  "other" items (e.g. "gray lines: the other 25 cases").
- Pair each colour with a marker or line style (circle/square, solid/dashed), so the figure still
  reads in grayscale and for colour-blind readers, and the caption can say "blue circles".
- Colormaps for continuous fields (density, stress) are fine; describe them by their ends
  ("black = solid, white = void").
- When proposing or finishing a figure, list the colour ↔ meaning pairs in the report so the user can
  copy them into the caption.

## Fonts

Arial must be installed for matplotlib to embed it. On Linux without admin rights: download the
Microsoft core-fonts package `arial32.exe` (https://downloads.sourceforge.net/corefonts/arial32.exe),
extract it with `bsdtar -xf arial32.exe` (or `cabextract`), copy `Arial*.TTF` to
`~/.local/share/fonts/arial/`, run `fc-cache -f` and delete `~/.cache/matplotlib`. Liberation Sans
is a metric-compatible fallback, but the checker flags it because the journal files will then not
say Arial.
