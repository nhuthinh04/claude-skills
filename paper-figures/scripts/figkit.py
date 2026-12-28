"""figkit: build journal figures at an exact physical width, laid out in millimetres.

Usage (from any project):

    import sys; sys.path.insert(0, '<skill dir>/scripts')
    import figkit as fk

    fk.use_style()                       # Arial, house font sizes, embeddable PDF fonts
    cv = fk.Canvas()                     # 183 mm wide; height is found when saving
    cols = fk.columns(4, gap=4)          # 4 equal columns spanning the full width -> [(x, w), ...]
    ax = cv.axes(cols[0][0], 8, cols[0][1], 40)     # x, y_top, w, h in mm (y measured from the top)
    cv.panel_label('a', 0, 0)
    cv.save('figure3.pdf')               # sets the height, saves, then checks width / fonts

Everything is positioned in mm from the top-left corner of the page, so columns and rows line
up exactly and nothing (tight_layout, bbox_inches='tight') can change the final width.

`Canvas.save` also enforces the house rules that are easy to forget, and stops the script while one is
broken: grid on in data plots (it is switched on by default), keys outside the panels BELOW them, no
subfigure titles unless they tell look-alike panels apart, and only the paper's colours / colormaps.
"""
import colorsys
import shutil
import os
import warnings

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import PathCollection, QuadMesh  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, to_rgb  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

MM = 1 / 25.4  # inch per mm

WIDTH_MM = 183.0          # full-width figure (two-column journal page)
MAX_HEIGHT_MM = 220.0     # about 3/4 of an A4 page; never exceed

# House font sizes (pt). All text is Arial regular except the panel letters.
SIZE = dict(
    axis_label=7,   # axis names, e.g. "Time (s)"
    tick=6,         # numbers on the axes
    label_in=5,     # labels INSIDE a subfigure: legend inside a plot, in-plot annotations
    label_out=7,    # shared labels OUTSIDE the subfigures, e.g. one legend row for the whole figure
    title=7,        # optional subfigure / column titles
    caption=7,      # text lines under image panels (values such as J=..., Iter=...)
    panel=8,        # panel letters a, b, c ... (bold)
    schematic=7,    # all text of overview / workflow / architecture diagrams (boxes, arrows, drawings)
)

LW = dict(axes=0.5, line=0.9, grid=0.45, tick_len=2.0, arrow=0.5, frame=0.5)
SCHEMATIC_MAX_LW = 0.75   # pt: arrows and frames of overview / architecture drawings are never thicker
GRID_COLOR = '#c4c8ce'

# Colours a reader names the same way at first sight, so the text can refer to them ("the blue curve").
# Look them up by name: COLORS['blue']. One colour = one meaning across all figures of a paper.
# Default: Okabe-Ito, made to stay distinguishable for colour-blind readers (plus a neutral gray). In order of use;
# orange, skyblue and yellow are light: good for fills and thick lines, not for thin lines or words (see ink).
# 'classic' is the palette before 2026-12-23: a paper started with it keeps it with fk.set_palette('classic').
PALETTES = dict(
    okabe_ito=dict(blue='#0072B2', vermillion='#D55E00', green='#009E73', purple='#CC79A7', orange='#E69F00',
                   skyblue='#56B4E9', yellow='#F0E442', gray='#8c8c8c', black='#000000'),
    classic=dict(blue='#0050b0', orange='#d35400', green='#2ca02c', red='#d62728', purple='#7b3294',
                 brown='#8c564b', gray='#8c8c8c', black='#1a1a1a'))


def deliver(path):
    """Copy a finished result into <project>/final/figures/, a folder that holds results only. The project
    is the parent of a figures/ or scripts/ folder, else the folder of the file."""
    src = os.path.dirname(os.path.abspath(path))
    root = os.path.dirname(src) if os.path.basename(src) in ("figures", "scripts") else src
    out = os.path.join(root, "final", "figures")
    os.makedirs(out, exist_ok=True)
    stem = os.path.splitext(os.path.basename(path))[0]
    print("[house] result copied to " + shutil.copy2(path, out))
    png = os.path.splitext(path)[0] + "_preview.png"
    if os.path.isfile(png):
        shutil.copy2(png, os.path.join(out, stem + ".png"))


class _Palette(dict):
    def __missing__(self, name):
        raise KeyError(f"no colour '{name}' in the paper palette ({', '.join(self)}); choose one of these, "
                       "or call fk.set_palette('classic') to redraw a figure made with the former palette")


COLORS = _Palette(PALETTES['okabe_ito'])

# All figures of one paper share ONE tone: these colours, their light tints (fk.tint) for fills, and the
# colormaps built from them for continuous fields. A paper that needs other colours calls set_palette once,
# in one style file that every figure script imports.
PAPER_CMAPS = ('paper_blue', 'paper_orange', 'paper_div', 'gray', 'binary', 'Greys')


def color(c):
    """A palette name ('blue') or any matplotlib colour."""
    if isinstance(c, str) and any(c in p for p in PALETTES.values()):
        return COLORS[c]                                    # an unknown palette name is an error, not matplotlib's 'red'
    return COLORS.get(c, c) if isinstance(c, str) else c


def tint(c, strength=0.25):
    """Light shade of a palette colour (fills, bands, the second series of one method)."""
    return tuple(1 - strength * (1 - v) for v in to_rgb(color(c)))


def ink(c, contrast=3.5):
    """Palette colour for WORDS: a light colour (orange, skyblue, yellow) is darkened until it reads on white."""
    rgb = np.array(to_rgb(color(c)))
    lum = lambda v: np.dot(np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4), (0.2126, 0.7152, 0.0722))
    while 1.05 / (lum(rgb) + 0.05) < contrast:
        rgb = 0.97 * rgb
    return tuple(float(v) for v in rgb)


def _register_cmaps():
    maps = {'paper_blue': ['#ffffff', COLORS['blue']], 'paper_orange': ['#ffffff', COLORS['orange']],
            'paper_div': [COLORS['blue'], '#f7f7f7', COLORS.get('vermillion', COLORS['orange'])]}
    for name, stops in maps.items():
        cmap = LinearSegmentedColormap.from_list(name, stops)
        for cm in (cmap, cmap.reversed()):
            with warnings.catch_warnings():                 # re-registering after set_palette is intended
                warnings.simplefilter('ignore', UserWarning)
                matplotlib.colormaps.register(cm, name=cm.name, force=True)


def set_palette(palette=None, **colors):
    """Choose a whole palette, set_palette('classic'), and / or replace or add single colours,
    set_palette(blue='#1f4e79'). Call it before use_style()."""
    if palette is not None:
        COLORS.clear()
        COLORS.update(PALETTES[palette])
    COLORS.update(colors)
    _register_cmaps()


_register_cmaps()


# Frame of every label block: the shared legends outside the panels (legend_row / legend_column) and,
# with the same look, legends and free-standing text labels inside a subfigure.
FRAME = dict(edgecolor='#bdbdbd', facecolor='white', linewidth=0.8, pad_x=3.0, pad_y=1.6, radius=0.8)
# for a text label inside a plot: ax.text(x, y, s, bbox=LABEL_BOX)
LABEL_BOX = dict(boxstyle='round,pad=0.35,rounding_size=0.3', ec=FRAME['edgecolor'], fc=FRAME['facecolor'],
                 lw=FRAME['linewidth'])


# Subfigure titles sit lower than the panel letters, by the same amount in every figure:
TITLE_DROP = 2.4                                  # top of a title below the top of its panel letter (mm)
TITLE_LINE = SIZE['title'] * 0.3528 * 1.25        # height of one 7 pt title line (mm)
TITLE_BELOW = TITLE_DROP + TITLE_LINE + 0.5       # content under a titled letter row starts this far down


def use_style():
    """Global matplotlib settings for the house style. Call once before drawing."""
    _register_cmaps()
    plt.rcParams.update({
        # grid ON in every plot (axis-off panels and images do not show it), light, dotted, under the data
        'axes.grid': True, 'axes.grid.which': 'major', 'axes.axisbelow': True,
        'grid.color': GRID_COLOR, 'grid.linewidth': LW['grid'], 'grid.linestyle': ':', 'grid.alpha': 1.0,
        # defaults stay inside the paper's colours, also when a script does not name any
        'axes.prop_cycle': matplotlib.cycler(color=[v for k, v in COLORS.items() if k != 'yellow']),
        'image.cmap': 'paper_blue',
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial', 'Liberation Sans', 'DejaVu Sans'],
        'font.size': SIZE['tick'],
        'axes.labelsize': SIZE['axis_label'],
        'axes.titlesize': SIZE['title'],
        'xtick.labelsize': SIZE['tick'],
        'ytick.labelsize': SIZE['tick'],
        'legend.fontsize': SIZE['label_in'],
        # legends inside a plot get the same light-gray rounded frame as the shared labels outside (FRAME)
        'legend.frameon': True, 'legend.fancybox': True, 'legend.framealpha': 1.0,
        'legend.edgecolor': FRAME['edgecolor'], 'legend.facecolor': FRAME['facecolor'],
        'legend.linewidth': FRAME['linewidth'], 'legend.borderpad': 0.4,
        'axes.linewidth': LW['axes'],
        'axes.spines.top': False, 'axes.spines.right': False,   # open frame: no box at the top/right
        'xtick.major.width': LW['axes'], 'ytick.major.width': LW['axes'],
        'xtick.major.size': LW['tick_len'], 'ytick.major.size': LW['tick_len'],
        'xtick.major.pad': 1.5, 'ytick.major.pad': 1.5,
        'axes.labelpad': 1.5,
        'lines.linewidth': LW['line'], 'lines.markersize': 2.5,
        'mathtext.fontset': 'custom', 'mathtext.rm': 'Arial', 'mathtext.it': 'Arial:italic',
        'mathtext.bf': 'Arial:bold',
        'pdf.fonttype': 42, 'ps.fonttype': 42,   # embed TrueType, text stays editable
        'savefig.dpi': 600,                       # resolution of raster parts (images)
        'axes.unicode_minus': True,
    })
    from matplotlib import font_manager
    names = {f.name for f in font_manager.fontManager.ttflist}
    if 'Arial' not in names:
        print('[figkit] WARNING: Arial is not installed; falling back to Liberation Sans. '
              'See SKILL.md "Fonts" to install Arial.')


def columns(n, gap=4.0, left=0.0, right=0.0, width=WIDTH_MM, weights=None):
    """Split [left, width-right] into n columns separated by `gap` mm. Returns [(x, w), ...].
    weights: relative column widths (default equal)."""
    weights = weights or [1.0] * n
    avail = width - left - right - gap * (n - 1)
    tot = float(sum(weights))
    out, x = [], left
    for wt in weights:
        w = avail * wt / tot
        out.append((x, w))
        x += w + gap
    return out


class HouseStyleError(SystemExit):
    """Raised by Canvas.save while a house rule is broken (the PDF and preview are still written)."""


class Canvas:
    """A figure of fixed width whose content is placed in mm from the top-left corner.
    schematic=True for overview / architecture drawings: no grid requirement, part titles allowed."""

    def __init__(self, width_mm=WIDTH_MM, max_height_mm=MAX_HEIGHT_MM, schematic=False):
        self.W = float(width_mm)
        self.max_H = float(max_height_mm)
        self.schematic = schematic
        self.fig = plt.figure(figsize=(self.W * MM, 1.0))
        self._items = []          # (kind, artist, geometry)
        self.bottom = 0.0         # lowest mm used so far
        self._aux = set()         # axes that only hold a key sample or a frame
        self._roles = {}          # text artist -> 'panel' | 'title' | 'key'
        self._titles = []         # (string, distinguishes)
        self._keys = []           # shared keys drawn by legend_row / legend_column: (x0, top, x1, bottom) mm
        self._no_grid = {}        # axes -> reason
        self._colors, self._cmaps = set(), set()     # extra colours / colormaps allowed, with a reason

    # -- deliberate exceptions (each one needs a reason; mention it in the report to the user) --
    def no_grid(self, ax, reason):
        ax.grid(False)
        self._no_grid[ax] = reason

    def allow_colors(self, colors, reason):
        assert reason, 'say why these colours are needed'
        self._colors.update(to_rgb(c) for c in colors)

    def allow_cmap(self, name, reason):
        assert reason, 'say why this colormap is needed'
        self._cmaps.add(name)

    # -- placement -----------------------------------------------------------------------------
    def axes(self, x, y, w, h, **kw):
        """Axes box at (x, y_top) with size w x h (mm). The box is the plotting area: tick
        labels and axis names sit OUTSIDE it, so leave room for them (see SKILL.md)."""
        ax = self.fig.add_axes([0, 0, 0.1, 0.1], **kw)
        self._items.append(('axes', ax, (x, y, w, h)))
        self.bottom = max(self.bottom, y + h)
        return ax

    def text(self, x, y, s, size=None, ha='left', va='top', **kw):
        """Text anchored at (x, y) mm. va='top' means y is the top of the text."""
        kw.setdefault('fontsize', size or SIZE['caption'])
        t = self.fig.text(0, 0, s, ha=ha, va=va, **kw)
        self._items.append(('text', t, (x, y)))
        self.bottom = max(self.bottom, y + (kw['fontsize'] * 0.3528 * 1.25 if va == 'top' else 0))
        return t

    def _title(self, x, y, s, ha, distinguishes):
        self._roles[self.text(x, y, s, size=SIZE['title'], ha=ha)] = 'title'
        self._titles.append((s, distinguishes))

    def subfig_title(self, x, y_letter, s, ha='left', distinguishes=None):
        """Title of a subfigure or column - ONLY when panels look so alike that axis names, keys and the
        caption cannot tell them apart; say which in `distinguishes` (e.g. 'a, b: same axes, two load
        cases'). Set LOWER than the panel letters (TITLE_DROP mm below their top). Returns the y where the
        content under the title starts (y_letter + TITLE_BELOW)."""
        self._title(x, y_letter + TITLE_DROP, s, ha, distinguishes)
        return y_letter + TITLE_BELOW

    def panel_title(self, x, y_letter, s, ha='left', gap=None, distinguishes=None):
        """Same as subfig_title (kept for schematic figures and older scripts); gap overrides TITLE_DROP,
        e.g. for a figure without panel letters. Returns the y just below the title."""
        gap = TITLE_DROP if gap is None else gap
        self._title(x, y_letter + gap, s, ha, distinguishes)
        return y_letter + gap + TITLE_LINE

    def panel_label(self, letter, x, y):
        """Bold 8 pt panel letter whose top-left corner is at (x, y) mm."""
        t = self.text(x, y, letter, size=SIZE['panel'], fontweight='bold', ha='left', va='top')
        self._roles[t] = 'panel'
        return t

    # -- house rules ---------------------------------------------------------------------------
    def _all_axes(self):
        out = list(self.fig.axes)
        for ax in list(out):
            out += getattr(ax, 'child_axes', [])
        return [a for a in out if a.get_visible()]

    def _box_mm(self, bb):
        """display bbox -> (x0, top, x1, bottom) in mm from the top-left corner."""
        k = self.fig.dpi * MM
        return bb.x0 / k, self.H - bb.y1 / k, bb.x1 / k, self.H - bb.y0 / k

    def _off_palette(self, c):
        rgb = np.array(to_rgb(c))
        if colorsys.rgb_to_hsv(*rgb)[1] < 0.12 or max(rgb) < 0.2:     # grays, white, black
            return False
        for p in [np.array(to_rgb(v)) for v in COLORS.values()] + [np.array(v) for v in self._colors]:
            for base in (1.0, 0.0):                                    # a tint (to white) or a shade (to black)
                d = p - base
                t = float(np.clip(np.dot(rgb - base, d) / max(np.dot(d, d), 1e-9), 0, 1))
                if np.linalg.norm(rgb - (base + t * d)) < 0.06:
                    return False
        return True

    def _colour_problems(self):
        colours, cmaps = set(), set()
        allowed = set(PAPER_CMAPS) | {n + '_r' for n in PAPER_CMAPS} | self._cmaps

        def add(c):
            c = np.atleast_2d(matplotlib.colors.to_rgba_array(c))
            for r, g, b, a in c[:50]:
                if a > 0 and self._off_palette((r, g, b)):
                    colours.add(matplotlib.colors.to_hex((r, g, b)))

        def mapped(cm):
            if cm.name in allowed:
                return
            if cm.name == 'from_list':
                add(cm(np.linspace(0, 1, 5)))
            else:
                cmaps.add(cm.name)

        for t in self.fig.findobj(matplotlib.text.Text):
            if t.get_visible() and t.get_text().strip():
                add(t.get_color())
        for ax in self._all_axes():
            for ln in ax.lines:
                add(ln.get_color())
                if ln.get_marker() not in (None, 'None', '', ' '):
                    for c in (ln.get_markerfacecolor(), ln.get_markeredgecolor()):
                        if not (isinstance(c, str) and c in ('none', 'auto')):
                            add(c)
            for p in ax.patches:
                for c in (p.get_facecolor(), p.get_edgecolor()):
                    add([c])
            for im in ax.images:
                a = im.get_array()
                if a is not None and np.ndim(a) == 2:                  # RGB pictures are not recoloured
                    mapped(im.get_cmap())
            for col in ax.collections:
                if col.get_array() is not None:
                    mapped(col.get_cmap())
                else:
                    for c in (col.get_facecolor(), col.get_edgecolor()):
                        if len(c):
                            add(c)
        out = []
        if colours:
            out.append(f'colours outside the paper palette: {", ".join(sorted(colours)[:8])} - use fk.COLORS[name] '
                       'or fk.tint(name); a deliberate extra colour: cv.allow_colors([...], reason=...)')
        if cmaps:
            out.append(f'colormap(s) {", ".join(sorted(cmaps))} do not match the paper tone - use paper_blue, '
                       'paper_orange, paper_div or gray (deliberate: cv.allow_cmap(name, reason=...))')
        return out

    def check_house(self):
        """(errors, warnings) for the drawn figure. Called by save()."""
        r = self.fig.canvas.get_renderer()
        self.fig.canvas.draw()
        errors, warns = [], []
        axes = [a for a in self._all_axes() if a not in self._aux]
        has_data = lambda a: bool(a.lines or a.collections or a.patches or a.images)
        is_field = lambda a: bool(a.images) or any(isinstance(c, QuadMesh) or 'Contour' in type(c).__name__
                                                   for c in a.collections)
        panels = [(a, self._box_mm(a.get_window_extent(r))) for a in axes if has_data(a)]
        name = lambda box: f'panel at x={box[0]:.0f} mm, y={box[1]:.0f} mm'
        grid_on = lambda a: any(g.get_visible() for g in a.get_xgridlines() + a.get_ygridlines())

        # 1. grid in every data plot (twin axes: one of the pair is enough)
        if not self.schematic:
            for a, box in panels:
                if not a.axison or is_field(a) or a in self._no_grid or a.name == '3d':
                    continue
                pair = [b for b, bx in panels if np.allclose(bx, box, atol=0.3)]
                if not any(grid_on(b) for b in pair):
                    errors.append(f'no grid in the {name(box)} - remove ax.grid(False), or cv.no_grid(ax, reason)')

        # 1b. schematics: thin arrows and frames, frames without a background
        if self.schematic:
            for a in axes:
                for p in a.patches:
                    kind = {'FancyArrowPatch': 'arrow', 'FancyBboxPatch': 'frame'}.get(type(p).__name__)
                    if kind and p.get_visible() and p.get_edgecolor()[3] > 0 and p.get_linewidth() > SCHEMATIC_MAX_LW + 1e-6:
                        errors.append(f'{kind} with a {p.get_linewidth():g} pt line: at most {SCHEMATIC_MAX_LW} pt in a '
                                      f'schematic (usually {LW["arrow"]} pt)')
                    if kind == 'frame' and p.get_facecolor()[3] > 0 and to_rgb(p.get_facecolor()) != (1.0, 1.0, 1.0):
                        errors.append('frame with a background fill: use fk.frame(ax, x, y, w, h) (outline only)')

        # 2. no titles unless they tell look-alike panels apart
        for a in axes:
            if any(a.get_title(loc=loc).strip() for loc in ('left', 'center', 'right')):
                errors.append(f'ax.set_title("{a.get_title() or a.get_title(loc="left")}"): delete it (the caption '
                              'describes the panel), or cv.subfig_title(..., distinguishes=...) if really needed')
        if getattr(self.fig, '_suptitle', None) is not None and self.fig._suptitle.get_text().strip():
            errors.append('fig.suptitle: a journal figure has no overall title (the caption does that)')
        if not self.schematic:
            for s_, why in self._titles:
                if not why:
                    errors.append(f'subfigure title "{s_}" without distinguishes=: delete it, or say which '
                                  'look-alike panels it tells apart')
            for a, box in panels:
                for t in a.texts:
                    if t.get_text().strip() and self._box_mm(t.get_window_extent(r))[3] <= box[1] + 0.3:
                        warns.append(f'"{t.get_text()[:30]}" sits above the {name(box)} like a title - delete it')
            overlap = lambda b1, b2: min(b1[2], b2[2]) - max(b1[0], b2[0]) > 1.0
            for kind, art, _ in self._items:
                if kind != 'text' or art in self._roles:
                    continue
                tb = self._box_mm(art.get_window_extent(r))
                under = [box for _, box in panels if overlap(tb, box) and -0.3 <= box[1] - tb[3] < 5]
                over = [box for _, box in panels if overlap(tb, box) and -0.3 <= tb[1] - box[3] < 10]
                if under and not over:
                    warns.append(f'"{art.get_text()[:30]}" sits above the {name(under[0])} like a title - '
                                 'keep it only to tell look-alike panels apart (then use subfig_title)')

        # 3. keys outside the panels go below the panels they explain
        keys = list(self._keys)
        for a in axes:
            leg = a.get_legend()
            if leg and leg.get_visible():
                bb = leg.get_window_extent(r)
                box = a.get_window_extent(r)
                if not (box.x0 <= (bb.x0 + bb.x1) / 2 <= box.x1 and box.y0 <= (bb.y0 + bb.y1) / 2 <= box.y1):
                    keys.append(self._box_mm(bb))
        keys += [self._box_mm(leg.get_window_extent(r)) for leg in self.fig.legends]
        for k in keys:
            row = [box for _, box in panels if min(box[2], k[2]) - max(box[0], k[0]) > 1.0]
            below_key = [b for b in row if b[1] >= k[3] - 0.5]          # panels under the key
            above_key = [b for b in row if b[3] <= k[1] + 0.5]          # panels over the key
            if below_key and not above_key:
                errors.append(f'key/legend at y={k[1]:.0f} mm is ABOVE its panels: put it below them '
                              '(fk.legend_row(cv, None, items, under=[ax1, ax2]))')
            for a, box in panels:
                if min(box[2], k[2]) - max(box[0], k[0]) > 0.5 and min(box[3], k[3]) - max(box[1], k[1]) > 0.5:
                    warns.append(f'a key outside the panels overlaps the {name(box)}')

        # 4. one tone for the paper
        errors += self._colour_problems()
        return errors, warns

    def note_bottom(self, y):
        """Declare that content (e.g. a legend placed by hand) reaches down to y mm."""
        self.bottom = max(self.bottom, y)

    # -- output --------------------------------------------------------------------------------
    def _place(self, H):
        self.fig.set_size_inches(self.W * MM, H * MM)
        for kind, art, g in self._items:
            if kind == 'axes':
                x, y, w, h = g
                art.set_position([x / self.W, 1 - (y + h) / H, w / self.W, h / H])
            else:
                x, y = g
                art.set_position((x / self.W, 1 - y / H))

    def _extent(self, H):
        """Measured extent (mm, from the top-left) of everything drawn, tick labels included."""
        self._place(H)
        r = self.fig.canvas.get_renderer()
        dpi = self.fig.dpi
        x0, x1, y0, y1 = 1e9, -1e9, 1e9, -1e9
        for _, art, _ in self._items:
            if not art.get_visible():
                continue
            bb = art.get_tightbbox(r) if hasattr(art, 'get_tightbbox') else art.get_window_extent(r)
            if bb is None or bb.width == 0 and bb.height == 0:
                continue
            x0, x1 = min(x0, bb.x0 / dpi / MM), max(x1, bb.x1 / dpi / MM)
            y0 = min(y0, H - bb.y1 / dpi / MM)
            y1 = max(y1, H - bb.y0 / dpi / MM)
        return x0, x1, y0, y1

    def finalize(self, height_mm=None, bottom_margin=1.0):
        """Height = lowest drawn element (tick labels, axis names, text) + margin, unless given.
        Warns when anything sticks out of the page on the left, right or top."""
        if height_mm:
            H = float(height_mm)
        else:
            x0, x1, y0, y1 = self._extent(max(self.bottom + 40.0, 60.0))
            H = max(y1, self.bottom) + bottom_margin
        x0, x1, y0, y1 = self._extent(H)
        if x0 < -0.05 or x1 > self.W + 0.05 or y0 < -0.05:
            print(f'[figkit] WARNING: content outside the page (x {x0:.1f}..{x1:.1f} mm, top {y0:.1f} mm); '
                  'it will be clipped - move it inside.')
        if H > self.max_H + 1e-6:
            print(f'[figkit] WARNING: height {H:.1f} mm exceeds the {self.max_H:.0f} mm limit; '
                  'reduce panel heights or split the figure.')
        self.H = H
        self._place(H)
        return H

    def save(self, path, height_mm=None, check=True, preview=True, strict=True):
        """Save as PDF at the exact page size (never bbox_inches='tight'), then check it: page width and
        fonts (check_figure) and the house rules (grid, titles, key position, palette). With strict (default)
        the script stops with an error while a house rule is broken; fix the figure, do not pass strict=False."""
        self.finalize(height_mm)
        # pictures keep no grid (matplotlib would paint it over them)
        for ax in self._all_axes():
            if ax.images:
                ax.grid(False)
        # a twin axes (twinx/twiny) must not draw a second, unaligned grid
        seen = []
        for ax in self.fig.axes:
            if ax in self._aux:
                continue
            box = ax.get_position().bounds
            if any(np.allclose(box, b, atol=1e-3) for b in seen):
                ax.grid(False)
            seen.append(box)
        errors, warns = self.check_house() if check else ([], [])
        os.makedirs(os.path.dirname(os.path.abspath(path)) or '.', exist_ok=True)
        self.fig.savefig(path, format='pdf', metadata={'Creator': 'figkit'})
        plt.close(self.fig)
        if check:
            from check_figure import check_pdf
            _, msgs = check_pdf(path, width_mm=self.W, max_height_mm=self.max_H, preview=preview)
            for w in warns:
                print(f'[house] WARN  {w}')
            for e in errors:
                print(f'[house] ERROR {e}')
            if not errors and not warns:
                print('[house] OK    grid, titles, key position, palette')
            if errors and strict:
                raise HouseStyleError(f'[house] {len(errors)} rule(s) broken in {path}: fix them and run again')
            # a missing Arial (fallback font) is reported but does not hold the figure back
            if not errors and all(m.startswith(('non-Arial', 'note')) for m in msgs):
                deliver(path)
                if any(m.startswith('non-Arial') for m in msgs):
                    print('[house] WARN  the copy does not use Arial: install it before submitting')
            else:
                print('[house] not copied to final/figures: fix the problems above')
        return path

    def _place_below(self, under, gap=1.5):
        """(x_center, y) in mm for a key below the axes `under` (tick labels, axis names and the text lines
        right under them included); under=None: below everything drawn so far."""
        H = self.bottom + 60.0
        if under is None:
            return None, self._extent(H)[3] + gap
        self.H = H
        self._place(H)
        r = self.fig.canvas.get_renderer()
        boxes = [self._box_mm(a.get_tightbbox(r)) for a in under]
        x0, x1 = min(b[0] for b in boxes), max(b[2] for b in boxes)
        y = max(b[3] for b in boxes)
        for kind, art, _ in self._items:           # value lines such as "J = ..." under image panels
            if kind == 'text':
                t = self._box_mm(art.get_window_extent(r))
                if min(t[2], x1) - max(t[0], x0) > 0 and -0.5 <= t[1] - max(b[3] for b in boxes) < 6:
                    y = max(y, t[3])
        return (x0 + x1) / 2, y + gap




# ---- samples for keys ---------------------------------------------------------------------------
def sample_line(c, ls='-', marker=None, lw=None):
    def draw(ax):
        if ls not in ('None', 'none', ''):
            ax.plot([0, 1], [0.5, 0.5], color=color(c), ls=ls, lw=lw or LW['line'] * 1.4)
        if marker and marker not in ('None', 'none'):
            ax.plot([0.5], [0.5], marker=marker, color=color(c), ls='none', ms=3.5)
    return draw


def sample_patch(c):
    def draw(ax):
        ax.add_patch(matplotlib.patches.Rectangle((0.2, 0.05), 0.6, 0.9, fc=color(c), ec='none'))
    return draw


def items_from(*axes):
    """Key items [(draw_fn, label), ...] from the labelled artists of the axes, without repeats:
    legend_row(cv, None, items_from(ax1, ax2), under=[ax1, ax2])."""
    out, seen = [], set()
    for ax in axes:
        for h, label in zip(*ax.get_legend_handles_labels()):
            if label in seen:
                continue
            seen.add(label)
            h = h[0] if isinstance(h, matplotlib.container.ErrorbarContainer) else h
            if isinstance(h, Line2D):
                draw = sample_line(h.get_color(), h.get_linestyle(), h.get_marker())
            elif isinstance(h, PathCollection):
                draw = sample_line(tuple(h.get_facecolor()[0]), 'None', 'o')
            elif isinstance(h, matplotlib.container.BarContainer):
                draw = sample_patch(h.patches[0].get_facecolor())
            else:
                draw = sample_patch(h.get_facecolor())
            out.append((draw, label))
    return out


def frame(ax, x, y, w, h, title=None, ls='-', color='black', lw=None):
    """Frame around one part of a schematic: thin outline, NO background fill. (x, y) is the lower left corner in
    the mm coordinates of ax (y up). Solid black by default; ls='--' or another palette colour only to tell two
    kinds of parts apart. Returns the box (x, y, w, h) for flow_arrow. Keep it 0.3 mm inside the page."""
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((x + 1.2, y + 1.2), w - 2.4, h - 2.4, boxstyle='round,pad=1.2,rounding_size=1.2', fc='none',
                                ec=COLORS.get(color, color), lw=lw or LW['frame'], ls=ls, zorder=0.5))
    if title:
        ax.text(x + w / 2, y + h - 2.0, title, fontsize=SIZE['schematic'], ha='center', va='top', zorder=9)
    return x, y, w, h


def flow_arrow(ax, box_from, box_to, clear=1.5, min_length=4.0, color=None):
    """The one arrow style between the parts of a schematic: straight, centred in the EMPTY gap between two
    boxes (x, y, w, h) given in the mm coordinates of ax, touching neither. Boxes must lie side by side or
    one above the other; a gap that is too small raises an error, so widen the gap rather than the arrow."""
    from matplotlib.patches import FancyArrowPatch
    (x1, y1, w1, h1), (x2, y2, w2, h2) = box_from, box_to
    shared = lambda a, la, b, lb: (max(a, b), min(a + la, b + lb))
    gaps = {'right': x2 - (x1 + w1), 'left': x1 - (x2 + w2), 'plus': y2 - (y1 + h1), 'minus': y1 - (y2 + h2)}
    side = max(gaps, key=gaps.get)
    if gaps[side] < 2 * clear + min_length - 1e-6:
        raise ValueError(f'flow_arrow: the gap between the boxes is {gaps[side]:.1f} mm, an arrow needs at least '
                         f'{2 * clear + min_length:.1f} mm of empty space')
    lo, hi = shared(y1, h1, y2, h2) if side in ('right', 'left') else shared(x1, w1, x2, w2)
    if hi <= lo:
        raise ValueError('flow_arrow: the boxes are diagonal to each other; rearrange them in rows or columns')
    m = 0.5 * (lo + hi)
    ends = {'right': ((x1 + w1 + clear, m), (x2 - clear, m)), 'left': ((x1 - clear, m), (x2 + w2 + clear, m)),
            'plus': ((m, y1 + h1 + clear), (m, y2 - clear)), 'minus': ((m, y1 - clear), (m, y2 + h2 + clear))}[side]
    ax.add_patch(FancyArrowPatch(*ends, arrowstyle='-|>', mutation_scale=7, lw=LW['arrow'], shrinkA=0, shrinkB=0,
                                 color=color or COLORS['black'], zorder=6))
    return ends


def _key_frame(cv, x, y, fw, fh):
    from matplotlib.patches import FancyBboxPatch
    fax = cv.axes(x, y, fw, fh)
    cv._aux.add(fax)
    fax.set_xlim(0, fw); fax.set_ylim(0, fh); fax.axis('off')
    fax.add_patch(FancyBboxPatch((0.4, 0.4), fw - 0.8, fh - 0.8,
                                 boxstyle=f"round,pad=0,rounding_size={FRAME['radius']}",
                                 ec=FRAME['edgecolor'], fc=FRAME['facecolor'], lw=FRAME['linewidth'],
                                 clip_on=False))


def _key_item(cv, x, y, sample_w, h, draw, label, size):
    ax = cv.axes(x, y, sample_w, h)
    cv._aux.add(ax)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')
    draw(ax)
    cv._roles[cv.text(x + sample_w + 1.2, y + h / 2, label, size=size, va='center')] = 'key'


def _text_width(label, size):
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    fp = FontProperties(family=['Arial', 'Liberation Sans'], size=size)
    return TextPath((0, 0), label, prop=fp, usetex=False).get_extents().width * 0.3528


def legend_row(cv, y, items, x_center=None, size=None, gap=7.0, sample_w=7.0, frame=True, under=None):
    """A shared key line (7 pt, outside the subfigures) in a light rounded frame, placed BELOW the panels
    it explains: y=None puts it under the axes listed in `under` (centred on them), or under everything
    drawn so far. items: list of (draw_fn, text) - see sample_line / sample_patch / items_from; draw_fn(ax)
    draws into a tiny axes [0,1]x[0,1]. Returns the y (mm) just below the frame."""
    size = size or SIZE['label_out']
    widths = [sample_w + 1.2 + _text_width(t, size) for _, t in items]
    total = sum(widths) + gap * (len(items) - 1)
    if y is None:
        xc, y = cv._place_below(under)
        x_center = x_center if x_center is not None else xc
    x = (x_center if x_center is not None else cv.W / 2) - total / 2
    x = min(max(x, FRAME['pad_x']), cv.W - total - FRAME['pad_x'])
    h = size * 0.3528 * 1.2
    px, py = (FRAME['pad_x'], FRAME['pad_y']) if frame else (0.0, 0.0)
    if frame:
        _key_frame(cv, x - px, y, total + 2 * px, h + 2 * py)
    cv._keys.append((x - px, y, x + total + px, y + h + 2 * py))
    y = y + py
    for (fn, t), w in zip(items, widths):
        _key_item(cv, x, y, sample_w, h, fn, t, size)
        x += w + gap
    cv.note_bottom(y + h + py)
    return y + h + py


def legend_column(cv, x, y, items, size=None, sample_w=5.0, row_gap=1.6, frame=True):
    """A shared key as one framed column (7 pt): use it to fill an empty corner of a figure (below or
    beside a panel, never above the panels). (x, y) = top-left corner of the frame (mm).
    Returns (x_right, y_bottom) of the frame."""
    size = size or SIZE['label_out']
    tw = max(_text_width(t, size) for _, t in items)
    h = size * 0.3528 * 1.2
    px, py = (FRAME['pad_x'], FRAME['pad_y']) if frame else (0.0, 0.0)
    fw = sample_w + 1.2 + tw + 2 * px
    fh = len(items) * h + (len(items) - 1) * row_gap + 2 * py
    if frame:
        _key_frame(cv, x, y, fw, fh)
    cv._keys.append((x, y, x + fw, y + fh))
    yy = y + py
    for fn, t in items:
        _key_item(cv, x + px, yy, sample_w, h, fn, t, size)
        yy += h + row_gap
    cv.note_bottom(y + fh)
    return x + fw, y + fh
