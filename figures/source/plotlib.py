"""A small plotting library that writes TikZ (Python standard library only).

The report's figures are drawn from the CSV and JSON files in results/ by
make_figures.py, which uses these helpers. pgfplots is not used so that the
figures build with a basic TeX installation; coordinates are computed here
and the TikZ output uses the document's fonts.
"""
import math

# Okabe-Ito colours, distinguishable with the common colour-vision deficiencies.
PALETTE = {
    "black": "000000",
    "orange": "E69F00",
    "sky": "56B4E9",
    "green": "009E73",
    "yellow": "F0E442",
    "blue": "0072B2",
    "vermilion": "D55E00",
    "purple": "CC79A7",
    "grey": "8C8C8C",
}

VARIANT_STYLE = {
    "empty": ("grey", "o", "dotted"),
    "baseline": ("grey", "square*", "solid"),
    "v1.0.0": ("sky", "triangle*", "solid"),
    "v1.1.0": ("green", "diamond*", "solid"),
    "v1.2.0": ("orange", "pentagon*", "solid"),
    "v1.3.0": ("purple", "square", "solid"),
    "v2.0.0": ("blue", "*", "solid"),
    "v2.0.0:untyped": ("blue", "o", "dashed"),
    "v2.0.0-allfixes": ("vermilion", "x", "solid"),
}


def colour_definitions():
    return "".join(f"\\definecolor{{fig{name}}}{{HTML}}{{{value}}}\n" for name, value in PALETTE.items())


def tex_escape(text):
    return (
        str(text)
        .replace("\\", "\\textbackslash{}")
        .replace("&", "\\&")
        .replace("%", "\\%")
        .replace("#", "\\#")
        .replace("_", "\\_")
        .replace("$", "\\$")
    )


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def nice_ticks(lo, hi, count=5):
    """Round tick values covering [lo, hi]."""
    if hi <= lo:
        hi = lo + 1
    raw = (hi - lo) / count
    magnitude = 10 ** math.floor(math.log10(raw))
    step = min((m * magnitude for m in (1, 2, 2.5, 5, 10) if m * magnitude >= raw), default=10 * magnitude)
    start = math.floor(lo / step) * step
    ticks = []
    t = start
    while t <= hi + step * 1e-9:
        ticks.append(round(t, 10))
        t += step
    return ticks


def tick_label(value):
    if value == 0:
        return "0"
    if abs(value) >= 10000:
        exponent = int(math.floor(math.log10(abs(value))))
        mantissa = value / 10 ** exponent
        if abs(mantissa - round(mantissa)) < 1e-9:
            return f"${int(round(mantissa))}\\times10^{{{exponent}}}$" if round(mantissa) != 1 else f"$10^{{{exponent}}}$"
        return f"{value:,.0f}".replace(",", "\\,")
    if abs(value - round(value)) < 1e-9:
        return f"{int(round(value))}"
    return f"{value:g}"


class Axis:
    """A rectangular plot area of width x height centimetres."""

    def __init__(self, width, height, x_range, y_range, x_log=False, y_log=False, origin=(0, 0)):
        self.width, self.height = width, height
        self.x_range, self.y_range = x_range, y_range
        self.x_log, self.y_log = x_log, y_log
        self.ox, self.oy = origin
        self.out = []

    def _scale(self, value, bounds, log, length):
        lo, hi = bounds
        if log:
            value, lo, hi = math.log10(value), math.log10(lo), math.log10(hi)
        return (value - lo) / (hi - lo) * length

    def x(self, value):
        return self.ox + self._scale(value, self.x_range, self.x_log, self.width)

    def y(self, value):
        return self.oy + self._scale(value, self.y_range, self.y_log, self.height)

    def point(self, x, y):
        return f"({fmt(self.x(x))},{fmt(self.y(y))})"

    def frame(self, x_ticks, y_ticks, x_label=None, y_label=None, x_tick_labels=None, y_tick_labels=None, grid=True):
        o = self.out
        x0, y0, x1, y1 = self.ox, self.oy, self.ox + self.width, self.oy + self.height
        if grid:
            for t in y_ticks:
                o.append(f"\\draw[black!12, line width=0.3pt] ({fmt(x0)},{fmt(self.y(t))}) -- ({fmt(x1)},{fmt(self.y(t))});")
        o.append(f"\\draw[black!70, line width=0.4pt] ({fmt(x0)},{fmt(y1)}) -- ({fmt(x0)},{fmt(y0)}) -- ({fmt(x1)},{fmt(y0)});")
        for i, t in enumerate(x_ticks):
            label = x_tick_labels[i] if x_tick_labels else tick_label(t)
            o.append(f"\\draw[black!70, line width=0.4pt] ({fmt(self.x(t))},{fmt(y0)}) -- ++(0,-0.08) node[below, inner sep=1.5pt] {{{label}}};")
        for i, t in enumerate(y_ticks):
            label = y_tick_labels[i] if y_tick_labels else tick_label(t)
            o.append(f"\\draw[black!70, line width=0.4pt] ({fmt(x0)},{fmt(self.y(t))}) -- ++(-0.08,0) node[left, inner sep=1.5pt] {{{label}}};")
        if x_label:
            o.append(f"\\node[below=0.55cm, anchor=north] at ({fmt((x0 + x1) / 2)},{fmt(y0)}) {{{x_label}}};")
        if y_label:
            o.append(f"\\node[rotate=90, anchor=south] at ({fmt(x0 - 1.0)},{fmt((y0 + y1) / 2)}) {{{y_label}}};")

    def line(self, points, colour, mark="*", dash="solid", width=0.8, mark_size=1.4):
        points = [(x, y) for x, y in points if y is not None]
        if not points:
            return
        path = " -- ".join(self.point(x, y) for x, y in points)
        self.out.append(f"\\draw[fig{colour}, line width={width}pt, {dash}] {path};")
        if mark:
            for x, y in points:
                self.out.append(f"\\node[fig{colour}, inner sep=0pt] at {self.point(x, y)} {{\\tikz\\draw[fig{colour}, fill=fig{colour}, line width=0.4pt] plot[mark={mark}, mark size={mark_size}pt] coordinates {{(0,0)}};}};")

    def error_bars(self, points, colour, cap=0.05):
        for x, lo, hi in points:
            if lo is None or hi is None:
                continue
            px = fmt(self.x(x))
            self.out.append(f"\\draw[fig{colour}, line width=0.4pt] ({px},{fmt(self.y(lo))}) -- ({px},{fmt(self.y(hi))});")
            for v in (lo, hi):
                self.out.append(f"\\draw[fig{colour}, line width=0.4pt] ({fmt(self.x(x) - cap)},{fmt(self.y(v))}) -- ({fmt(self.x(x) + cap)},{fmt(self.y(v))});")

    def bar(self, x_left, x_right, y_low, y_high, colour, pattern=None, label=None, label_position="above"):
        """A bar between data x positions given in centimetres from the axis origin."""
        style = f"fill=fig{colour}, draw=fig{colour}!60!black, line width=0.3pt"
        if pattern:
            style = f"fill=fig{colour}!35, draw=fig{colour}!60!black, line width=0.3pt, pattern color=fig{colour}"
        self.out.append(f"\\fill[{style}] ({fmt(self.ox + x_left)},{fmt(self.y(y_low))}) rectangle ({fmt(self.ox + x_right)},{fmt(self.y(y_high))});")
        self.out.append(f"\\draw[fig{colour}!60!black, line width=0.3pt] ({fmt(self.ox + x_left)},{fmt(self.y(y_low))}) rectangle ({fmt(self.ox + x_right)},{fmt(self.y(y_high))});")
        if label is not None:
            self.out.append(f"\\node[{label_position}, inner sep=1pt, font=\\scriptsize] at ({fmt(self.ox + (x_left + x_right) / 2)},{fmt(self.y(y_high))}) {{{label}}};")

    def text(self, x, y, content, anchor="center", font="\\scriptsize", data=True):
        px, py = (self.x(x), self.y(y)) if data else (self.ox + x, self.oy + y)
        self.out.append(f"\\node[anchor={anchor}, inner sep=1pt, font={font}] at ({fmt(px)},{fmt(py)}) {{{content}}};")


def legend(entries, x, y, columns=1, column_width=3.2, row_height=0.42):
    """entries: (colour, mark, dash, label) or (colour, 'box', None, label)."""
    out = []
    for i, (colour, mark, dash, label) in enumerate(entries):
        cx = x + (i % columns) * column_width
        cy = y - (i // columns) * row_height
        if mark == "box":
            out.append(f"\\fill[fig{colour}, draw=fig{colour}!60!black, line width=0.3pt] ({fmt(cx)},{fmt(cy - 0.1)}) rectangle ({fmt(cx + 0.35)},{fmt(cy + 0.1)});")
        else:
            out.append(f"\\draw[fig{colour}, line width=0.8pt, {dash or 'solid'}] ({fmt(cx)},{fmt(cy)}) -- ({fmt(cx + 0.5)},{fmt(cy)});")
            if mark:
                out.append(f"\\node[inner sep=0pt] at ({fmt(cx + 0.25)},{fmt(cy)}) {{\\tikz\\draw[fig{colour}, fill=fig{colour}, line width=0.4pt] plot[mark={mark}, mark size=1.4pt] coordinates {{(0,0)}};}};")
        out.append(f"\\node[anchor=west, inner sep=1pt, font=\\scriptsize] at ({fmt(cx + 0.6)},{fmt(cy)}) {{{label}}};")
    return out


def picture(body, comment):
    lines = [f"% {line}" for line in comment.strip().split("\n")]
    return "\n".join(lines) + "\n\\begin{tikzpicture}[font=\\footnotesize]\n" + colour_definitions() + "\n".join(body) + "\n\\end{tikzpicture}\n"
