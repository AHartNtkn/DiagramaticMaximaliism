#!/usr/bin/env python3
"""Render the exact Q192 teaching figure and its two comparison drawings.

Run: python Q192-draw.py
Requires matplotlib. All connections are generated from native relation tables;
white under-strokes make unmarked intersections nonjunctions.
"""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch
import matplotlib.patheffects as pe

OUT = Path(__file__).resolve().parent
INK = "#17263a"
MUTED = "#526277"
KEEP = "#215c79"
FLIP = "#8b4267"
PAPER = "#ffffff"
PALE = "#f1f5f8"
WARN = "#a33d29"
RULES = {"K": [(0, 0), (1, 1)], "F": [(0, 1), (1, 0)]}
BASE = [("A", "B", "F"), ("B", "D", "F"),
        ("A", "C", "K"), ("C", "D", "K"), ("D", "E", "F")]


def page(w, h):
    fig, ax = plt.subplots(figsize=(w / 100, h / 100), dpi=160)
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor(PAPER)
    return fig, ax


def text(ax, x, y, s, size=17, weight="normal", color=INK,
         ha="left", va="top", **kw):
    return ax.text(x, y, s, fontsize=size, fontfamily="DejaVu Sans",
                   fontweight=weight, color=color, ha=ha, va=va, **kw)


def panel(ax, x, y, w, h, color=PALE):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                  boxstyle="round,pad=0,rounding_size=16",
                  facecolor=color, edgecolor="none", zorder=-10))


def stroke(ax, p, q, color=INK, width=2.4, linestyle="-", z=2):
    line, = ax.plot([p[0], q[0]], [p[1], q[1]], color=color,
                    lw=width, linestyle=linestyle, solid_capstyle="round", zorder=z)
    line.set_path_effects([pe.Stroke(linewidth=width + 5.3, foreground=PAPER),
                          pe.Normal()])


def dot(ax, x, y, label, radius=12, color=INK, face=PAPER):
    ax.add_patch(Circle((x, y), radius, facecolor=face, edgecolor=color,
                        lw=1.8, zorder=5))
    text(ax, x, y + 0.5, str(label), size=12, color=color,
         ha="center", va="center", zorder=6)


def cable(ax, u, v, kind, positions, labelpos=None, show_label=True):
    color = KEEP if kind == "K" else FLIP
    for a, b in RULES[kind]:
        p = (positions[u][0], positions[u][1] + (2 * a - 1) * 22)
        q = (positions[v][0], positions[v][1] + (2 * b - 1) * 22)
        stroke(ax, p, q, color)
    if show_label:
        if labelpos is None:
            labelpos = ((positions[u][0] + positions[v][0]) / 2,
                        (positions[u][1] + positions[v][1]) / 2 - 24)
        text(ax, *labelpos, kind, size=15, weight="bold", color=color,
             ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.16", fc=PAPER, ec="none"), zorder=8)


def graph(ax, origin, changed=False, unfolded=False, labels=True):
    ox, oy = origin
    positions = {"A": (ox + 35, oy + 160), "B": (ox + 175, oy + 45),
                 "C": (ox + 175, oy + 275), "D": (ox + 350, oy + 160),
                 "E": (ox + 500, oy + 160)}
    native_name = {v: v for v in positions}
    edges = [(u, v, "F" if changed and (u, v) == ("C", "D") else k)
             for u, v, k in BASE]
    if unfolded:
        positions["D"] = (ox + 350, oy + 50)
        positions["E"] = (ox + 500, oy + 50)
        positions["Dcopy"] = (ox + 350, oy + 275)
        native_name["Dcopy"] = "D"
        edges = [(u, "Dcopy" if (u, v) == ("C", "D") else v, k)
                 for u, v, k in edges]
    for u, v, k in edges:
        cable(ax, u, v, k, positions)
    for v, (x, y) in positions.items():
        if labels:
            text(ax, x, y - 55, native_name[v], size=18, weight="bold", ha="center")
        dot(ax, x, y - 22, 0)
        dot(ax, x, y + 22, 1)
    return {"changed": changed, "unfolded": unfolded,
            "positions": positions, "native_names": native_name,
            "rules": edges,
            "ports": [[v, b] for v in positions for b in (0, 1)],
            "connections": [[[u, a], [v, b]] for u, v, k in edges
                            for a, b in RULES[k]]}


def legend(ax, x, y, kind):
    p = {"u": (x, y + 63), "v": (x + 160, y + 63)}
    cable(ax, "u", "v", kind, p, show_label=False)
    for v in p:
        dot(ax, p[v][0], p[v][1] - 22, 0)
        dot(ax, p[v][0], p[v][1] + 22, 1)
    title = "K  Keep the setting" if kind == "K" else "F  Flip the setting"
    pairs = "Allowed pairs: 00, 11" if kind == "K" else "Allowed pairs: 01, 10"
    text(ax, x - 12, y - 5, title, size=17, weight="bold")
    text(ax, x - 12, y + 103, pairs, size=15, color=MUTED)


def save(fig, stem):
    fig.savefig(OUT / (stem + ".png"), dpi=160, facecolor=PAPER)
    fig.savefig(OUT / (stem + ".svg"), facecolor=PAPER)
    plt.close(fig)


def teaching():
    fig, ax = page(1400, 1160)
    text(ax, 45, 29, "ONE VARIABLE, ONE SETTING", size=28, weight="bold")
    text(ax, 45, 77, "Two alternative specifications. Each name has one 0/1 value per panel. Every link must hold.",
         size=18, color=MUTED)
    legend(ax, 75, 126, "K")
    legend(ax, 400, 126, "F")
    text(ax, 745, 127, "READING THE MARKS", size=16, weight="bold")
    text(ax, 745, 164, "Each dot is one possible value of a named variable.\n"
         "Join only at dots; unmarked crossings do not join.\n"
         "Trace a line to propagate a proposed value.\n"
         "Both routes end at the very same pair of D dots.", size=16, linespacing=1.5)
    panel(ax, 35, 300, 655, 530)
    panel(ax, 710, 300, 655, 530)
    text(ax, 60, 322, "1   Two routes agree", size=21, weight="bold")
    text(ax, 735, 322, "2   Change only the C–D link", size=21, weight="bold")
    left = graph(ax, (80, 402))
    right = graph(ax, (755, 402), changed=True)
    text(ax, 60, 730, "Start A = 0.  A–B–D gives D = 0.\n"
         "A–C–D also gives D = 0.  Then E = 1.", size=16, linespacing=1.5)
    text(ax, 735, 730, "Start A = 0.  A–B–D gives D = 0.\n"
         "A–C–D gives D = 1.  One D cannot be both.", size=16, linespacing=1.5)
    text(ax, 50, 854, "WORK WITH THE FIGURE", size=16, weight="bold")
    text(ax, 50, 889, "Trace both panels again from A = 1.  Explain why the verdicts stay the same.\n"
         "There are 3 flip links on the left and 4 on the right.  Why does counting all flips fail?\n"
         "Why can the branch to E change E’s value without causing a contradiction?", size=17, linespacing=1.55)
    panel(ax, 35, 1010, 1330, 115, color="#e8f0ed")
    text(ax, 55, 1024, "RECONSTRUCT THE REASON", size=15, weight="bold")
    text(ax, 55, 1055, "Two flips cancel. A route returning to the same variable must return to the same value.\n"
         "Choose a start value, propagate, and check every rule when routes meet.", size=16, linespacing=1.45)
    save(fig, "Q192-figure")
    return {"left": left, "right": right}


def ablation():
    fig, ax = page(1400, 760)
    text(ax, 45, 25, "DESIGN TEST: DRAW D ONCE, OR DRAW ITS NAME TWICE?", size=24, weight="bold")
    text(ax, 45, 72, "Both labelled drawings state the same inconsistent native constraints. Only endpoint identification changes.",
         size=16, color=MUTED)
    panel(ax, 35, 123, 655, 492)
    panel(ax, 710, 123, 655, 492)
    text(ax, 60, 145, "One pair of D dots", size=21, weight="bold")
    text(ax, 735, 145, "Two printed D labels", size=21, weight="bold")
    left = graph(ax, (80, 232), changed=True)
    right = graph(ax, (755, 232), changed=True, unfolded=True)
    text(ax, 60, 565, "Tracing from A = 0 reaches both D dots.", size=16)
    text(ax, 735, 565, "Each drawn pair receives only one traced value.", size=16)
    text(ax, 45, 643, "A reader who traces connections but does not equate repeated labels detects the conflict only on the left.\n"
         "Matching the two D labels repairs the right drawing. A symbolic reader can perform that repair.\n"
         "This tests a specified reading operation; it does not prove that the right drawing loses native information.",
         size=17, linespacing=1.55)
    save(fig, "Q192-ablation")
    return {"merged": left, "split": right}


def immediate():
    fig, ax = page(1400, 690)
    text(ax, 45, 25, "IMMEDIATE-ANSWER BASELINE", size=25, weight="bold")
    text(ax, 45, 73, "Same native constraints. One displayed value per variable makes the shown answer directly readable.",
         size=17, color=MUTED)
    for side, changed in enumerate((False, True)):
        ox = 70 + side * 675
        panel(ax, ox - 35, 132, 655, 390)
        text(ax, ox - 10, 151, "Valid assignment" if not changed else "Candidate fails at C–D", size=21, weight="bold")
        ps = {"A": (ox + 45, 330), "B": (ox + 185, 235),
              "C": (ox + 185, 435), "D": (ox + 350, 330), "E": (ox + 500, 330)}
        vals = {"A": 0, "B": 1, "C": 0, "D": 0, "E": 1}
        for u, v, k in BASE:
            kk = "F" if changed and (u, v) == ("C", "D") else k
            bad = changed and (u, v) == ("C", "D")
            stroke(ax, ps[u], ps[v], WARN if bad else MUTED, width=3 if bad else 2)
            tx = (ps[u][0] + ps[v][0]) / 2
            ty = (ps[u][1] + ps[v][1]) / 2 - 17
            text(ax, tx, ty, kk + ("  ×" if bad else ""), size=16, weight="bold",
                 ha="center", color=WARN if bad else MUTED,
                 bbox=dict(fc=PAPER, ec="none", pad=1))
        for v, (x, y) in ps.items():
            ax.add_patch(Circle((x, y), 24, facecolor=PAPER, edgecolor=INK, lw=2, zorder=4))
            text(ax, x, y, f"{v}={vals[v]}", size=14, ha="center", va="center", zorder=5)
    text(ax, 45, 550, "Left: A=0, B=1, C=0, D=0, E=1. Complementing every value gives the other solution.\n"
         "Right: both choices of A force B=1−A, C=A and D=A; the changed link also requires D=1−A.\n"
         "Thus no assignment exists: both choices for A lead to incompatible demands on D.",
         size=17, linespacing=1.6)
    save(fig, "Q192-immediate-baseline")


def main():
    data = {"rule_tables": RULES, "teaching": teaching(), "ablation": ablation()}
    immediate()
    (OUT / "Q192-figure-data.json").write_text(json.dumps(data, indent=2) + "\n")
    print("Rendered teaching, ablation and immediate-answer figures (PNG and SVG).")


if __name__ == "__main__":
    main()
