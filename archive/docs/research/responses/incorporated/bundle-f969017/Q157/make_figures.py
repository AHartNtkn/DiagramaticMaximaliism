#!/usr/bin/env python3
"""Reproduce the three exact Q157 figures (SVG and PNG).

Run from any directory: python3 /path/to/make_figures.py
Requires matplotlib; imports the adjacent dependency-free q157.py verifier.
All certificate families, displayed profiles, and interval decompositions are
recomputed or checked against that verifier before a figure is written.
"""
from __future__ import annotations

import json
import math
from itertools import permutations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch

import q157


ROOT = Path(__file__).resolve().parent
INK = "#17293D"
MUTED = "#516174"
GUIDE = "#D8E0E8"
BLUE = "#1D65A6"
ORANGE = "#B96018"
RED = "#A92E41"
PANEL = "#F4F7FA"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "text.color": INK,
    "axes.labelcolor": INK,
    "axes.titlecolor": INK,
    "svg.fonttype": "none",
    "savefig.facecolor": "white",
})


def mask(labels, selected):
    return sum(1 << labels.index(x) for x in selected)


def fmt_set(selected):
    return "{" + ", ".join(selected) + "}"


def label_cap(name):
    kind, target = name.split(":")
    return rf"{kind}_{{{target}}}"


def save(fig, name):
    for ext in ("svg", "png"):
        fig.savefig(ROOT / f"{name}.{ext}", dpi=180)
    plt.close(fig)


def panel(ax, title, xlim=(-1.9, 4.8), ylim=(-2.5, 2.3)):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    ax.set_title(title, loc="left", fontsize=13.5, fontweight="semibold", pad=12)


def slots(ax, order, y=1.2, guides_to=None, radius=0.16):
    if guides_to is not None:
        for x in range(len(order)):
            ax.plot([x, x], [guides_to, y], color=GUIDE, lw=0.75, zorder=0)
    ax.plot([0, len(order) - 1], [y, y], color=GUIDE, lw=1.4, zorder=1)
    for x, item in enumerate(order):
        ax.add_patch(Circle((x, y), radius, facecolor="white", edgecolor=MUTED,
                            linewidth=1.15, zorder=3))
        ax.text(x, y, str(item), ha="center", va="center", fontsize=12,
                fontweight="semibold", zorder=4)


def bands(ax, order, selected, y, color=BLUE, label=None, note=None):
    """Draw the exact slot runs, independently checked by the main engine."""
    labels = list(order)
    selected = list(selected)
    m = mask(labels, selected)
    spans = q157.interval_decomposition(m, tuple(range(len(labels))))
    assert len(spans) == q157.run_count(m, tuple(range(len(labels))))
    for first, last in spans:
        x0, x1 = first - 1, last - 1
        ax.add_patch(FancyBboxPatch((x0 - 0.27, y - 0.085), x1 - x0 + 0.54, 0.17,
                                   boxstyle="round,pad=0.015,rounding_size=0.055",
                                   linewidth=0, facecolor=color, alpha=0.90,
                                   zorder=2))
    if label:
        ax.text(-0.56, y, label, ha="right", va="center", fontsize=10.3, color=color)
    if note:
        ax.text(len(order) - 0.42, y, note, ha="left", va="center", fontsize=10,
                color=color)
    return len(spans)


def caption(ax, text, y, fontsize=10.5, x=-1.82, color=MUTED):
    ax.text(x, y, text, ha="left", va="top", fontsize=fontsize, color=color,
            linespacing=1.45)


def control_figure():
    a = [{"0", "1"}, {"2", "3"}]
    b = [{"0", "2"}, {"1", "3"}]
    labels = list("0123")
    orders = list(permutations(labels))
    fits = lambda order, family: all(q157.run_count(mask(labels, s),
                                                   [labels.index(t) for t in order]) == 1
                                    for s in family)
    assert fits("0123", a) and fits("0213", b)
    assert not any(fits(order, a + b) for order in orders)
    assert fits("0123", a + a)
    assert len({frozenset(s) for s in a + b}) == 4

    fig, axes = plt.subplots(2, 2, figsize=(12.8, 8.8))
    fig.subplots_adjust(left=0.065, right=0.97, bottom=0.13, top=0.82,
                        hspace=0.66, wspace=0.28)
    fig.suptitle("Control: retained identities and available actions differ",
                 x=0.065, y=0.955, ha="left", fontsize=19, fontweight="semibold")
    fig.text(0.065, 0.905,
             "Each mark denotes one native state. Each colored band denotes one exact selection.",
             fontsize=11.5, color=MUTED)

    ax = axes[0, 0]
    panel(ax, "A alone: select either A orbit", xlim=(-1.8, 3.8), ylim=(-1.7, 1.8))
    slots(ax, list("0123"), y=1.0, guides_to=-0.5)
    bands(ax, list("0123"), ["0", "1"], 0.25, BLUE, "A: {0, 1}")
    bands(ax, list("0123"), ["2", "3"], -0.3, BLUE, "A: {2, 3}")
    caption(ax, "The B pairs {0, 2} and {1, 3} each skip a state.", -0.9,
            x=-1.75, fontsize=10.4)

    ax = axes[0, 1]
    panel(ax, "B alone: select either B orbit", xlim=(-1.8, 3.8), ylim=(-1.7, 1.8))
    slots(ax, list("0213"), y=1.0, guides_to=-0.5)
    bands(ax, list("0213"), ["0", "2"], 0.25, ORANGE, "B: {0, 2}")
    bands(ax, list("0213"), ["1", "3"], -0.3, ORANGE, "B: {1, 3}")
    caption(ax, "The A pairs {0, 1} and {2, 3} each skip a state.", -0.9,
            x=-1.75, fontsize=10.4)

    ax = axes[1, 0]
    panel(ax, "Square: A and B both fit", xlim=(-1.8, 3.8), ylim=(-1.5, 2.0))
    ax.set_aspect("equal", adjustable="box")
    pos = {"0": (0, 1.3), "1": (1.5, 1.3), "2": (0, -0.2), "3": (1.5, -0.2)}
    for family, color in ((a, BLUE), (b, ORANGE)):
        for selected in family:
            p, q = [pos[i] for i in sorted(selected)]
            ax.plot([p[0], q[0]], [p[1], q[1]], color=color, lw=9, alpha=0.25,
                    solid_capstyle="round", zorder=1)
    for name, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.20, facecolor="white", edgecolor=MUTED,
                            linewidth=1.2, zorder=3))
        ax.text(x, y, name, ha="center", va="center", fontsize=13,
                fontweight="semibold", zorder=4)
    ax.text(2.05, 1.3, "A: one row", va="center", color=BLUE, fontsize=11.5)
    ax.text(2.05, 0.45, "B: one column", va="center", color=ORANGE, fontsize=11.5)
    caption(ax, "Every promised orbit has one permitted straight selection.", -1.05,
            x=-1.75, fontsize=10.4)

    ax = axes[1, 1]
    panel(ax, "Changed law: B = A", xlim=(-1.8, 3.8), ylim=(-1.5, 2.0))
    slots(ax, list("0123"), y=1.3, guides_to=-0.3)
    bands(ax, list("0123"), ["0", "1"], 0.50, BLUE, "A, B: {0, 1}")
    bands(ax, list("0123"), ["2", "3"], -0.05, BLUE, "A, B: {2, 3}")
    caption(ax, "Only two distinct pairs remain. One line supports both uses.", -0.85,
            x=-1.75, fontsize=10.4)

    fig.text(0.065, 0.065,
             "Original law: 4 distinct required pairs > 3 adjacent pairs in any four-slot line.",
             fontsize=12, fontweight="semibold")
    fig.text(0.065, 0.027,
             "The obstruction applies to a fixed line, one mark per state, and exact interval selection.",
             fontsize=10.5, color=MUTED)
    save(fig, "Q157-control")


def five_vector_figure():
    data = json.loads((ROOT / "examples" / "five-vectors.json").read_text())
    source = q157.Source(data)
    families, capabilities, _ = q157.generate(source)
    result = q157.analyze_layouts(source, capabilities, 1)
    profiles = result["maximal_profiles"]
    assert len(profiles) == 5
    assert all(sum(x.startswith("W:") for x in p["capabilities"]) == 1 for p in profiles)
    profiles.sort(key=lambda p: next(x for x in p["capabilities"] if x.startswith("W:")))
    byid = {c["id"]: c for c in capabilities}

    fig, axes = plt.subplots(3, 2, figsize=(13.5, 12.8))
    fig.subplots_adjust(left=0.065, right=0.97, bottom=0.075, top=0.88,
                        hspace=0.53, wspace=0.34)
    fig.suptitle("Five native vectors: every maximal one-interval profile",
                 x=0.065, y=0.965, ha="left", fontsize=19, fontweight="semibold")
    fig.text(0.065, 0.925,
             "An offered capability preserves access to every minimal certificate of its stated kind.",
             fontsize=11.5, color=MUTED)

    ax = axes.flat[0]
    panel(ax, r"Native source: indexed vectors in $\mathbf{F}_2^4$",
          xlim=(-1.9, 4.8), ylim=(-2.2, 2.2))
    for row, item in enumerate(data["vectors"]):
        coords = " ".join(map(str, item["coords"]))
        ax.text(-1.65, 1.65 - row * 0.44,
                f"{item['id']} = ({coords})", fontfamily="DejaVu Sans Mono",
                fontsize=12.2)
    ax.text(1.65, 1.55, r"$a=b+c=d+e$", fontsize=15)
    ax.text(1.65, 1.02, "All sums are modulo 2.", fontsize=10.4, color=MUTED)
    ax.text(-1.65, -0.85, r"$W_x$: select an irredundant enabling set", fontsize=11.5, color=BLUE)
    ax.text(-1.65, -1.35, r"$B_x$: select a minimal blocking deletion", fontsize=11.5, color=ORANGE)
    ax.text(-1.65, -1.95, "Bands show exact native label sets, aligned to the slot order.",
            fontsize=10, color=MUTED)

    for ax, p in zip(list(axes.flat)[1:], profiles):
        ids = p["capabilities"]
        title = r"$\{" + r",\ ".join(label_cap(c) for c in ids) + r"\}$"
        panel(ax, title, xlim=(-1.9, 4.8), ylim=(-2.2, 2.2))
        order = p["order"]
        order_indices = [source.labels.index(x) for x in order]
        assert all(all(q157.run_count(m, order_indices) <= 1
                       for m in byid[c]["requirements"]) for c in ids)
        slots(ax, order, y=1.6, guides_to=(-1.5 if len(ids) > 1 else 0.28))
        w = next(c for c in ids if c.startswith("W:"))
        for y, m in zip((0.95, 0.50), byid[w]["requirements"]):
            selected = source.names(m)
            assert bands(ax, order, selected, y, BLUE,
                         rf"${label_cap(w)}$: " + fmt_set(selected)) == 1
        bs = sorted(c for c in ids if c.startswith("B:"))
        if bs:
            chosen = bs[0]
            for y, m in zip((-0.25, -0.70, -1.15), byid[chosen]["requirements"]):
                selected = source.names(m)
                assert bands(ax, order, selected, y, ORANGE,
                             rf"${label_cap(chosen)}$: " + fmt_set(selected)) == 1
            other = bs[1]
            ax.text(-1.82, -1.78,
                    rf"${label_cap(other)}$ has the same nontrivial interval requirements.",
                    fontsize=10, color=MUTED)
        else:
            ax.text(-1.82, -0.35, r"$B_a$ would require all four pairs", fontsize=11, color=ORANGE)
            ax.text(-1.82, -0.83, "{b, d}, {b, e}, {c, d}, {c, e}.", fontsize=11, color=ORANGE)
            ax.text(-1.82, -1.45, "Those adjacencies form a cycle; no line offers them all.",
                    fontsize=10, color=MUTED)
        ax.text(4.75, 2.13, f"{p['orders_with_exact_profile']} exact orders", ha="right",
                va="bottom", fontsize=9.6, color=MUTED)

    fig.text(0.065, 0.037,
             "The five profiles and every displayed certificate are recomputed by q157.py. "
             "The companion demonstration checks the native equations and countermodels.",
             fontsize=10.3, color=MUTED)
    save(fig, "Q157-five-vector")


def polygon_positions(n, radius=1.0, center=(0.0, 0.0)):
    return [(center[0] + radius * math.cos(math.pi / 2 - 2 * math.pi * i / n),
             center[1] + radius * math.sin(math.pi / 2 - 2 * math.pi * i / n))
            for i in range(n)]


def families_figure():
    graph = q157.Source(q157.cycle(5))
    gf, _, _ = q157.generate(graph)
    vectors = q157.Source(q157.uniform_rank_two(5))
    vf, _, _ = q157.generate(vectors)
    order = list("abcde")
    order_indices = tuple(range(5))
    bytarget_graph = {f["target"]: f for f in gf}
    bytarget_vector = {f["target"]: f for f in vf}
    ac, ace = mask(order, "ac"), mask(order, "ace")
    assert ac in bytarget_vector["b"]["positive"]
    assert ace in bytarget_vector["b"]["negative"]
    assert q157.run_count(ace, order_indices) == 3
    assert q157.run_count(ac, order_indices) == 2

    fig, axes = plt.subplots(2, 2, figsize=(13.7, 10.2))
    fig.subplots_adjust(left=0.065, right=0.97, bottom=0.105, top=0.84,
                        hspace=0.56, wspace=0.32)
    fig.suptitle("Different native structures generate different selection requirements",
                 x=0.065, y=0.955, ha="left", fontsize=18, fontweight="semibold")
    fig.text(0.065, 0.906,
             "Both families use the same minimal-enabling / minimal-blocking construction.",
             fontsize=11.5, color=MUTED)

    ax = axes[0, 0]
    panel(ax, r"Graph $C_5$: a native alternative path", xlim=(-2.2, 2.5), ylim=(-1.9, 1.8))
    ax.set_aspect("equal", adjustable="box")
    pos = polygon_positions(5, 1.10, (0.0, 0.2))
    for i, edge in enumerate(graph.edges):
        u, v = int(edge["u"]), int(edge["v"])
        p, q = pos[u], pos[v]
        selected = edge["id"] != "c"
        ax.plot([p[0], q[0]], [p[1], q[1]], color=BLUE if selected else ORANGE,
                lw=3.5 if selected else 1.6, linestyle="-" if selected else "--")
        mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        ax.text(mid[0] * 1.26, 0.2 + (mid[1] - 0.2) * 1.26, edge["id"],
                ha="center", va="center", fontsize=13, fontweight="semibold",
                color=BLUE if selected else ORANGE,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.0})
    for i, (x, y) in enumerate(pos):
        ax.add_patch(Circle((x, y), 0.095, facecolor="white", edgecolor=MUTED,
                            linewidth=1.0, zorder=3))
        ax.text(x, y, str(i), ha="center", va="center", fontsize=9, zorder=4)
    ax.text(-2.1, -1.50, r"$W_c$ selects $\{a,b,d,e\}$: path $2\!\to\!1\!\to\!0\!\to\!4\!\to\!3$.",
            fontsize=10.7)

    ax = axes[0, 1]
    panel(ax, "The same five edge identities on a line", ylim=(-1.9, 1.8))
    slots(ax, order, y=1.15, guides_to=-0.65)
    for y, target, color in ((0.45, "a", BLUE), (-0.05, "e", BLUE), (-0.55, "c", RED)):
        requirements = bytarget_graph[target]["positive"]
        assert len(requirements) == 1
        selected = graph.names(requirements[0])
        count = bands(ax, order, selected, y, color,
                      rf"$W_{target}$: " + fmt_set(selected))
        assert count == (2 if target == "c" else 1)
    caption(ax, "Only the endpoint targets have one-interval explanations.\n"
                "Every minimal blocker is a singleton; every order offers those.", -1.10,
            fontsize=10.3)

    ax = axes[1, 0]
    panel(ax, r"Rank two over $\mathbf{Q}$: a blocker needs three intervals",
          ylim=(-2.4, 2.0))
    for x, item in enumerate(vectors.data["vectors"]):
        ax.text(x, 1.83, "(" + ",".join(map(str, item["coords"])) + ")",
                ha="center", fontsize=10.6, color=MUTED)
    slots(ax, order, y=1.28, guides_to=-0.40)
    assert bands(ax, order, ["a", "c"], 0.50, BLUE, r"$W_b$: {a, c}") == 2
    assert bands(ax, order, ["a", "c", "e"], -0.10, ORANGE,
                 r"$B_b$: {a, c, e}") == 3
    caption(ax, r"$b=(a+c)/2$: either selected vector alone is insufficient." "\n"
                r"Deleting $a,c,e$ leaves $d$; $b\notin\mathrm{span}\{d\}$." "\n"
                r"$\phi(x,y)=y-3x$ vanishes on $d$ and is nonzero on $b$.",
            -0.85, fontsize=10.5)

    ax = axes[1, 1]
    panel(ax, "Convex placement: any enabling pair\nfits one straight segment",
          xlim=(-2.3, 2.5), ylim=(-2.4, 2.0))
    ax.set_aspect("equal", adjustable="box")
    pos = polygon_positions(5, 1.10, (0.0, 0.55))
    xs = [p[0] for p in pos] + [pos[0][0]]
    ys = [p[1] for p in pos] + [pos[0][1]]
    ax.plot(xs, ys, color=GUIDE, lw=1.1)
    p, q = pos[0], pos[2]
    ax.plot([p[0], q[0]], [p[1], q[1]], color=BLUE, lw=5, alpha=0.85,
            solid_capstyle="round", zorder=1)
    for i, (x, y) in enumerate(pos):
        selected = i in (0, 2)
        ax.add_patch(Circle((x, y), 0.14, facecolor=BLUE if selected else "white",
                            edgecolor=BLUE if selected else MUTED, linewidth=1.1,
                            zorder=3))
        ax.text(x, y, order[i], ha="center", va="center", fontsize=12,
                color="white" if selected else INK, fontweight="semibold", zorder=4)
    ax.text(-2.22, -1.00, r"One segment selects $\{a,c\}$." "\n"
            r"Native reading: $b=(a+c)/2$.",
            fontsize=10.6, linespacing=1.45)
    ax.text(-2.22, -1.78, "Display positions differ from vector coordinates.\n"
            "No third marked vertex lies on any pair chord.",
            fontsize=10.1, color=MUTED, linespacing=1.45)

    fig.text(0.065, 0.055,
             "For the family qᵢ = (1, i) on n ≥ 4 slots, the exact interval budget is "
             "min(3, n − 2): two for n = 4, three for n ≥ 5.",
             fontsize=11.4, fontweight="semibold")
    fig.text(0.065, 0.023,
             "The convex chord device covers enabling pairs. It does not promise selection of every blocking set.",
             fontsize=10.2, color=MUTED)
    save(fig, "Q157-families")


def main():
    control_figure()
    five_vector_figure()
    families_figure()
    print(json.dumps({"figures": [f"Q157-{name}.{ext}"
                                  for name in ("control", "five-vector", "families")
                                  for ext in ("svg", "png")],
                      "verified": True}, indent=2))


if __name__ == "__main__":
    main()
