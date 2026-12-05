#!/usr/bin/env python3
"""Regenerate the exact Q178 SVG/PNG figures from verification.json.

Requires Matplotlib. The verification engine itself uses only the standard
library and does not depend on this drawing program.
"""

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "verification.json").read_text())
BLUE, ORANGE, DARK, GRAY = "#17679d", "#b85c18", "#183449", "#647483"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                     "svg.fonttype": "none", "figure.facecolor": "white"})


def support(s):
    return "{" + ", ".join(s) + "}"


def finish(fig, name):
    fig.savefig(ROOT / (name + ".svg"), bbox_inches="tight")
    fig.savefig(ROOT / (name + ".png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def draw_graph(ax, source, pos, title, fills=(), missing=()):
    ax.set_aspect("equal")
    ax.set_xlim(-1.25, 1.25)
    ax.set_ylim(-1.25, 1.25)
    ax.axis("off")
    ax.set_title(title, fontweight="bold", color=DARK, fontsize=13, pad=14)
    for ids, color in fills:
        ax.add_patch(Polygon([pos[i] for i in ids], facecolor=color,
                             edgecolor=color, alpha=.12, linewidth=2, zorder=0))
    for a, b in missing:
        x1, y1 = pos[a]; x2, y2 = pos[b]
        ax.plot([x1, x2], [y1, y2], color="#b8c2cc", linestyle="--", linewidth=1.4)
    for a, b in source["edges"]:
        x1, y1 = pos[a]; x2, y2 = pos[b]
        ax.plot([x1, x2], [y1, y2], color=GRAY, linewidth=2, zorder=1)
    for vertex in source["vertices"]:
        ax.add_patch(Circle(pos[vertex], .14, facecolor="white", edgecolor=DARK,
                            linewidth=1.6, zorder=2))
        ax.text(*pos[vertex], vertex, ha="center", va="center", fontsize=13,
                color=DARK, fontweight="bold", zorder=3)


def clique_figure():
    d = DATA["examples"]["graph_control"]
    fig = plt.figure(figsize=(14, 5.5))
    gs = fig.add_gridspec(1, 3, width_ratios=(1, 1, 1.32), wspace=.12)
    pos = {"u": (-.8, .8), "v": (.8, .8), "w": (-.8, -.8), "z": (.8, -.8)}
    ax0, ax1, ax2 = [fig.add_subplot(gs[i]) for i in range(3)]
    draw_graph(ax0, d["before"], pos, "Before: one qualifying support",
               fills=[(["u", "v", "z", "w"], BLUE)])
    draw_graph(ax1, d["after_delete_uv"], pos, "After the native act: delete uv",
               fills=[(["u", "w", "z"], BLUE), (["v", "w", "z"], ORANGE)],
               missing=[("u", "v")])
    ax0.text(0, -1.15, support(d["selected"]), ha="center", color=BLUE, fontsize=12)
    ax1.text(0, -1.15, "w and z belong to both supports", ha="center", color=GRAY, fontsize=10)
    ax2.axis("off")
    ax2.set_title("Exact reading and continuation", fontweight="bold", color=DARK,
                  fontsize=13, pad=14)
    rows = d["after_delete_uv"]["features"]
    table = ax2.table(cellText=[[support(s)] + ["1" if v in s else "0" for v in ["u", "v", "w", "z"]]
                               for s in rows],
                      colLabels=["Native support", "u", "v", "w", "z"],
                      colWidths=[.56, .11, .11, .11, .11], bbox=[0, .64, 1, .22])
    table.auto_set_font_size(False); table.set_fontsize(10)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#cfdae4")
        if r == 0: cell.set_facecolor("#edf3f8")
    ax2.text(.02, .52, "Pinned membership requirement", color=DARK, weight="bold", fontsize=11)
    for y, key, label in [(.42, "none", "None"), (.31, "u", "Keep u"), (.20, "w", "Keep w")]:
        alts = d["anchor_cases"][key]["alternatives"]
        ax2.text(.02, y, label, color=GRAY)
        ax2.text(.31, y, " or ".join(support(s) for s in alts), color=DARK, fontsize=10)
    ax2.text(.02, .07, "The swap u ↔ v exchanges the two rows.\nNo implicit member is chosen from the family.",
             color=GRAY, fontsize=10, linespacing=1.6)
    fig.suptitle("Q178  |  A structural feature does not supply a unique continuation", x=.02,
                 y=1.02, ha="left", fontsize=17, fontweight="bold", color=DARK)
    finish(fig, "Q178-clique")


def equation_figure():
    d = DATA["examples"]["equations"]
    fig = plt.figure(figsize=(14, 6.2))
    gs = fig.add_gridspec(1, 3, width_ratios=(.95, 1.15, 1.25), wspace=.16)
    axes = [fig.add_subplot(gs[i]) for i in range(3)]
    for ax in axes: ax.axis("off")
    titles = ["Native equations after replacement", "Derived irredundant explanations", "Native repair: make all rows satisfiable"]
    for ax, title in zip(axes, titles):
        ax.set_title(title, fontweight="bold", color=DARK, fontsize=12, pad=16)
    eqs = [("a", "x = 0"), ("b", "x + y = 1"), ("c", "y = 0"),
           ("d", "z = 0"), ("e", "y + z = 0")]
    tab = axes[0].table(cellText=eqs, colLabels=["Row ID", "Equation over F₂"],
                        colWidths=[.23, .77], bbox=[0, .36, 1, .54])
    tab.auto_set_font_size(False); tab.set_fontsize(12)
    for (r, c), cell in tab.get_celld().items():
        cell.set_edgecolor("#cfdae4")
        if r == 0: cell.set_facecolor("#edf3f8")
        if r == 2: cell.set_facecolor("#fff0e2")
    axes[0].text(.02, .23, "Before: b stored x = 1.\nIts native row ID remains b.\nOld explanation: {a, b}.",
                 color=GRAY, fontsize=11, linespacing=1.8)
    for i, s in enumerate(d["after_features"]):
        y = .80 - i * .27
        axes[1].text(.05, y, support(s), fontsize=17, color=[BLUE, ORANGE][i], weight="bold")
        axes[1].text(.05, y-.09, "XOR of these equations: 0 = 1", color=DARK, fontsize=11)
        axes[1].text(.05, y-.15, "Omit any one row: satisfiable", color=GRAY, fontsize=10)
    axes[1].text(.05, .17, "Both preserve the original row IDs a, b.\nInclusion minimality does not select\nthe smaller explanation.",
                 fontsize=11, color=GRAY, linespacing=1.7)
    axes[2].text(.03, .88, "Protect a and b; budget = 2 native acts", color=DARK, fontsize=11)
    for y, deleted, rows, model, color in [(.71, "{c, d}", "{a, b, e}", "011", ORANGE),
                                           (.43, "{c, e}", "{a, b, d}", "010", BLUE)]:
        axes[2].text(.03, y, "Delete " + deleted, fontsize=16, color=color, weight="bold")
        axes[2].text(.03, y-.09, "Remaining native rows: " + rows, fontsize=11, color=DARK)
        axes[2].text(.03, y-.15, "Unique model (x, y, z): " + model, fontsize=11, color=GRAY)
    axes[2].text(.03, .15, "Keep row d available → only {c, e}.\nIts two legal orders: (c, e) and (e, c).\nBudget = 1 → no authorized repair.",
                 fontsize=11, color=GRAY, linespacing=1.7, va="top")
    fig.suptitle("Q178  |  A second subject: derive a witness, then derive its source intervention", x=.02,
                 y=1.02, ha="left", fontsize=17, fontweight="bold", color=DARK)
    finish(fig, "Q178-equations")


def history_figure():
    d = DATA["examples"]["global_maximality_noncomposition"]
    fig, axes = plt.subplots(1, 3, figsize=(14, 5.8), gridspec_kw={"wspace": .16})
    pos = {"u": (-.55, .85), "v": (.55, .85), "w": (0, 0),
           "x": (-.95, -.65), "y": (.95, -.65)}
    for ax, source, title, note in zip(axes, [d["states"][i] for i in [0, 1, 3]],
        ["1. Select {u, v, w}", "2. Delete uv", "3. Later delete ux and vy"],
        ["Current exact selection: {u, v, w}", "No globally maximal subset of the old selection",
         "Fresh choices exist; the old selection stays ended"]):
        draw_graph(ax, source, pos, title)
        ax.text(0, -1.12, note, ha="center", va="center", fontsize=10, color=DARK, wrap=True)
    axes[1].text(0, -1.39, "Current supports: {u, w, x}, {v, w, y}", ha="center", color=GRAY, fontsize=10)
    axes[2].text(0, -1.39, "Endpoint recomputation gives {u, w}, {v, w}", ha="center", color=GRAY, fontsize=10)
    fig.suptitle("Q178  |  Equal endpoint availability does not establish continuous selection", x=.02,
                 y=1.02, ha="left", fontsize=17, fontweight="bold", color=DARK)
    finish(fig, "Q178-history")


if __name__ == "__main__":
    clique_figure()
    equation_figure()
    history_figure()
    print("Wrote three SVG figures and their PNG previews.")
