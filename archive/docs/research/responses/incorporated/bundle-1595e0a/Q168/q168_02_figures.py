#!/usr/bin/env python3
"""Create the supplied exact Q168-02 diagrams; requires matplotlib."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

from q168_02_verify import (
    M, H, History, Device, gate, dilate, area, render_wire, render_grid,
    layout_optimum, scan_grid, scan_wire, word,
)


ROOT = Path(__file__).resolve().parent
INK = "#17374c"
TEAL = "#087f8c"
ORANGE = "#bc4b24"
MUTED = "#647582"
GRID = "#e0e7ea"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                     "svg.fonttype": "none", "savefig.facecolor": "white"})


def paint(ax, pixels, color=TEAL):
    for x, y in sorted(pixels):
        ax.add_patch(Rectangle((x, y), 1, 1, facecolor=color, edgecolor="none"))


def export(fig, name):
    fig.savefig(ROOT / (name + ".svg"), bbox_inches="tight")
    fig.savefig(ROOT / (name + ".png"), bbox_inches="tight", dpi=170)
    plt.close(fig)


def primitives():
    fig, axes = plt.subplots(2, 3, figsize=(11.4, 7.9))
    fig.subplots_adjust(left=.06, right=.96, top=.83, bottom=.12, hspace=.48, wspace=.20)
    fig.suptitle("Q168-02  |  Derive the correspondence from illuminated pixels", x=.05,
                 ha="left", y=.96, fontsize=19, color=INK, weight="bold")
    fig.text(.05, .89, "Probe phases are the red square at (0,0) and the orange square at (0,1).",
             color=MUTED, fontsize=11)
    for row, bit in enumerate((0, 1)):
        for col, (name, pixels, pair) in enumerate((
            ("Thin wire", gate(bit), (bit, 0)),
            ("Wire widened horizontally", dilate(gate(bit), 1), (bit, bit)),
            ("Filled grid region", area(bit), (bit, bit)),
        )):
            ax = axes[row, col]
            paint(ax, pixels)
            for p, color in (((0, 0), "#8c2046"), ((0, 1), "#dc8b21")):
                ax.add_patch(Rectangle(p, 1, 1, facecolor="none", edgecolor=color, linewidth=1.6))
            ax.set_xlim(-5.6, 6.6)
            ax.set_ylim(5.7, -5.7)
            ax.set_aspect("equal")
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_visible(False)
            ax.set_title(f"{name}: state {bit}\nSampled pair {pair}", color=INK, fontsize=11, pad=8)
    fig.text(.05, .045,
             "Parallel wires mean no swap; crossed wires mean swap. Widening preserves the two terminal connections.\n"
             "The reader receives pixels and registered coordinates, without a medium name or a supplied response translation.",
             color=MUTED, fontsize=10, linespacing=1.6)
    export(fig, "Q168-02-primitives")


def trial_figure():
    h = History((1, 0, 1, 1), (0, 0, 0, 0))
    fig, axes = plt.subplots(2, 2, figsize=(14, 7.6), gridspec_kw={"width_ratios": [1, 1]})
    fig.subplots_adjust(left=.055, right=.97, top=.80, bottom=.13, hspace=.43, wspace=.20)
    fig.suptitle("Q168-02  |  Two trials, one native specimen", x=.05, ha="left", y=.96,
                 fontsize=21, color=INK, weight="bold")
    fig.text(.05, .89, "Native history u = 1011, v = 0000, so endpoint bits x = 1011. Read native panel 2.\n"
             "Only the inspected upper stage / endpoint row is shown; the full drawings retain both rows.",
             color=MUTED, fontsize=11.5, linespacing=1.5, va="top")
    for row, (name, z, label) in enumerate((
        ("D", (-2, 0, 1, 2), "one near + two far: 0.20 + 2c"),
        ("C", (-1, 0, 1, 2), "two near + one far: 0.40 + c"),
    )):
        for col, medium in enumerate(("wire", "grid")):
            ax = axes[row, col]
            pixels = render_wire(h, z, 1) if medium == "wire" else render_grid(h, z)
            pixels = frozenset((x, y) for x, y in pixels if y < 6)
            paint(ax, pixels)
            for i, p in enumerate(z, 1):
                ax.text(M * p + .5, 7.5, str(i), ha="center", va="top", fontsize=10, color=INK)
            ax.add_patch(Circle((.5, .5), 2.2, facecolor="none", edgecolor=ORANGE, linewidth=1.8))
            ax.set_xlim(-38, 39)
            ax.set_ylim(12, -8)
            ax.set_aspect("equal")
            ax.axis("off")
            kind = "Widened source wires" if medium == "wire" else "Matching grid pixels"
            ax.set_title(f"{name}: {kind}\n{label}", color=INK, fontsize=12, loc="left", pad=10)
    fig.text(.05, .06,
             "This native-preserving version moves only panel 1 after D=0; its worst-case acquisition costs eight ticks.\n"
             "Packing D and C into two rows lowers that cost to six ticks. The derived thresholds and design choices are unchanged.",
             color=MUTED, fontsize=10.5, linespacing=1.7)
    export(fig, "Q168-02-trials")


def packed_calibration():
    z = (-2, -1, 0, 1, 2)
    source_history = History((1, 0, 0, 1, 1), (0, 1, 0, 1, 1))
    target_history = History((0, 1, 0, 1, 1), (1, 1, 0, 0, 0))
    fig, axes = plt.subplots(1, 2, figsize=(13.8, 6.6))
    fig.subplots_adjust(left=.06, right=.97, top=.75, bottom=.23, wspace=.19)
    fig.suptitle("Q168-02  |  One loaded fixture, two informative rows", x=.05, y=.96,
                 ha="left", fontsize=20, color=INK, weight="bold")
    fig.text(.05, .88,
             "Source calibration: u = 10011, v = 01011.  Direct grid calibration: u = 01011, v = 11000.\n"
             "These are different known calibration histories. Later design choices concern the same unknown production history.",
             color=MUTED, fontsize=11, linespacing=1.6, va="top")
    for ax, medium, h in zip(axes, ("wire", "grid"), (source_history, target_history)):
        pixels = render_wire(h, z, 1) if medium == "wire" else render_grid(h, z)
        paint(ax, pixels)
        for y, label in ((0, "D"), (H, "C")):
            ax.add_patch(Circle((.5, y + .5), 2.2, facecolor="none", edgecolor=ORANGE, linewidth=1.8))
            ax.text(.5, y - 5.0, label, color=ORANGE, fontsize=12, weight="bold", ha="center")
        for i, p in enumerate(z, 1):
            ax.text(M * p + .5, 24.5, str(i), ha="center", va="top", color=INK, fontsize=10)
        ax.set_xlim(-39, 40)
        ax.set_ylim(30, -10)
        ax.set_aspect("equal")
        ax.axis("off")
        title = "Widened source: D in u, C in v" if medium == "wire" else "Direct grid: D in x, C in u"
        ax.set_title(title, loc="left", color=INK, fontsize=12, pad=12)
    fig.text(.05, .08,
             "Load: four ticks. Read D: one tick. If D=0, read C at the same column: one more tick.\n"
             "Five ticks in the high regime; six otherwise. Source transfer and direct target calibration tie on acquisition.",
             color=MUTED, fontsize=11, linespacing=1.7)
    export(fig, "Q168-02-packed-calibration")


def full_drawings():
    h = History(tuple(map(int, "0000001000111")), tuple(map(int, "1010101110110")))
    z = layout_optimum(13, 20, 8)["positions"]
    fig, axes = plt.subplots(2, 1, figsize=(15.0, 8.2))
    fig.subplots_adjust(left=.07, right=.98, top=.81, bottom=.15, hspace=.60)
    fig.suptitle("Q168-02  |  The same native history in two representations", x=.05, y=.96,
                 ha="left", fontsize=20, color=INK, weight="bold")
    fig.text(.05, .89, f"Held-out history: u = {word(h.u)},  v = {word(h.v)}.  Endpoint answer x = {word(h.x)}.",
             color=MUTED, fontsize=11.5)
    for ax, medium in zip(axes, ("wire", "grid")):
        pixels = render_wire(h, z) if medium == "wire" else render_grid(h, z)
        paint(ax, pixels)
        for i, p in enumerate(z, 1):
            ax.text(M * p + .5, 25, str(i), ha="center", va="top", color=INK, fontsize=10)
        for p in sorted(set(range(z[-1] + 1)) - set(z)):
            ax.add_patch(Rectangle((M * p - 5, -5), 11, 27, facecolor="#eff3f5", edgecolor="none", zorder=-1))
            ax.text(M * p + .5, 25, "gap", ha="center", va="top", color=MUTED, fontsize=8)
        ax.set_xlim(-12, M * z[-1] + 12)
        ax.set_ylim(33, -10)
        ax.set_aspect("equal")
        ax.axis("off")
        title = "Source: two actual swap stages; read both, then XOR" if medium == "wire" else "Target: endpoint row x above, first-stage row u below; v = u XOR x"
        ax.set_title(title, color=INK, loc="left", fontsize=12, pad=12)
    fig.text(.05, .075,
             "Both drawings preserve the complete history. The grid's auxiliary u row prevents an information-losing encoding.\n"
             "The selected target layout is exact in account A (d=0.01); source wires remain exact in all accounts.",
             color=MUTED, fontsize=11, linespacing=1.65)
    export(fig, "Q168-02-drawings")


def layouts():
    fig, ax = plt.subplots(figsize=(13, 5.3))
    fig.subplots_adjust(left=.06, right=.98, top=.80, bottom=.15)
    fig.suptitle("Q168-02  |  Optimal grid layouts derived from the physical gains", x=.05, y=.95,
                 ha="left", fontsize=18, color=INK, weight="bold")
    for y, far, title in ((4, 9, "Low c: span 16; 20 ties"),
                          (2, 12, "Middle c: span 17; 15 ties"),
                          (0, 16, "High c: span 19; 9 ties")):
        result = layout_optimum(13, 20, far)
        z = result["positions"]
        ax.text(-.5, y + .65, title, color=INK, weight="bold", fontsize=12)
        for p in range(19):
            ax.plot((p, p), (y - .08, y + .08), color=GRID, linewidth=1)
        for i, p in enumerate(z, 1):
            ax.add_patch(Rectangle((p - .18, y - .25), .36, .5, facecolor=TEAL, edgecolor="none"))
            ax.text(p, y - .42, str(i), ha="center", va="top", color=INK, fontsize=9)
    ax.set_xlim(-.7, 18.7)
    ax.set_ylim(-1, 5.2)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.text(.05, .035,
             "Bars show addressed columns, independently of their native bits. At n=13 the first two grid layouts beat wires; the third does not.",
             color=MUTED, fontsize=10.5)
    export(fig, "Q168-02-layouts")


if __name__ == "__main__":
    primitives()
    trial_figure()
    packed_calibration()
    full_drawings()
    layouts()
    print("Created five PNG/SVG explanatory figures")
