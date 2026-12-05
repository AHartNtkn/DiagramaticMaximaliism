#!/usr/bin/env python3
"""Render the Q177 figures from the exact certificate demonstration.

Requires matplotlib. The reconstruction/checker program itself is stdlib-only.
Run:
    python3 Q177-figures.py --input Q177-certificates.json --output .

The ruler axes show calibrated acquisition coordinates, not a promise that
one pixel in a rescaled exported figure is one physical acquisition pixel.
No calculations in this renderer replace the exact certificate verification.
"""

from __future__ import annotations

import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle


NAVY = "#172a3a"
BLUE = "#2369a8"
TEAL = "#087f71"
ORANGE = "#bf671d"
PURPLE = "#7654a8"
GRAY = "#7b8790"
PALE = "#e7eff4"
RED = "#ac3939"


def q(value):
    return F(value)


def f(value):
    return float(q(value))


def setup():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelcolor": NAVY,
        "text.color": NAVY,
        "axes.edgecolor": "#a7b1ba",
        "xtick.color": "#4c5b66",
        "ytick.color": "#4c5b66",
        "svg.fonttype": "none",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })


def clean(ax):
    ax.spines[["top", "right"]].set_visible(False)


def save(fig, stem, output):
    fig.savefig(output / (stem + ".svg"), bbox_inches="tight")
    fig.savefig(output / (stem + ".png"), dpi=160, bbox_inches="tight")
    plt.close(fig)


def native_figure(data, output):
    use = data["positive_native_uses"]
    problem = data["positive"]["problem"]
    a = [f(e["a"]) for e in problem["edges"]]
    eps = [f(e["eps"]) for e in problem["edges"]]
    corrected = list(map(f, use["corrected_edge_readings_pixels"]))
    selected = list(map(f, use["chosen_potential_pixels"]))
    scale = f(use["pixels_per_native_unit"])
    ranges = {(item["s"], item["t"]): (f(item["lower"]), f(item["upper"]))
              for item in data["positive"]["pair_ranges"]}
    b_lo, b_hi = ranges[(0, 1)]
    c_lo, c_hi = ranges[(0, 2)]
    center = ((b_lo + b_hi) / 2, (c_lo + c_hi) / 2)

    fig, axs = plt.subplots(2, 2, figsize=(12.5, 10.1))
    fig.subplots_adjust(left=.075, right=.96, top=.88, bottom=.16,
                        hspace=.60, wspace=.36)
    fig.suptitle("Approximate marks, one lawful state, different warranted uses",
                 x=.075, y=.975, ha="left", fontsize=18, weight="bold")
    fig.text(.075, .928,
             "All numerical values come from the exact certificate demonstration.",
             fontsize=11, color="#4c5b66")

    ax = axs[0, 0]
    for i, (reading, error, repair) in enumerate(zip(a, eps, corrected)):
        y = 3-i
        ax.hlines(y, 0, 160, color="#c4ccd2", lw=1)
        ax.vlines(0, y-.11, y+.11, color=GRAY, lw=1)
        ax.add_patch(Rectangle((reading-error, y-.22), 2*error, .44,
                               facecolor="#cad8e2", edgecolor="none"))
        ax.plot(reading, y+.08, marker="|", ms=23, color=GRAY, mew=2)
        ax.plot(repair, y-.08, marker="|", ms=23, color=TEAL, mew=2)
        ax.annotate(f"{int(reading)} → {int(repair)}",
                    xy=(repair, y-.1), xytext=(reading+12, y-.38),
                    fontsize=10, color=TEAL,
                    arrowprops={"arrowstyle": "-", "color": TEAL, "lw": .8})
    ax.set_yticks([3, 2, 1], ["A → B", "B → C", "A → C"])
    ax.set_xlim(-3, 177)
    ax.set_ylim(.35, 3.6)
    ax.set_xticks([0, 30, 60, 90, 120, 150])
    ax.set_xlabel("Signed ruler coordinate (acquisition pixels)")
    ax.set_title("A  Independent observed strips", loc="left", pad=22)
    ax.text(0, 1.035, f"Scale {int(scale)} px/unit; acquisition error ±2 px",
            transform=ax.transAxes, fontsize=9.5)
    ax.plot([], [], color=GRAY, lw=2, label="observed tick")
    ax.plot([], [], color=TEAL, lw=2, label="corrected tick")
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, -.35),
              ncol=2, fontsize=9)
    clean(ax)

    ax = axs[0, 1]
    vertices = [(b_lo, c_lo), (b_lo, c_hi), (b_hi, c_hi)]
    ax.add_patch(Polygon(vertices, closed=True, facecolor=PALE,
                         edgecolor=BLUE, lw=2))
    ax.add_patch(Rectangle((b_lo, c_lo), b_hi-b_lo, c_hi-c_lo,
                          fill=False, edgecolor=PURPLE, ls="--", lw=1))
    ax.scatter([selected[1]], [selected[2]], color=TEAL, s=75,
               marker="X", zorder=5)
    ax.scatter([center[0]], [center[1]], color=PURPLE, s=48, zorder=5)
    ax.annotate("minimum drawing repair\n(59, 151)",
                xy=selected[1:3], xytext=(57.9, 150.45),
                fontsize=9, color=TEAL,
                arrowprops={"arrowstyle": "-", "color": TEAL})
    ax.annotate("best source estimate\n(59.5, 150.5)",
                xy=center, xytext=(60.1, 149.45),
                fontsize=9, color=PURPLE,
                arrowprops={"arrowstyle": "-", "color": PURPLE})
    ax.set_xlim(57.6, 62.0)
    ax.set_ylim(148.6, 152.6)
    ax.set_xticks([58, 59, 60, 61])
    ax.set_yticks([149, 150, 151, 152])
    ax.set_xlabel("b = 30 pB  (pixels)")
    ax.set_ylabel("c = 30 pC  (pixels)")
    ax.set_title("B  All consistent native states", loc="left", pad=22)
    ax.text(0, 1.035, "Gauge pA = 0; original ±2 px bounds retained",
            transform=ax.transAxes, fontsize=9.5)
    clean(ax)

    ax = axs[1, 0]
    coords = []
    for radius in (1.8, .72):
        coords.extend([(radius*math.cos(math.pi/2+2*math.pi*i/3),
                        radius*math.sin(math.pi/2+2*math.pi*i/3))
                       for i in range(3)])
    graph = data["annulus"]["problem"]
    for index, edge in enumerate(graph["edges"]):
        u, v = edge["u"], edge["v"]
        x1, y1 = coords[u]
        x2, y2 = coords[v]
        kind = index % 4
        color = RED if kind in (0, 1) else "#b5bfc6"
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops={"arrowstyle": "-|>", "lw": 1.4,
                                "color": color, "shrinkA": 7, "shrinkB": 7},
                    zorder=1)
        if kind in (0, 1):
            normal = .13 if kind == 0 else -.09
            mx, my = (x1+x2)/2, (y1+y2)/2
            length = math.hypot(mx, my)
            if length:
                mx += normal*mx/length
                my += normal*my/length
            ax.text(mx, my, str(edge["a"]), color=RED,
                    ha="center", va="center", fontsize=10,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": .7},
                    zorder=3)
    for i in range(3):
        j = (i+1) % 3
        for ids in ((i+3, i, j), (i+3, j, j+3)):
            x = sum(coords[k][0] for k in ids)/3
            y = sum(coords[k][1] for k in ids)/3
            ax.text(x, y, "0", color=TEAL, fontsize=10,
                    ha="center", va="center",
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
    for i, (x, y) in enumerate(coords):
        ax.scatter(x, y, s=24, color=NAVY, zorder=4)
        factor = 1.13 if i < 3 else .73
        ax.text(factor*x, factor*y, ("A" if i < 3 else "B")+str(i % 3),
                ha="center", va="center", fontsize=10)
    ax.set_title("C  Exact local tests, global contradiction",
                 loc="left", pad=18)
    ax.text(.5, -.08, "Outer period = 3; allowed cycle error = 3/4",
            transform=ax.transAxes, ha="center", color=RED, fontsize=10)
    ax.text(.5, -.17, "Common ruler units. Faces: all 0. Radials: 0. Diagonals: 1.",
            transform=ax.transAxes, ha="center", fontsize=9)
    ax.set_xlim(-2.05, 2.05)
    ax.set_ylim(-1.4, 2.2)
    ax.set_aspect("equal")
    ax.axis("off")

    ax = axs[1, 1]
    robust = f(use["universally_safe_move_native"])
    chosen_bound = f(use["selected_witness_safe_move_native"])
    proposed = f(use["uncertified_source_move_native"])
    ax.barh([1], [chosen_bound], height=.35, color="#cce5df",
            edgecolor=TEAL)
    ax.barh([0], [robust], height=.35, color="#f4dfca",
            edgecolor=ORANGE)
    ax.axvline(proposed, color=RED, lw=1.5, ls="--")
    ax.text(proposed+.012, 1.62, "proposed Δ = 0.52",
            color=RED, fontsize=10)
    ax.text(chosen_bound+.012, 1, "0.55", va="center", color=TEAL)
    ax.text(robust+.012, 0, "0.50", va="center", color=ORANGE)
    ax.set_yticks([1, 0], ["Chosen\nreconstruction", "Every consistent\noriginal specimen"])
    ax.set_xlim(0, .66)
    ax.set_ylim(-.7, 1.95)
    ax.set_xticks([0, .1, .2, .3, .4, .5, .6])
    ax.set_xlabel("Raise B by Δ native units without crossing midpoint M")
    ax.set_title("D  Which edit is warranted?", loc="left", pad=18)
    ax.text(.02, -.27, "The selected state permits 0.52; the original data do not.",
            transform=ax.transAxes, fontsize=9.5)
    clean(ax)

    fig.text(.075, .025,
             "Panels show calibrated coordinates and incidence. Decorative vertex positions are not height measurements.\n"
             "Exact values are supplied by the rational certificate; rescaling this figure does not improve acquisition accuracy.",
             fontsize=9, color="#4c5b66")
    save(fig, "Q177-native-witness", output)


def residual_figure(data, output):
    control = data["controls"]["linear_vs_cubic"]
    eps = f(control["dimensionless_residual_budget"])
    tau = f(control["dimensionless_use_tolerance"])
    linear = f(control["linear_max_displacement"])
    cubic = f(control["cubic_max_displacement"])
    xs = [10**(-7 + i*(5.4/450)) for i in range(451)]

    fig, axs = plt.subplots(1, 2, figsize=(12, 5.15),
                            gridspec_kw={"width_ratios": [1.05, 1]})
    fig.subplots_adjust(left=.08, right=.97, top=.81, bottom=.20, wspace=.34)
    fig.suptitle("The same lawful singleton does not give the same repair bound",
                 x=.08, y=.97, ha="left", fontsize=17, weight="bold")
    fig.text(.08, .90, "Native state x = 0; u = |x| / ℓ. The two plotted quantities are different residual coordinates.",
             fontsize=10.5, color="#4c5b66")
    ax = axs[0]
    ax.loglog(xs, xs, color=BLUE, lw=2, label="linear residual  u")
    ax.loglog(xs, [x**3 for x in xs], color=PURPLE, lw=2,
              label="cubic residual  u³")
    ax.axhline(eps, color=RED, ls="--", lw=1.2)
    ax.axvline(tau, color=ORANGE, ls=":", lw=1.5)
    ax.scatter([linear, cubic], [eps, eps], color=[BLUE, PURPLE], s=40, zorder=5)
    ax.scatter([tau], [tau**3], color=PURPLE, s=32, zorder=5)
    ax.annotate("same residual cutoff\nε = 10⁻⁶",
                xy=(2e-5, eps), xytext=(3e-7, 3e-5),
                fontsize=9, color=RED,
                arrowprops={"arrowstyle": "-", "color": RED})
    ax.annotate("movement limit\nτ / ℓ = 10⁻³",
                xy=(tau, 2e-10), xytext=(8e-6, 8e-12),
                fontsize=9, color=ORANGE,
                arrowprops={"arrowstyle": "-", "color": ORANGE})
    ax.set_xlim(1e-7, .025)
    ax.set_ylim(1e-12, 1e-1)
    ax.set_xlabel("Raw displacement u = |x| / ℓ")
    ax.set_ylabel("Dimensionless displayed residual")
    ax.grid(which="major", color="#e8ecef", lw=.6)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    clean(ax)

    ax = axs[1]
    ax.axis("off")
    ax.text(0, 1, "A subsequent physical construction", fontsize=13, weight="bold")
    ax.text(0, .88, "Copy the raw mark, then add ℓ.\nIts error remains |x|.",
            fontsize=11, linespacing=1.5)
    ax.text(0, .66, "Residual cue", fontsize=10, weight="bold")
    ax.text(.52, .66, "Worst movement", fontsize=10, weight="bold")
    ax.text(0, .54, "u ≤ 10⁻⁶", color=BLUE, fontsize=12)
    ax.text(.52, .54, "10⁻⁶ ℓ", color=BLUE, fontsize=12)
    ax.text(0, .42, "u³ ≤ 10⁻⁶", color=PURPLE, fontsize=12)
    ax.text(.52, .42, "10⁻² ℓ", color=PURPLE, fontsize=12)
    ax.text(0, .24, "Allowed movement: 10⁻³ ℓ", color=ORANGE, fontsize=12)
    ax.text(0, .09, "Linear cue: warranted.\nCubic cue: not warranted.",
            fontsize=11, linespacing=1.6)
    fig.text(.08, .055,
             "To meet the movement limit, derive εlinear ≤ 10⁻³ and εcubic ≤ 10⁻⁹.\n"
             "Pure native queries at the exactly reconstructed x = 0 have identical answers in both presentations.",
             fontsize=10, color="#4c5b66")
    save(fig, "Q177-residual-control", output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path,
                        default=Path(__file__).with_name("Q177-certificates.json"))
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    data = json.loads(args.input.read_text())
    if data.get("schema") != "q177-demo-v1":
        raise SystemExit("Expected an exact q177-demo-v1 certificate document.")
    args.output.mkdir(parents=True, exist_ok=True)
    setup()
    native_figure(data, args.output)
    residual_figure(data, args.output)
    print("Created Q177-native-witness.{svg,png} and Q177-residual-control.{svg,png}.")


if __name__ == "__main__":
    main()
