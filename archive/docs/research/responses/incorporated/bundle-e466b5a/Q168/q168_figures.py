#!/usr/bin/env python3
"""Draw exact Q168 figures. Requires matplotlib; verification does not.

Run beside q168_verify.py: python3 q168_figures.py
Output: Q168-calibration.svg/.png, Q168-same-counts.svg/.png and Q168-repair.svg/.png.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

from q168_verify import Device, compact, repaired


ROOT = Path(__file__).resolve().parent
INK = "#183448"
GREEN = "#0a786b"
ORANGE = "#bf511c"
MUTED = "#647480"
GRID = "#dce4e8"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "svg.fonttype": "none",
    "savefig.facecolor": "white",
})


def draw_marks(ax, positions, bits, y, labels=None, errors=()):
    for i, (p, bit) in enumerate(zip(positions, bits)):
        color = ORANGE if i in errors else GREEN
        ax.add_patch(Circle((p, y), 0.17, facecolor=color if bit else "white",
                            edgecolor=color if bit else INK, linewidth=2.0, zorder=4))
        if labels is not None:
            ax.text(p, y - 0.36, str(labels[i]), ha="center", va="top", fontsize=10,
                    color=INK)


def export(fig, name):
    fig.savefig(ROOT / (name + ".svg"), bbox_inches="tight")
    fig.savefig(ROOT / (name + ".png"), dpi=170, bbox_inches="tight")
    plt.close(fig)


def calibration_figure():
    fig = plt.figure(figsize=(13.2, 7.8))
    ax = fig.add_axes((0.06, 0.14, 0.88, 0.71))
    ax.set_xlim(-5.5, 6.4)
    ax.set_ylim(-0.55, 5.6)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    fig.text(0.065, 0.94, "Q168  |  The one unresolved neighborhood", fontsize=20,
             color=INK, weight="bold")
    fig.text(0.065, 0.89, "Same glyph size, unit spacing, threshold and device settings in every row.",
             color=MUTED, fontsize=12)

    rows = [(4.55, (-2, -1, 0, 1, 2), (0, 0, 1, 0, 0)),
            (2.55, (-2, -1, 0, 1), (1, 1, 0, 1)),
            (0.55, (-2, -1, 0, 1, 2), (1, 1, 0, 1, 1))]
    titles = ["Earlier: isolated fill", "Earlier: three flankers", "Additional: four flankers"]
    notes = ["Full report: 00100 in A and B\nFive addressed samples",
             "Target report: 0 in A and B\nSignals: 0.40 and 0.48",
             "Target report: A = 0; B = 1\nSignals: 0.44 and 0.52"]
    for (y, z, bits), title, note in zip(rows, titles, notes):
        ax.text(-5.45, y + 0.34, title, ha="left", va="bottom", color=INK,
                fontsize=12, weight="bold")
        ax.plot((-2.35, 2.35), (y, y), color=GRID, linewidth=1, zorder=1)
        draw_marks(ax, z, bits, y, labels=z)
        ax.text(2.85, y + 0.12, note, ha="left", va="center", color=INK,
                fontsize=11, linespacing=1.65)
        if y != 4.55:
            ax.annotate("read only this center", xy=(0, y + 0.22), xytext=(0, y + 0.65),
                        ha="center", va="bottom", color=ORANGE, fontsize=10,
                        arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 1.4})
    fig.text(0.065, 0.075,
             "Filled circle = 1. Outlined circle = an addressed 0. Coordinates and arrows are explanatory annotations.",
             color=MUTED, fontsize=10)
    fig.text(0.065, 0.035,
             "Constructed device records: A has (a,b) = (0.18,0.04); B has (0.22,0.04). Threshold = 0.50.",
             color=MUTED, fontsize=10)
    export(fig, "Q168-calibration")


def repair_figure():
    x = tuple(map(int, "0011011110000"))
    z0, z1 = compact(len(x)), repaired(len(x))
    d = Device(22, 4)
    y0, y1 = d.scan(x, z0), d.scan(x, z1)
    fig = plt.figure(figsize=(14.0, 9.4))
    ax = fig.add_axes((0.065, 0.13, 0.9, 0.73))
    ax.set_xlim(-0.6, 16.2)
    ax.set_ylim(-0.3, 7.55)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    fig.text(0.065, 0.945, "Q168  |  One extra empty position after every four glyphs", fontsize=20,
             color=INK, weight="bold")
    fig.text(0.065, 0.902, "Held-out subset S = {3, 4, 6, 7, 8, 9} of {1, ..., 13}. Device B; all rows use the same scale.",
             color=MUTED, fontsize=12)
    rows = [
        (6.55, "Native drawing: compact", z0, x, ()),
        (4.55, "Device B report: index 5 is falsely filled", z0, y0, (4,)),
        (2.55, "Native drawing: repaired; absent positions at 4, 9 and 14", z1, x, ()),
        (0.55, "Device B report: exact subset recovered", z1, y1, ()),
    ]
    for y, title, z, bits, errors in rows:
        ax.text(-0.48, y + 0.64, title, color=INK, fontsize=12, weight="bold")
        ax.plot((-0.35, 15.35), (y, y), color=GRID, linewidth=1, zorder=1)
        for p in range(16):
            ax.plot((p, p), (y - 0.045, y + 0.045), color=GRID, linewidth=1, zorder=1)
        if z == z1:
            for p in (4, 9, 14):
                ax.add_patch(Rectangle((p - 0.34, y - 0.25), 0.68, 0.5,
                                       facecolor="#f0f3f5", edgecolor="none", zorder=0))
                ax.text(p, y - 0.37, "gap", ha="center", va="top", fontsize=9, color=MUTED)
        draw_marks(ax, z, bits, y, labels=range(1, 14), errors=errors)
    fig.text(0.065, 0.075,
             "An outlined circle is a native 0 and retains its index. A gray gap has no glyph and no index.",
             color=MUTED, fontsize=11)
    fig.text(0.065, 0.035,
             "Same-object task change: both reports still give convex hull [3, 9]. Only the exact-subset task needs the repair.",
             color=MUTED, fontsize=11)
    export(fig, "Q168-repair")


def equal_counts_figure():
    x = (1, 1, 0, 1, 1, 1, 1, 1)
    bad = (0, 1, 2, 3, 4, 6, 7, 8)
    good = (0, 1, 2, 3, 5, 6, 7, 8)
    fig = plt.figure(figsize=(12.8, 6.6))
    ax = fig.add_axes((0.06, 0.18, 0.9, 0.63))
    ax.set_xlim(-0.6, 11.0)
    ax.set_ylim(-0.4, 3.8)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    fig.text(0.065, 0.94, "Q168  |  Same counts; one glyph moved", fontsize=20,
             color=INK, weight="bold")
    fig.text(0.065, 0.875,
             "Both: 8 glyphs, 7 filled, span 9; 6 distance-one pairs and 5 distance-two pairs.",
             color=MUTED, fontsize=12)
    for y, z, gap, title, response in (
        (2.65, bad, 5, "Run lengths 5 + 3: native index 3 is lost", "B reports 11111111"),
        (0.65, good, 4, "Run lengths 4 + 4: move only native index 5", "B reports 11011111"),
    ):
        ax.text(-0.48, y + 0.64, title, color=INK, fontsize=12, weight="bold")
        ax.plot((-0.35, 8.35), (y, y), color=GRID, linewidth=1, zorder=1)
        ax.add_patch(Rectangle((gap - 0.34, y - 0.25), 0.68, 0.5,
                               facecolor="#f0f3f5", edgecolor="none", zorder=0))
        draw_marks(ax, z, x, y, labels=range(1, 9))
        ax.text(gap, y - 0.37, "gap", ha="center", va="top", fontsize=9, color=MUTED)
        ax.text(8.65, y + 0.12, response, va="center", ha="left", fontsize=11,
                color=ORANGE if z == bad else GREEN)
    fig.text(0.065, 0.095,
             "Native subset in both rows: {1, 2, 4, 5, 6, 7, 8}. Index 5 moves from coordinate 4 to coordinate 5.",
             color=MUTED, fontsize=10.5)
    fig.text(0.065, 0.04,
             "Same 0.36 s acquisition cost under the example controller. Only the second row permits exact subset recovery.",
             color=MUTED, fontsize=10.5)
    export(fig, "Q168-same-counts")


if __name__ == "__main__":
    calibration_figure()
    equal_counts_figure()
    repair_figure()
    print("Created Q168-calibration.svg/.png, Q168-same-counts.svg/.png and Q168-repair.svg/.png")
