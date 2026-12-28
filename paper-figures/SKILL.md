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

## Four rules that are easy to forget (the script enforces them)

1. **Grid on** in every plot of values (curves, bars, scatter): light, dotted, under the data. `use_style()`
   switches it on; never write `ax.grid(False)`. Images and fields have none.
2. **Keys and notes go BELOW the subfigures they explain**, never above them:
   `legend_row(cv, None, items_from(ax1, ax2), under=[ax1, ax2])`. An empty corner beside or below a panel
   is also fine (`legend_column`).
3. **No subfigure titles.** The panel letter and the caption describe the panel. A title is allowed only when
   panels look so alike that axis names, keys and the caption cannot tell them apart (same axes, different
   case): then `cv.subfig_title(..., distinguishes='a, b: ...')`. Never `ax.set_title` or `suptitle`.
4. **One colour tone in the whole paper**: only `fk.COLORS`, their tints (`fk.tint`) and the colormaps
   `paper_blue`, `paper_orange`, `paper_div`, `gray`. No matplotlib defaults, `viridis`, `jet`, `tab10` or
   hand-picked hex values.

Draw with `figkit.Canvas` and save with `cv.save(...)`: it checks all four, prints `[house] ERROR ...` and
stops with an error while one is broken. Fix the figure; do not pass `strict=False`, do not call
`fig.savefig` yourself. A deliberate exception needs a reason in the code (`cv.no_grid(ax, reason)`,
`cv.allow_colors([...], reason)`, `cv.allow_cmap(name, reason)`) and is listed in the report. If figures
must be drawn without figkit (another language or tool), check these four by hand and say so.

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
| Shared labels outside the subfigures (e.g. one legend row for the whole figure) | 7 pt, inside one light-gray rounded frame (`legend_row` draws it), so the labels do not float on the page. **Placed below the subfigures they explain** (at their foot), never above them |
| Text lines under image panels (result values such as *J*, Iter, Time) | 7 pt |
| Panel letters | a, b, c ... lower case, **Arial bold 8 pt**, top-left corner of each subfigure. |
| Subfigure titles | **None.** Only to tell apart panels that look the same (same axes, different case or method), with `distinguishes=` saying which. Then 7 pt, and **every title sits LOWER than the panel letters, never on their line**: the bold letter stands alone in the corner and the title's top is `TITLE_DROP` = 2.4 mm below the top of the letter, the same in every figure of the paper (`cv.subfig_title(x, y_letter, s, distinguishes=...)` returns where the plot under it starts). A header row of column titles over a grid gets the first row's letter at the header's level. Row titles written vertically on the left are not affected. Schematic figures may name their parts. |
| Grid | On in every plot of values: major ticks, light dotted `GRID_COLOR`, 0.45 pt, under the data. None on images, density/stress fields and schematics. A twin y-axis does not draw a second grid. |
| Colour tone | One palette for all figures of a paper (see "Colours"). |
| Schematic figures (overview, workflow, model architecture) | All text inside boxes, next to arrows and on drawings is 7 pt (not 5 pt) - these figures are read for their text; panel titles 7 pt, panel letters bold 8 pt. Make boxes big enough for 7 pt rather than shrinking the font. |
| Output | PDF (vector, fonts embedded as TrueType, images inside rasterized at 600 dpi). |
| Plot frame | Result plots (curves, bars, scatter) show only the left and bottom axes: **no top and right spines**, so the frame does not box in the data (`use_style()` sets this). Keep a right spine only where it carries a second y-axis (`twinx`), and then drop the left one on that twin. Image panels (density fields) have no axes at all. |
| Alignment | Panels in the same row share top and height; panels in the same column share left edge and width; axes boxes of plots in a column line up even when their tick labels differ in width. |

Why fixed sizes: the journal prints the figure at 183 mm, so a font chosen at that size is the size
the reader sees. Scaling a figure afterwards changes every font, which is why the old figures were
rebuilt by hand.

## Tools

`scripts/figkit.py` (import it with `sys.path.insert(0, '<this skill>/scripts')`):
- `use_style()` - Arial, the sizes above, grid on, palette as default colour cycle and colormap, `pdf.fonttype=42`. Warns if Arial is missing.
- `Canvas()` - 183 mm wide figure (`schematic=True` for overview / architecture drawings). `cv.axes(x, y_top, w, h)` places an axes box in mm measured
  from the top-left corner; `cv.text(...)`, `cv.panel_label('a', x, y)`; `cv.save('fig.pdf')` sets
  the height from the content, saves at the exact page size and runs the checks (page, fonts, house rules).
- `columns(n, gap, left, right, weights)` - x positions and widths of n columns that add up to 183 mm.
- `legend_row(cv, y, items, under=[axes])` - one framed key line (7 pt) shared by panels; with `y=None` it is put below the axes in `under` (or below everything). It returns the y under the frame: start the next row from there.
  Items: `items_from(ax1, ax2)` (from the `label=` of the plotted data), or `sample_line(colour, ls, marker)` / `sample_patch(colour)` with a text.
- `legend_column(cv, x, y, items)` - the same framed key as one column, to fill an empty corner below or beside a panel.
- `cv.subfig_title(x, y_letter, s, ha, distinguishes=...)` - the rare title; returns where the content below starts. (`panel_title` is the same, for schematics and older scripts.)
- `frame(ax, x, y, w, h, title)`, `flow_arrow(ax, box_from, box_to)` - the outline of a part of a schematic and the arrow between
  two parts (see "Schematic figures"); `cv.save` rejects arrows and frames above 0.75 pt and filled frames.
- `COLORS[name]`, `tint(name, strength)` (fills), `ink(name)` (coloured words), `set_palette('classic')`, `set_palette(blue=..., ...)` - the paper's colours.
- `LABEL_BOX`, `FRAME` - the frame style of all label blocks; pass `bbox=LABEL_BOX` to a text label inside a plot.
- `SIZE`, `LW` - the house sizes, use them instead of literal numbers.

`scripts/check_figure.py fig.pdf ...` - checks width = 183 mm, height limit, every font Arial and
embedded, writes `fig_preview.png` (200 dpi), and says when a PDF was not saved by figkit (then the four
house rules were not checked). It runs automatically from `Canvas.save`.

```python
fk.use_style(); cv = fk.Canvas(); cols = fk.columns(2, gap=14, left=11, right=2); axes = []
for i, (x, w) in enumerate(cols):
    ax = cv.axes(x, 4, w, 36); ax.plot(t, y1[i], color=fk.COLORS['blue'], label='Proposed')
    ax.plot(t, y2[i], color=fk.COLORS['vermillion'], ls='--', label='Baseline')
    ax.set_xlabel('Time (s)'); ax.set_ylabel('Residual'); cv.panel_label('ab'[i], x - 11, 0); axes.append(ax)
fk.legend_row(cv, None, fk.items_from(*axes), under=axes)    # below the panels
cv.save('figure3.pdf')                                       # grid, titles, key position, palette checked
```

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
5. **Save as PDF** with `cv.save(...)`, never with `fig.savefig`, `bbox_inches='tight'` or
   `tight_layout()` (they change the page width and skip the checks). Fix every `[house] ERROR` and read
   each `[house] WARN`.
6. **Look at the preview PNG** (open it) and fix overlaps, clipped text, misaligned boxes, empty
   space, unreadable labels. Also check by eye what the script cannot: grid visible, keys under their
   panels, no title that only repeats the caption, the same tone as the paper's other figures (open them
   side by side). Re-run until the check prints OK and the preview looks right.
7. **Check the science, not only the layout**: compare one or two numbers printed in the figure
   (values under images, annotated points, axis ranges) with the result file they came from, and
   read the caption against the evidence (next section). A figure can pass `check_figure` and still
   say something wrong.
8. **Results folder.** `cv.save` copies each figure that passes (`.pdf` and `.png`) into
   `<project>/final/figures/`, which holds results only, never scripts or data. A figure with an error is
   not copied, so an older copy may remain: fix it and save again. A figure exported any other way is
   copied there by hand.
9. Report to the user: file paths (the copies in `final/figures/`), size of each figure, anything that deviates from the house style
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

These show how the method works, not what it achieved. Keep them free of result data (except headline results in an overview, below): no J values,
iteration counts, run times, specific fibre angles, volume fractions or layer widths (hyper-parameters
belong in the parameter table of the paper). Use symbols instead (θ<sub>1</sub>, θ<sub>2</sub>, ...,
h<sub>k</sub>, N<sub>ρ</sub>). Result images may appear only as illustrations (e.g. density snapshots of
one run) without iteration labels or captions that invite reading them as results; if a sequence of
snapshots is drawn as a loop, do not number them, because a closed loop of numbered states is
contradictory. Use the paper's colour scheme consistently with the result figures: a colour that
means a method in the result figures (e.g. vermillion = the baseline method) must not mark a different part of the
schematic. Draw the schematic with matplotlib patches/arrows on mm axes (no generated images).
An overview that reads as one diagram (input -> loop -> output) gets no panel letters at all; its
part titles then sit at the top. Use letters only when the text refers to parts separately (e.g. an
architecture figure with a loop and two network details). Draw them on `fk.Canvas(schematic=True)`: part
titles (`cv.panel_title`) are allowed there and no grid is required; the palette rule still applies.

**Overview figure (usually Fig. 1).** It gives the general picture of the paper: a reader who sees only this
figure should understand what the paper does, without the details of the method.

- Two levels are enough: the method in about three steps (input -> model -> output), and below or beside it
  what the method is applied to, one small drawing per study.
- Drawings carry the message, with a few words each. Governing equations, solver steps and material laws
  belong in the method section, unless one of them *is* the contribution of the paper.
- Headline results are optional and left out by default, because the drawing should stay calm; offer them, or add
  them when the user asks. Then at most one short line or one small image per study. This is the one exception to
  "no result data" above. Read the numbers from the result files in the script, state the comparison, and do not
  let a good number hide a known mismatch: say it in the caption.
- No "Fig. 2", "Fig. 3" labels in the drawing. They add clutter and go wrong when figures are renumbered;
  the caption can point to the figures.
- Show the core idea so that it can be recognised without the text. For a discretised or reduced model, draw
  the real object, then the mesh with one element of each type highlighted, and next to it each element type
  enlarged with its mechanical symbol (e.g. an axial spring between two nodes, a rotational spring across a
  fold line) and its variable (length, angle). Check in the code where the elements sit before drawing them.
- The same object keeps the same look and colours in all steps, and in the result figures.
- In a line drawing of a 3D object, edges that the viewer could not see are pale and thin (e.g. `fk.tint('blue', 0.38)`,
  0.5 pt) and lie under the front faces; visible edges are dark. Compute what is hidden (test points along each
  edge against the faces in front of it, and split an edge that is partly covered); guessing from the depth of
  the end points gets some edges wrong, and one wrong edge makes the shape unreadable. Try a few viewing angles
  and take one where the highlighted parts are in front.

**Frames around the parts.** Put each part in a frame made with `fk.frame(ax, x, y, w, h, title)`: a black outline of
0.5 pt (never above 0.75 pt) and no background fill, because a tinted background looks heavy and lowers the
contrast of the drawing. Use a dashed outline, or another palette colour, only to tell two kinds of parts apart.

**Arrows in a schematic.** An arrow tells the reader where to look next; thick arrows, mixed styles, or arrows
squeezed between parts draw attention to themselves instead of the content.

- Every arrow is thin: usually 0.5 pt, never above 0.75 pt. This also holds for arrows with a physical meaning
  (force, field, moment, dimension), which take the colour of their quantity. `cv.save` checks arrows and frames;
  a curved arrow drawn as a line plus a head must be checked by hand.
- Draw the arrows between parts with `fk.flow_arrow(ax, box_from, box_to)`: one style for the whole figure, straight,
  centred in an empty gap of at least 7 mm, touching neither part. It raises an error if the gap is too small.
- No arrow touches a frame, a drawing it does not belong to, or a text.
- Follow one reading direction, left to right, then down. A zigzag or many arrows is a sign that parts
  should be merged or left out; three or four arrows are usually enough. Draw a loop only if the method loops.

## Proposing figures for a paper

When the user asks which figures a paper should have, give for each figure: its message in one
sentence, the panels (a, b, c ... with content), the grid with widths in mm that add up to 183 mm,
estimated height, and the data files it needs. Prefer one experiment per figure, with the comparison
and its supporting curves together.

## Practical details

- Images (density fields, photos): `ax.imshow(..., interpolation='nearest', origin='lower',
  extent=...)`, `ax.set_aspect('equal')`, `ax.axis('off')`; these are rasterized inside the vector PDF.
- Lines 0.8-1.0 pt, axes 0.5 pt, light dotted grid always on in value plots. For bars a horizontal grid
  is enough: `ax.xaxis.grid(False)`.
- Number formats: keep 3-4 significant digits; use the same format for all values in one figure.
- Scientific notation in text: `1.908×10⁻²` (Unicode superscripts) or mathtext `$1.908\times10^{-2}$`.
- Colours: see "Colours that can be named" below.

## Colours that can be named, in one tone

The figures of a paper are seen side by side: they must look like one family. And the text refers to them by
colour ("the blue curve", "vermillion squares mark the baseline", "đường màu xanh lá"), so every colour that carries
meaning must be one a reader names the same way at first sight. Rules:

- **Default palette: Okabe-Ito**, designed to stay distinguishable for colour-blind readers: blue `#0072B2`,
  vermillion `#D55E00`, (bluish) green `#009E73`, (reddish) purple `#CC79A7`, orange `#E69F00`, sky blue `#56B4E9`,
  yellow `#F0E442`, black, plus a neutral gray. Take the colours in this order. Orange, sky blue and yellow are light:
  use them for fills and thick lines, not for thin lines, and `fk.ink(name)` for coloured words. There is no separate red or
  brown: draw thresholds and limits as black dotted lines (black dashed = reference). Do not put sky blue next to
  a tint of blue. Pale tints are closer to each other than the full colours, so categories shown by fills also need labels, markers or outlines.
- **A paper started with the former palette keeps it**: `fk.set_palette('classic')` before `fk.use_style()`. Never mix
  the two in one paper. A script that asks for `red` or `brown` stops with a message under the default palette.
- **One palette per paper**: only the colours in `figkit.COLORS`. Fills,
  bands and secondary series are tints of the same colour (`fk.tint('blue')`). No colour from anywhere else:
  not matplotlib's default cycle, not another library's theme, not a figure script's own hex values. Schematic
  and overview figures use the same palette as the result figures.
- **Continuous fields** use colormaps of the same family: `paper_blue` (values from zero), `paper_orange`,
  `paper_div` (blue - white - vermillion, signed values), `gray` for density ("black = solid, white = void").
  Not `viridis`, `jet`, `coolwarm`; a field convention of the discipline that must be kept is a deliberate
  exception (`cv.allow_cmap`), used in every figure that shows that quantity. Figures taken unchanged from
  another paper keep their colours.
- A paper (or journal) that wants other colours sets them **once**, `fk.set_palette(...)` in one style file
  that every figure script imports, then all figures are redrawn.
- Do not use two shades of one hue for two different things (light blue vs dark blue), nor colours sampled
  from a colormap for categories, because the text cannot say which is which.
- One colour = one meaning in every figure of the paper (e.g. blue = proposed method, vermillion = baseline). Write
  the mapping as a dict in the figure script (`METHOD_COLOR = {'proposed': 'blue', 'baseline': 'vermillion'}`) and look colours
  up by name, so the caption and the plot cannot drift apart.
- At most ~5 named colours in one panel; more categories → split the panel or use gray for the
  "other" items (e.g. "gray lines: the other 25 cases").
- Pair each colour with a marker or line style (circle/square, solid/dashed), so the figure still
  reads in grayscale and for colour-blind readers, and the caption can say "blue circles".
- Describe a colormap by its ends ("white = 0, dark blue = maximum").
- When proposing or finishing a figure, list the colour ↔ meaning pairs in the report so the user can
  copy them into the caption.

## Fonts

Arial must be installed for matplotlib to embed it. On Linux without admin rights: download the
Microsoft core-fonts package `arial32.exe` (https://downloads.sourceforge.net/corefonts/arial32.exe),
extract it with `bsdtar -xf arial32.exe` (or `cabextract`), copy `Arial*.TTF` to
`~/.local/share/fonts/arial/`, run `fc-cache -f` and delete `~/.cache/matplotlib`. Liberation Sans
is a metric-compatible fallback, but the checker flags it because the journal files will then not
say Arial.
