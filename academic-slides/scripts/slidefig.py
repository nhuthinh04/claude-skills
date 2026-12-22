"""slidefig: explanatory slide figures drawn by script at their exact size.

A picture of what the words mean (the kinds of edges, raw data -> representation, how a quantity is
computed, why a threshold was chosen) is understood faster than a card of text. The figure is made at its
final size in mm, so its text has the size of the slide text and is never rescaled: include it with
\\includegraphics{figures/x.pdf} WITHOUT width/height.

    import slidefig as sf
    fig, cv = sf.canvas(142, 40)                       # the text width of a slide is 142 mm
    for p, (name, color) in zip(sf.panels(142, 2), [('cạnh kề', 'gray'), ('cạnh tắt', 'blue')]):
        sf.heading(cv, p.cx, 37, name, color)          # one colour = one concept, deck-wide
        sf.node(cv, p.cx - 8, 25, color=color); sf.node(cv, p.cx + 8, 25, color=color)
        sf.line(cv, (p.cx - 8, 25), (p.cx + 8, 25), color, lw=1.8)
        sf.explain(cv, p.cx, 17, ['giải thích ngay', 'dưới chân hình'])
    sf.save(fig, 'figures/roles.pdf')                  # PDF + PNG preview + checks

Coordinates are mm from the bottom-left corner (y up). Real data: sf.data_axes(fig, x, y, w, h) gives a
normal matplotlib axes (grid on, no top/right spines) at that place. Worked example of the common figure
types: assets/figures/example_figures.py of the skill.
"""
import os
from collections import namedtuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch  # noqa: E402

MM = 1 / 25.4                      # inch per mm
TEXT_W = 142.0                     # mm between the slide margins
MAX_H = 60.0                       # mm that fit between the title and the takeaway

# text sizes of the theme (pt); figures are placed 1:1, so these are the sizes on the slide
BODY_PT, SMALL_PT, MIN_PT = 5.7, 5.2, 4.7

# colours of the theme (beamerthemeAiRA.sty)
INK, BODY, MUTED = "#1B1F24", "#4A505C", "#6B717C"
CARD, RULE, ACCENT = "#F3F5F8", "#D3DAE2", "#1F5A96"
# colours for types/categories: each one can be NAMED by the speaker ("cạnh cam"), one tone family
ROLE = dict(blue=ACCENT, orange="#C2581A", green="#2E7D4F", purple="#6B4C9A",
            amber="#B7860B", red="#B3403A", gray="#8A939B")

Panel = namedtuple("Panel", "x w cx x1")


def col(c):
    """A ROLE name ('orange') or a theme colour; anything else is passed through."""
    return ROLE.get(c, dict(ink=INK, body=BODY, muted=MUTED).get(c, c))


def tint(c, strength=0.14):
    """A light shade of a colour, for fills."""
    r, g, b = matplotlib.colors.to_rgb(col(c))
    return tuple(1 - strength * (1 - v) for v in (r, g, b))


def style():
    """rcParams for slide figures. canvas() and data_axes() call it."""
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Liberation Sans", "TeX Gyre Heros", "DejaVu Sans"],
        "font.size": SMALL_PT, "axes.labelsize": SMALL_PT, "axes.titlesize": BODY_PT,
        "xtick.labelsize": MIN_PT, "ytick.labelsize": MIN_PT, "legend.fontsize": SMALL_PT,
        "legend.frameon": False,
        "text.color": BODY, "axes.labelcolor": BODY, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.edgecolor": "#9AA1AB", "axes.linewidth": 0.5, "lines.linewidth": 1.0, "lines.markersize": 3,
        "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2, "ytick.major.size": 2,
        "xtick.major.pad": 1.2, "ytick.major.pad": 1.2, "axes.labelpad": 1.2,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": "#DDE2E9", "grid.linewidth": 0.5, "axes.axisbelow": True,
        "mathtext.fontset": "stixsans",
        "pdf.fonttype": 42, "savefig.dpi": 600,
    })


def canvas(w_mm=TEXT_W, h_mm=45.0):
    """(fig, cv): a figure of exactly w x h mm and a drawing axes whose data units are mm."""
    style()
    fig = plt.figure(figsize=(w_mm * MM, h_mm * MM))
    cv = fig.add_axes([0, 0, 1, 1])
    cv.set_xlim(0, w_mm)
    cv.set_ylim(0, h_mm)
    cv.axis("off")
    return fig, cv


def panels(width=TEXT_W, n=3, gap=3.0, left=0.0):
    """n equal panels side by side: Panel(x, w, cx, x1) in mm."""
    w = (width - left - gap * (n - 1)) / n
    return [Panel(left + i * (w + gap), w, left + i * (w + gap) + w / 2, left + i * (w + gap) + w)
            for i in range(n)]


def data_axes(fig, x, y, w, h):
    """Axes for real data, its plotting box at (x, y) mm from the bottom-left, size w x h mm.
    Leave ~8 mm on the left and ~7 mm below for tick numbers and axis names."""
    style()
    W, H = fig.get_size_inches() / MM
    return fig.add_axes([x / W, y / H, w / W, h / H])


# ---- drawing primitives ------------------------------------------------------------------------
def text(cv, x, y, s, size=SMALL_PT, color="body", ha="center", va="center", bold=False, **kw):
    return cv.text(x, y, s, fontsize=size, color=col(color), ha=ha, va=va,
                   fontweight="bold" if bold else "normal", zorder=5, **kw)


def heading(cv, x, y, s, color="blue", ha="center"):
    """Panel heading in the colour of the thing the panel shows; y = baseline (headings line up)."""
    return text(cv, x, y, s, size=BODY_PT, color=color, ha=ha, va="baseline", bold=True)


def explain(cv, x, y_top, lines, color="body", ha="center", size=SMALL_PT):
    """1-3 lines of explanation BELOW a panel's drawing (y_top = top of the first line)."""
    lines = lines.split("\n") if isinstance(lines, str) else lines
    first = y_top - 0.8 * size * 0.3528                     # baselines, so that panels line up
    return [text(cv, x, first - i * 1.4 * size * 0.3528, s, size=size, color=color, ha=ha, va="baseline")
            for i, s in enumerate(lines)]


def node(cv, x, y, r=1.5, color="blue", label=None, below=False, fill=True):
    cv.add_patch(Circle((x, y), r, fc=col(color) if fill else "white", ec=col(color) if not fill else INK,
                        lw=0.45, zorder=3))
    if label:
        text(cv, x, y - r - 0.6 if below else y + r + 0.6, label, va="top" if below else "bottom")


def capsule(cv, cx, cy, w, h, color="gray", strength=0.12):
    """Rounded capsule centred at (cx, cy): a group of things (a pair, a residue, a block)."""
    cv.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle=f"round,pad=0,rounding_size={min(w, h) / 2.6}",
                                fc=tint(color, strength), ec=col(color), lw=0.6, zorder=2))


def box(cv, cx, cy, w, h, label="", color="gray", bold=False, strength=0.12):
    """Labelled rounded box (block diagram)."""
    cv.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0,rounding_size=1.2",
                                fc=tint(color, strength), ec="none", zorder=2))
    if label:
        text(cv, cx, cy, label, color="ink", bold=bold, linespacing=1.3)


def line(cv, p, q, color="gray", lw=1.0, dashed=False, zorder=1):
    cv.plot([p[0], q[0]], [p[1], q[1]], color=col(color), lw=lw, ls=(0, (3, 2)) if dashed else "-",
            solid_capstyle="round", zorder=zorder)


def arrow(cv, p, q, color="gray", lw=0.8, bend=0.0, head=4.5, dashed=False, zorder=2):
    cv.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=head, color=col(color), lw=lw,
                                 connectionstyle=f"arc3,rad={bend}", shrinkA=0, shrinkB=0,
                                 ls=(0, (3, 2)) if dashed else "-", zorder=zorder))


def ring(cv, x, y, r=2.6, color="ink", lw=0.8):
    """Circle around the element the text talks about."""
    cv.add_patch(Circle((x, y), r, fill=False, ec=col(color), lw=lw, zorder=4))


def star(cv, x, y, color="orange", size=4.5):
    cv.plot([x], [y], marker="*", ms=size, color=col(color), mew=0, ls="none", zorder=4)


def graph(cv, pos, edges, color="blue", r=1.3, labels=False):
    """Small graph. pos = {name: (x, y)}, edges = [(u, v, colour)], node colour `color`."""
    for u, v, c in edges:
        line(cv, pos[u], pos[v], c, lw=1.1)
    for name, (x, y) in pos.items():
        node(cv, x, y, r=r, color=color, label=name if labels else None)


def _text_width_mm(fig, t):
    fig.canvas.draw()
    return t.get_window_extent(fig.canvas.get_renderer()).width / fig.dpi / MM


def legend(fig, cv, y, items, x=None, width=TEXT_W, gap=4.0):
    """Shared key in one row BELOW the panels. items = [(kind, colour, label)], kind in
    'line' | 'dash' | 'dot' | 'square' | 'star'. Centred on `width` unless x (left edge) is given."""
    ts = [text(cv, 0, y, label, ha="left") for _, _, label in items]
    ws = [6.0 + _text_width_mm(fig, t) for t in ts]
    x = (width - sum(ws) - gap * (len(items) - 1)) / 2 if x is None else x
    for (kind, color, _), t, w in zip(items, ts, ws):
        if kind in ("line", "dash"):
            line(cv, (x, y), (x + 4.5, y), color, lw=1.4, dashed=kind == "dash")
        elif kind == "dot":
            node(cv, x + 2.2, y, r=1.1, color=color)
        elif kind == "square":
            box(cv, x + 2.2, y, 3.2, 2.6, color=color, strength=0.9)
        elif kind == "star":
            star(cv, x + 2.2, y, color)
        t.set_position((x + 6.0, y))
        x += w + gap


def threshold(ax, x, label=None, color="orange"):
    """Dashed cut-off line on a histogram or curve, with its value."""
    ax.axvline(x, color=col(color), lw=0.9, ls=(0, (4, 2)))
    if label:
        ax.annotate(label, (x, 0.97), xycoords=ax.get_xaxis_transform(), xytext=(2, 0),
                    textcoords="offset points", fontsize=MIN_PT, color=col(color), ha="left", va="top")


# ---- checks and output -------------------------------------------------------------------------
def _texts(fig):
    out = list(fig.texts)
    for leg in fig.legends:
        out += leg.get_texts()
    for ax in fig.axes:
        out += ax.texts
        if ax.get_legend():
            out += ax.get_legend().get_texts()
        if ax.axison:
            out += [ax.xaxis.label, ax.yaxis.label, ax.title]
            for axis in (ax.xaxis, ax.yaxis):
                lo, hi = sorted(axis.get_view_interval())
                out += [t.label1 for t in axis.get_major_ticks() if lo - 1e-9 <= t.get_loc() <= hi + 1e-9]
    return [t for t in out if t.get_visible() and t.get_text().strip()]


def check(fig):
    """[(level, message)]: ERROR = fix it, WARN = look at the preview."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.get_size_inches() / MM
    out = []
    if W > TEXT_W + 0.6:
        out.append(("ERROR", f"figure is {W:.0f} mm wide; the slide text width is {TEXT_W:.0f} mm"))
    if H > MAX_H + 0.6:
        out.append(("WARN", f"figure is {H:.0f} mm high; more than ~{MAX_H:.0f} mm does not fit under a title"))
    boxes = []
    for t in _texts(fig):
        s = t.get_text().replace("\n", " ")[:30]
        if t.get_fontsize() < MIN_PT - 0.05:
            out.append(("ERROR", f"text '{s}' is {t.get_fontsize():.1f} pt (minimum {MIN_PT})"))
        bb = t.get_window_extent(r)
        if bb.x0 < -1 or bb.y0 < -1 or bb.x1 > fig.bbox.width + 1 or bb.y1 > fig.bbox.height + 1:
            out.append(("ERROR", f"text '{s}' is cut off at the edge of the figure"))
        boxes.append((s, bb.shrunk(0.96, 0.82)))
    for i, (a, ba) in enumerate(boxes):
        for b, bb in boxes[i + 1:]:
            if ba.overlaps(bb):
                out.append(("WARN", f"texts overlap: '{a}' and '{b}'"))
    return out


def save(fig, path, preview=True, strict=True):
    """Save `path` (.pdf, exact size) and `<name>_preview.png`, print the checks. With strict (default) the
    script stops with an error while the figure breaks a rule. Look at the preview before using the figure."""
    problems = check(fig)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    W, H = fig.get_size_inches() / MM
    fig.savefig(path, format="pdf", metadata={"Creator": "slidefig", "CreationDate": None})
    if preview:
        fig.savefig(os.path.splitext(path)[0] + "_preview.png", dpi=300)
    plt.close(fig)
    for level, msg in problems:
        print(f"[slidefig] {level} {msg}")
    print(f"[slidefig] {path}: {W:.0f} x {H:.0f} mm -> \\includegraphics{{{path}}}  (no width/height)")
    if strict and any(level == "ERROR" for level, _ in problems):
        raise SystemExit(f"slidefig: fix the errors above ({path})")
    return problems
