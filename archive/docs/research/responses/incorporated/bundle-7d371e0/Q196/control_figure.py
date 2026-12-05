#!/usr/bin/env python3
"""Draw the supplied Q196-r2 control before revealing either native verdict.

Requires matplotlib and numpy. The exact arithmetic and native completions
are in control_check.py; this script intentionally prints no verdict in the
figure. The selected common numerical pair is fixed in both interpretations.
"""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import numpy as np


def main():
    root = Path(__file__).resolve().parent
    out = root / "figures"
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 12,
        "svg.fonttype": "none", "axes.spines.top": False,
        "axes.spines.right": False, "axes.linewidth": 1.0,
        "savefig.facecolor": "white", "figure.facecolor": "white",
    })
    blue = "#27668B"
    orange = "#B9691B"
    ink = "#182832"
    triangle = np.array([[0, 0], [1, 0], [0, 1]])
    angles = np.linspace(0, np.pi / 2, 2001)
    disk = np.vstack(([0, 0], np.column_stack((np.cos(angles), np.sin(angles)))))
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 6.6), constrained_layout=False)
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.235, top=0.79, wspace=0.28)
    heading = fig.suptitle("One requested pair, two possible meanings", x=0.52, y=0.97,
                          fontsize=20, color=ink, fontweight="semibold")
    subtitle = fig.text(0.52, 0.89, r"The same requested numbers are selected in both panels: $x=y=2/3$.",
                        ha="center", fontsize=13, color=ink)

    descriptions = [
        ("Reported numerical magnitudes", r"$x=u=a$", r"$y=v=b$", disk),
        ("Contributions to the unit budget", r"$x=u=a^2$", r"$y=v=b^2$", triangle),
    ]
    for ax, (title, xlabel, ylabel, amplitude_region) in zip(axes, descriptions):
        ax.add_patch(Polygon(amplitude_region, closed=True, facecolor=orange,
                             edgecolor="none", alpha=0.13, zorder=1))
        ax.add_patch(Polygon(triangle, closed=True, facecolor=blue,
                             edgecolor="none", alpha=0.20, zorder=2))
        ax.add_patch(Polygon(triangle, closed=True, fill=False, edgecolor=blue,
                             linewidth=2.4, label="Portion account", zorder=3))
        ax.add_patch(Polygon(amplitude_region, closed=True, fill=False,
                             edgecolor=orange, linewidth=2.2, linestyle=(0, (6, 3)),
                             label="Amplitude account", zorder=4))
        value = 2 / 3
        ax.plot([value, value], [0, value], color="#76858C", linewidth=0.9,
                linestyle=(0, (2, 3)), zorder=5)
        ax.plot([0, value], [value, value], color="#76858C", linewidth=0.9,
                linestyle=(0, (2, 3)), zorder=5)
        ax.scatter([value], [value], s=66, color="#111111", edgecolor="white",
                   linewidth=1.0, zorder=6)
        ax.annotate(r"$q$", (value, value), xytext=(9, 8), textcoords="offset points",
                    fontsize=14, color=ink, zorder=7)
        ax.set_title(title, fontsize=15, pad=15, color=ink)
        ax.set_xlabel(xlabel, fontsize=15, labelpad=8, color=ink)
        ax.set_ylabel(ylabel, fontsize=15, labelpad=8, color=ink)
        ax.set_xlim(0, 1.04)
        ax.set_ylim(0, 1.04)
        ax.set_aspect("equal", adjustable="box")
        ticks = [0, 1 / 3, 2 / 3, 1]
        labels = ["0", r"$1/3$", r"$2/3$", "1"]
        ax.set_xticks(ticks, labels)
        ax.set_yticks(ticks, labels)
        ax.tick_params(axis="both", length=4, labelsize=12, colors=ink)
        ax.legend(loc="upper right", frameon=False, fontsize=10.5,
                  borderaxespad=0.15, handlelength=2.6)

    question_heading = fig.text(0.52, 0.095,
                                 "Predict for each account in each panel:", ha="center", fontsize=13,
                                 color=ink, fontweight="semibold")
    fig.text(0.52, 0.052,
             "Can a nonnegative third native reading complete the selected request?",
             ha="center", fontsize=13, color=ink)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    assert heading.get_window_extent(renderer).y0 > subtitle.get_window_extent(renderer).y1 + 4
    assert min(ax.xaxis.label.get_window_extent(renderer).y0 for ax in axes) > question_heading.get_window_extent(renderer).y1 + 4
    for suffix in ("svg", "png"):
        fig.savefig(out / ("control." + suffix), dpi=180)
    plt.close(fig)

    svg = ET.parse(out / "control.svg")
    visible = " ".join("".join(node.itertext()) for node in svg.iter()
                       if node.tag.endswith("}text"))
    assert not re.search(r"\b(?:yes|no|feasible|infeasible)\b", visible, flags=re.I), visible
    assert "Reported numerical magnitudes" in visible
    assert "Contributions to the unit budget" in visible
    print("Wrote prediction-first control.svg and control.png; no printed native verdict.")


if __name__ == "__main__":
    main()
