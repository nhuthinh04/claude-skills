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
"""
import os
import subprocess

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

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

LW = dict(axes=0.5, line=0.9, grid=0.3, tick_len=2.0)

# Colours a reader names the same way at first sight, so the text can refer to them ("the blue curve").
# Look them up by name: COLORS['blue']. One colour = one meaning across all figures of a paper.
COLORS = dict(blue='#0050b0', orange='#d35400', green='#2ca02c', red='#d62728', purple='#7b3294',
              brown='#8c564b', gray='#8c8c8c', black='#1a1a1a')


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
    plt.rcParams.update({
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


class Canvas:
    """A figure of fixed width whose content is placed in mm from the top-left corner."""

    def __init__(self, width_mm=WIDTH_MM, max_height_mm=MAX_HEIGHT_MM):
        self.W = float(width_mm)
        self.max_H = float(max_height_mm)
        self.fig = plt.figure(figsize=(self.W * MM, 1.0))
        self._items = []          # (kind, artist, geometry)
        self.bottom = 0.0         # lowest mm used so far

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

    def subfig_title(self, x, y_letter, s, ha='left'):
        """Title of a subfigure or column (7 pt), set LOWER than the panel letters: its top is TITLE_DROP mm
        below the top of the letters (y_letter), the same in every figure. Returns the y where the content
        under the title starts (y_letter + TITLE_BELOW)."""
        self.text(x, y_letter + TITLE_DROP, s, size=SIZE['title'], ha=ha)
        return y_letter + TITLE_BELOW

    def panel_title(self, x, y_letter, s, ha='left', gap=None):
        """Same as subfig_title (kept for older scripts); gap overrides TITLE_DROP, e.g. for a figure
        without panel letters. Returns the y just below the title."""
        gap = TITLE_DROP if gap is None else gap
        self.text(x, y_letter + gap, s, size=SIZE['title'], ha=ha)
        return y_letter + gap + TITLE_LINE

    def panel_label(self, letter, x, y):
        """Bold 8 pt panel letter whose top-left corner is at (x, y) mm."""
        return self.text(x, y, letter, size=SIZE['panel'], fontweight='bold', ha='left', va='top')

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

    def save(self, path, height_mm=None, check=True, preview=True):
        """Save as PDF at the exact page size (never bbox_inches='tight'), then check it."""
        self.finalize(height_mm)
        os.makedirs(os.path.dirname(os.path.abspath(path)) or '.', exist_ok=True)
        self.fig.savefig(path, format='pdf')
        plt.close(self.fig)
        if check:
            from check_figure import check_pdf
            check_pdf(path, width_mm=self.W, max_height_mm=self.max_H, preview=preview)
        return path




def legend_row(cv, y, items, x_center=None, size=None, gap=7.0, sample_w=7.0, frame=True):
    """A shared legend line (7 pt, outside the subfigures) drawn on the canvas, centred at x_center (mm),
    inside a light rounded frame (frame=False to omit). y is the top of the frame.
    items: list of (draw_fn, text); draw_fn(ax) draws the sample into a tiny axes [0,1]x[0,1].
    Returns the y (mm) just below the frame."""
    size = size or SIZE['label_out']
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import FancyBboxPatch
    fp = FontProperties(family='Arial', size=size)
    widths = [sample_w + 1.2 + TextPath((0, 0), t, prop=fp, usetex=False).get_extents().width * 0.3528 for _, t in items]
    total = sum(widths) + gap * (len(items) - 1)
    x = (x_center if x_center is not None else cv.W / 2) - total / 2
    h = size * 0.3528 * 1.2
    px, py = (FRAME['pad_x'], FRAME['pad_y']) if frame else (0.0, 0.0)
    if frame:
        fw, fh = total + 2 * px, h + 2 * py
        fax = cv.axes(x - px, y, fw, fh)
        fax.set_xlim(0, fw); fax.set_ylim(0, fh); fax.axis('off')
        fax.add_patch(FancyBboxPatch((0.4, 0.4), fw - 0.8, fh - 0.8,
                                     boxstyle=f"round,pad=0,rounding_size={FRAME['radius']}",
                                     ec=FRAME['edgecolor'], fc=FRAME['facecolor'], lw=FRAME['linewidth'],
                                     clip_on=False))
    y = y + py
    for (fn, t), w in zip(items, widths):
        ax = cv.axes(x, y, sample_w, h)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')
        fn(ax)
        cv.text(x + sample_w + 1.2, y + h / 2, t, size=size, va='center')
        x += w + gap
    cv.note_bottom(y + h + py)
    return y + h + py


def legend_column(cv, x, y, items, size=None, sample_w=5.0, row_gap=1.6, frame=True):
    """A shared legend as one framed column (7 pt): use it to fill an empty corner of a figure instead
    of adding a legend row under it. (x, y) = top-left corner of the frame (mm).
    Returns (x_right, y_bottom) of the frame."""
    size = size or SIZE['label_out']
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import FancyBboxPatch
    fp = FontProperties(family='Arial', size=size)
    tw = max(TextPath((0, 0), t, prop=fp, usetex=False).get_extents().width * 0.3528 for _, t in items)
    h = size * 0.3528 * 1.2
    px, py = (FRAME['pad_x'], FRAME['pad_y']) if frame else (0.0, 0.0)
    fw = sample_w + 1.2 + tw + 2 * px
    fh = len(items) * h + (len(items) - 1) * row_gap + 2 * py
    if frame:
        fax = cv.axes(x, y, fw, fh)
        fax.set_xlim(0, fw); fax.set_ylim(0, fh); fax.axis('off')
        fax.add_patch(FancyBboxPatch((0.4, 0.4), fw - 0.8, fh - 0.8,
                                     boxstyle=f"round,pad=0,rounding_size={FRAME['radius']}",
                                     ec=FRAME['edgecolor'], fc=FRAME['facecolor'], lw=FRAME['linewidth'],
                                     clip_on=False))
    yy = y + py
    for fn, t in items:
        ax = cv.axes(x + px, yy, sample_w, h)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')
        fn(ax)
        cv.text(x + px + sample_w + 1.2, yy + h / 2, t, size=size, va='center')
        yy += h + row_gap
    cv.note_bottom(y + fh)
    return x + fw, y + fh
