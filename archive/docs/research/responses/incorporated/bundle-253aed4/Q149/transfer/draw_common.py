#!/usr/bin/env python3
"""Draw the native controls and the common arithmetic inference.

Run ``python3 draw_common.py --out-dir .`` from this directory.  Exact native
renaming checks and symbolic frame identities run before any drawing.  The
same affine.solve_integer / check_integer functions used by both frontends
certify every displayed arithmetic decision.  Pixel positions are explanatory
choices; they are not input relations or certificate evidence.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np
import sympy as S

from affine import check_integer, check_obstruction, solve_integer
from discrete import (check_decision, compile_source,
                      minimum_invariant_plural_sets, native_comparison)
from fixtures_discrete import affine_space, colored_pairs, pair, rename

INK = "#172438"
BLUE = "#2468a2"
ORANGE = "#ba6210"
RED = "#b43b42"
GREEN = "#237c59"
GRAY = "#657387"
PALE = "#e3e9f0"
LIGHT = "#f6f8fb"


def exact_checks():
    """Return checkable data for all mathematical decisions in the pictures."""
    checks = []

    def require(name, proposition):
        if not proposition:
            raise AssertionError(name)
        checks.append(name)

    native = {}
    sources = {"unscored_pair": pair(), "scored_pair": pair(True),
               "colored_pairs": colored_pairs(), "affine_torsor": affine_space(2)}
    for name, source in sources.items():
        compiled = compile_source(source)
        certificate = solve_integer(compiled["matrix"], compiled["rhs"], compiled["nvars"])
        check_decision(source, compiled, certificate)
        check_integer(compiled["matrix"], compiled["rhs"], certificate, compiled["nvars"])
        plural = minimum_invariant_plural_sets(source, compiled)
        native[name] = {"source": source, "compiled": compiled,
                        "certificate": certificate, "plural": plural}
        checks.append(name + ": native compilation and integer certificate")
    require("unscored pair has no invariant singleton", native["unscored_pair"]["certificate"]["verdict"] == "NO")
    require("scored pair has invariant singletons", native["scored_pair"]["certificate"]["verdict"] == "YES")
    require("colored pairs obstruction order is two", native["colored_pairs"]["certificate"]["obstruction_order"] == 2)
    require("colored pairs least invariant subset has two tokens", native["colored_pairs"]["plural"]["minimum_cardinality"] == 2)
    require("affine torsor obstruction order is two", native["affine_torsor"]["certificate"]["obstruction_order"] == 2)
    require("affine torsor least invariant subset has four tokens", native["affine_torsor"]["plural"]["minimum_cardinality"] == 4)

    colored = sources["colored_pairs"]
    expected_actions = {
        ("a", "b", "c", "d"), ("b", "a", "c", "d"),
        ("a", "b", "d", "c"), ("b", "a", "d", "c")}
    compiled = native["colored_pairs"]["compiled"]
    derived_actions = {
        tuple(native_comparison(colored, compiled, i)[token] for token in colored["tokens"])
        for i in range(len(compiled["comparisons"]))}
    require("native unary colors derive exactly four permitted renamings", derived_actions == expected_actions)
    chart = {"a": (0, 0), "b": (1, 0), "c": (0, 1), "d": (1, 1)}
    swap_left = dict(zip(colored["tokens"], ("b", "a", "c", "d")))
    swap_right = dict(zip(colored["tokens"], ("a", "b", "d", "c")))
    for token, (x, y) in chart.items():
        require("left-swap affine formula at " + token, chart[swap_left[token]] == ((x+y+1) % 2, y))
        require("right-swap affine formula at " + token, chart[swap_right[token]] == ((x+y) % 2, y))
    fixed_left = [token for token in colored["tokens"] if swap_left[token] == token]
    fixed_right = [token for token in colored["tokens"] if swap_right[token] == token]
    require("left swap admits c and d", fixed_left == ["c", "d"])
    require("right swap admits a and b", fixed_right == ["a", "b"])
    require("comparison fixed sets are disjoint", not set(fixed_left) & set(fixed_right))

    scored = sources["scored_pair"]
    names = {"amber": "zz", "birch": "aa"}
    renamed = rename(scored, names)
    values = {token: S.Rational(score) for token, score in scored["scores"]["value"].items()}
    values_renamed = {token: S.Rational(score) for token, score in renamed["scores"]["value"].items()}
    score_readings = {}
    for kind, choose in (("minimum", min), ("maximum", max)):
        before = choose(values, key=values.get)
        after = choose(values_renamed, key=values_renamed.get)
        require(kind + " score rule commutes with harmless renaming", names[before] == after)
        score_readings[kind] = {"before": before, "after": after}
    require("alphabetical choice fails this harmless renaming", names[min(values)] != min(values_renamed) or names[max(values)] != max(values_renamed))

    # This explicitly chosen coordinate chart is for displaying the derived
    # actions; the native compiler separately found and checked its own chart.
    a_discrete, b_discrete = [[1, -2, 0], [1, 0, -2]], [0, 1]
    discrete_certificate = solve_integer(a_discrete, b_discrete)
    check_integer(a_discrete, b_discrete, discrete_certificate)
    displayed_contradiction = {"row_combination": [-1, 1], "modulus": 2, "value": 1}
    check_obstruction(a_discrete, b_discrete, displayed_contradiction)
    require("displayed discrete residue is nonzero", discrete_certificate["obstruction_order"] == 2)
    require("twice the displayed discrete class vanishes", S.Matrix(a_discrete)*S.Matrix([0, 0, -1]) == 2*S.Matrix(b_discrete))

    # Derive the two frames from reflections, rather than entering a transition.
    x, y, z = S.symbols("x y z", real=True)
    point = S.Matrix([x, y, z])
    e1, e2, e3 = S.eye(3).columnspace()
    sphere_equation = x*x+y*y+z*z-1
    def reflection(pole):
        h = pole+point
        return S.eye(3)-h*h.T/(1+pole.dot(point))
    north = reflection(e3)*S.Matrix.hstack(e1, e2)
    south = reflection(-e3)*S.Matrix.hstack(e1, -e2)
    def sphere_zero(expr):
        numerator = S.fraction(S.cancel(expr))[0]
        return S.rem(numerator, sphere_equation, z).expand() == 0
    for label, frame in (("north", north), ("south", south)):
        require(label + " frame is perpendicular to native x", all(sphere_zero(t) for t in point.T*frame))
        require(label + " frame is orthonormal", all(sphere_zero(t) for t in frame.T*frame-S.eye(2)))
        require(label + " frame has native orientation", all(sphere_zero(t) for t in frame[:, 0].cross(frame[:, 1])-point))
    theta = S.symbols("theta", real=True)
    equator = {x: S.cos(theta), y: S.sin(theta), z: 0}
    transition = north.subs(equator).T*south.subs(equator)
    angle = 2*theta+S.pi
    expected_transition = S.Matrix([[S.cos(angle), -S.sin(angle)], [S.sin(angle), S.cos(angle)]])
    require("reflection frames derive a two-turn equator transition", all(S.trigsimp(t) == 0 for t in transition-expected_transition))
    degree = S.simplify((angle.subs(theta, 2*S.pi)-angle.subs(theta, 0))/(2*S.pi))
    require("transition degree equals two exactly", degree == 2)
    radius = S.symbols("r", positive=True)
    south_polar = {x: 2*radius*S.cos(theta)/(1+radius**2),
                   y: -2*radius*S.sin(theta)/(1+radius**2),
                   z: (radius**2-1)/(1+radius**2)}
    punctured_coordinates = -south.subs(south_polar).T*north[:, 0].subs(south_polar)
    require("puncture inset is the actual south-frame phase of minus f_N",
            all(S.trigsimp(S.cancel(t)) == 0 for t in
                punctured_coordinates-S.Matrix([S.cos(2*theta), S.sin(2*theta)])))

    # The equator arrow f_N gives cochain c=(0,2) with the two hemisphere
    # boundary orientations.  A boundary correction adds (t,-t).
    a_surface, c_surface = [[1], [-1]], [0, int(degree)]
    b_surface = [-c for c in c_surface]
    surface_certificate = solve_integer(a_surface, b_surface)
    check_integer(a_surface, b_surface, surface_certificate)
    check_obstruction(a_surface, b_surface, {"row_combination": [1, 1], "modulus": 0, "value": -2})
    require("two-face sphere class has infinite order", surface_certificate["obstruction_order"] == "infinite")
    aggregate_certificate = solve_integer([[0]], [2])
    check_integer([[0]], [2], aggregate_certificate)
    require("closed-region aggregate has the same infinite order", aggregate_certificate["obstruction_order"] == "infinite")
    multiplicity = S.symbols("m", integer=True, positive=True)
    require("m-fold transition has exact degree 2m", S.simplify(((multiplicity*angle).subs(theta, 2*S.pi)-(multiplicity*angle).subs(theta, 0))/(2*S.pi)) == 2*multiplicity)

    n1, n2, n3 = S.symbols("n1 n2 n3", real=True)
    normal = S.Matrix([n1, n2, n3])
    projection = e1-normal*n1/normal.dot(normal)
    require("projection is perpendicular to native normal", S.simplify(normal.dot(projection)) == 0)
    require("projection squared norm detects its zeros", S.factor(projection.dot(projection)-(n2*n2+n3*n3)/normal.dot(normal)) == 0)
    for sign in (-1, 1):
        require("tangent e1 projection vanishes at pole " + str(sign), projection.subs({n1: sign, n2: 0, n3: 0}) == S.zeros(3, 1))
        require("e2 remains legal at pole " + str(sign), (sign*e1).dot(e2) == 0 and e2.dot(e2) == 1)

    return {
        "format": "q149-common-figure-checks-1", "exact_check_count": len(checks), "checks": checks,
        "native": native, "score_readings": score_readings,
        "displayed_discrete_system": {"matrix": a_discrete, "rhs": b_discrete,
            "certificate": discrete_certificate, "primitive_contradiction": displayed_contradiction},
        "displayed_sphere_system": {"matrix": a_surface, "cochain": c_surface, "rhs": b_surface,
            "certificate": surface_certificate, "aggregate_certificate": aggregate_certificate},
        "sphere_transition": {"frame_source": "Householder reflections of the two oriented pole frames",
            "equator_angle_lift": "2*theta+pi", "degree": int(degree),
            "m_fold_degree": "2*m", "north_chart_guard": "x3 != -1", "south_chart_guard": "x3 != 1"},
        "puncture_inset": {"punctured_section": "-f_N", "center_chart_section": "f_S",
            "oriented_south_coordinates": "x=(2*r*cos(theta),-2*r*sin(theta),r*r-1)/(1+r*r)",
            "punctured_section_in_south_frame": "(cos(2*theta),sin(2*theta))", "r": "positive"},
        "projection_reasoning": "For x in S2 and n=x+2e3, n3>=1, so (n2^2+n3^2)/(n.n)>0.",
        "figure_semantics": "Token labels identify records. Horizontal or vertical placement adds no native relation. Native unary colors and scores are input. Green rings are derived witness selections. Sphere arrows are evaluated projections; the puncture panel uses local frame coordinates, not ambient R3 coordinates."}


def style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12,
        "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#a4afbd",
        "xtick.color": GRAY, "ytick.color": GRAY, "axes.titleweight": "bold",
        "axes.titlesize": 15, "svg.fonttype": "none", "savefig.facecolor": "white"})


def panel(ax, title):
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.text(0, 1, title, fontsize=16, weight="bold", va="top")


def token(ax, xy, label, color=INK, selected=False, radius=.041, label_dy=0):
    x, y = xy
    ax.add_patch(Circle((x, y), radius, facecolor="white", edgecolor=color, linewidth=2.0))
    ax.text(x, y+label_dy, label, ha="center", va="center", fontsize=13, color=color, weight="bold")
    if selected:
        ax.add_patch(Circle((x, y), radius+0.013, fill=False, edgecolor=GREEN, linewidth=2.5))


def arrow(ax, start, end, color=GRAY, double=False, style_name=None, lw=1.6):
    ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": style_name or ("<->" if double else "->"), "color": color, "lw": lw, "shrinkA": 0, "shrinkB": 0})


def save(fig, out, stem):
    for suffix in ("svg", "png"):
        fig.savefig(out/f"{stem}.{suffix}", dpi=180, bbox_inches="tight", pad_inches=.18)
    plt.close(fig)


def common_figure(out):
    fig = plt.figure(figsize=(16, 13.2))
    grid = fig.add_gridspec(2, 2, left=.045, right=.98, bottom=.055, top=.91,
                          hspace=.23, wspace=.13, height_ratios=[1, 1.05])
    fig.suptitle("One integer operation; two different agreement laws", fontsize=23, weight="bold", y=.982)
    fig.text(.5, .943, "Native data derive the equations. The shared solver cancels corrections and measures the remaining obstruction.", ha="center", fontsize=13, color=GRAY)

    a = fig.add_subplot(grid[0, 0]); panel(a, "1  Renamings: individually solvable tests conflict")
    a.text(0, .9, "Input: four tokens; two unary color classes; choose one token.", fontsize=12)
    a.text(.15, .79, "Left", color=BLUE, ha="center", weight="bold")
    a.text(.49, .79, "Right", color=ORANGE, ha="center", weight="bold")
    for pos, label, color in ((.08, "a", BLUE), (.23, "b", BLUE), (.42, "c", ORANGE), (.57, "d", ORANGE)):
        token(a, (pos, .7), label, color)
    arrow(a, (.126, .7), (.184, .7), BLUE, True)
    arrow(a, (.466, .7), (.524, .7), ORANGE, True)
    a.text(.68, .77, r"Derived chart in $\mathbb{F}_2^2$", fontsize=12)
    a.text(.68, .70, "a=(0,0)   b=(1,0)\nc=(0,1)   d=(1,1)", fontsize=11, linespacing=1.6, va="top")
    a.text(0, .54, "Swap a ↔ b: fixed marks are c or d.", color=BLUE, fontsize=13)
    a.text(.7, .54, r"$y=1\;(\mathrm{mod}\;2)$", fontsize=15, color=BLUE)
    a.text(0, .42, "Swap c ↔ d: fixed marks are a or b.", color=ORANGE, fontsize=13)
    a.text(.7, .42, r"$y=0\;(\mathrm{mod}\;2)$", fontsize=15, color=ORANGE)
    a.text(0, .25, "Both comparisons together:", fontsize=13, weight="bold")
    a.text(.57, .25, r"$0=1\;(\mathrm{mod}\;2)$", fontsize=19, color=RED)
    a.text(0, .1, "Letters name records only. Colors are native relations.\nPositions and the affine chart are derived drawing choices.", fontsize=11.5, color=GRAY, linespacing=1.6)

    b = fig.add_subplot(grid[0, 1]); panel(b, "2  Continuity: two disks cannot fill the boundary")
    b.text(0, .9, r"Input: $x\in S^2$, $x\cdot v=0$, $\|v\|=1$.", fontsize=13)
    lift = b.inset_axes([.09, .37, .86, .39])
    theta = np.linspace(0, 2*np.pi, 240)
    lift.plot(theta, 2*theta+np.pi, color=BLUE, linewidth=3)
    lift.scatter([0, np.pi, 2*np.pi], [np.pi, 3*np.pi, 5*np.pi], color=[BLUE, INK, BLUE], zorder=3)
    lift.set_xticks([0, np.pi, 2*np.pi], [r"$0$", r"$\pi$", r"$2\pi$"])
    lift.set_yticks([np.pi, 3*np.pi, 5*np.pi], [r"$\pi$", r"$3\pi$", r"$5\pi$"])
    lift.set_xlim(-.12, 2*np.pi+.12); lift.set_ylim(.6*np.pi, 5.45*np.pi)
    lift.grid(alpha=.18)
    lift.set_xlabel(r"equator parameter $\theta$", fontsize=11, labelpad=2)
    lift.set_ylabel("transition angle lift", fontsize=11)
    lift.text(.03, .82, r"$F_N^{\mathsf{T}}F_S=\mathrm{Rot}(2\theta+\pi)$", transform=lift.transAxes, fontsize=13)
    b.text(0, .23, r"Derived face degrees: $c=(0,2)$; correction: $(t,-t)$.", fontsize=13)
    b.text(0, .12, r"Closed-region sum: $0+2+t-t=2\ne0$.", fontsize=16, color=RED)
    b.text(0, .015, "Every loop allows a closed choice; extension across the disks fails.", fontsize=11.5, color=GRAY)

    c = fig.add_subplot(grid[1, 0]); panel(c, "3  The same integer solver gives a class order")
    c.text(0, .89, r"Solve $Az=b$; compute $\alpha=[b]\in\mathbb{Z}^{\rm rows}/\operatorname{im}A$.", fontsize=14)
    c.plot([0, .98], [.82, .82], color=PALE, lw=1.5)
    c.text(.015, .75, "Two color classes", fontsize=13, weight="bold", color=BLUE)
    c.text(.52, .75, "Sphere", fontsize=13, weight="bold", color=ORANGE)
    c.text(.015, .64, r"$y-2k_0=0$", fontsize=16)
    c.text(.015, .54, r"$y-2k_1=1$", fontsize=16)
    c.text(.52, .64, r"$t=0$", fontsize=16)
    c.text(.52, .54, r"$-t=-2$", fontsize=16)
    c.text(.015, .4, r"$0=1\;(\mathrm{mod}\;2)$", fontsize=19, color=RED)
    c.text(.52, .4, r"$0=-2\quad\text{over }\mathbb{Z}$", fontsize=19, color=RED)
    c.text(.015, .285, r"$\operatorname{ord}(\alpha)=2$", fontsize=17, weight="bold", color=BLUE)
    c.text(.52, .285, r"$\operatorname{ord}(\alpha)=\infty$", fontsize=17, weight="bold", color=ORANGE)
    c.plot([0, .98], [.22, .22], color=PALE, lw=1.5)
    c.text(.015, .13, r"Common inference: an invariant $m$-multiset requires $m\alpha=0$.", fontsize=13, weight="bold")
    c.text(.015, .015, "Discrete: coordinate sum obeys the multiplied equations.\nContinuous: product of circle phases has transition degree 2m.", fontsize=11.5, color=GRAY, linespacing=1.6)

    d = fig.add_subplot(grid[1, 1]); panel(d, "4  Decode the inference into different repairs")
    d.text(0, .895, "Discrete: keep either full color pair.", fontsize=13, weight="bold", color=GREEN)
    for pos, label, color in ((.08, "a", BLUE), (.23, "b", BLUE), (.49, "c", ORANGE), (.64, "d", ORANGE)):
        token(d, (pos, .79), label, color, True)
    d.text(.35, .79, "or", ha="center", va="center", fontsize=13)
    d.text(.76, .805, "Both are invariant.", fontsize=11.5, color=GREEN)
    d.text(.76, .748, "Rings = chosen set.", fontsize=10.5, color=GRAY)
    d.text(0, .64, r"Order 2 alone does not promise a 2-token repair.", fontsize=12, weight="bold")
    d.text(0, .565, "A four-point affine torsor has order 2, but all four tokens\nlie in one symmetry orbit: its least invariant set has size 4.", fontsize=11.5, color=GRAY, linespacing=1.5)
    d.plot([0, .98], [.495, .495], color=PALE, lw=1.5)
    d.text(0, .43, "Sphere: no fixed finite number of arrows repairs the rule.", fontsize=12.5, weight="bold", color=RED)
    d.text(0, .355, r"For every $m>0$, the product phase would have degree $2m\ne0$.", fontsize=12)
    local = d.inset_axes([.0, -.015, .3, .3])
    local.set_aspect("equal"); local.set_xlim(-1.3, 1.3); local.set_ylim(-1.2, 1.2); local.axis("off")
    local.add_patch(Circle((0, 0), .88, facecolor="none", edgecolor=PALE, linewidth=1.5))
    for t in np.linspace(0, 2*np.pi, 12, endpoint=False):
        center = .88*np.array([np.cos(t), np.sin(t)])
        direction = .35*np.array([np.cos(2*t), np.sin(2*t)])
        arrow(local, center-.5*direction, center+.5*direction, BLUE, lw=1.5)
    local.scatter([0], [0], s=30, facecolors="white", edgecolors=RED, linewidths=1.7)
    arrow(local, (.03, 0), (.43, 0), ORANGE, lw=2.2)
    d.text(.34, .25, "Repair: a punctured section plus a center chart.", fontsize=12, weight="bold", color=GREEN)
    d.text(.34, .18, "Their overlap discrepancy winds twice.\nBlue arrows: punctured section in local frame coordinates.\nOrange arrow: independently valid center-chart choice.", fontsize=10.8, linespacing=1.6, va="top")
    fig.text(.5, .015, "All displayed algebra is checked by draw_common.py; native coordinates and plotted positions remain distinct.", ha="center", fontsize=11, color=GRAY)
    save(fig, out, "common-inference")


def sphere_plot(ax, shifted):
    az = np.linspace(0, 2*np.pi, 33)
    polar = np.linspace(0, np.pi, 17)
    xx = np.outer(np.cos(az), np.sin(polar))
    yy = np.outer(np.sin(az), np.sin(polar))
    zz = np.outer(np.ones_like(az), np.cos(polar))
    ax.plot_wireframe(xx, yy, zz, color=PALE, linewidth=.6, rstride=2, cstride=2)
    for lat in (-np.pi/4, 0, np.pi/4):
        for theta in np.linspace(0, 2*np.pi, 10, endpoint=False):
            point = np.array([np.cos(lat)*np.cos(theta), np.cos(lat)*np.sin(theta), np.sin(lat)])
            normal = point+np.array([0., 0., 2. if shifted else 0.])
            projected = np.array([1., 0., 0.])-normal*normal[0]/np.dot(normal, normal)
            norm = np.linalg.norm(projected)
            if norm < 1e-9:
                continue
            ax.quiver(*point, *(projected/norm), length=.28, arrow_length_ratio=.32,
                      color=GREEN if shifted else BLUE, linewidth=1.1)
    if not shifted:
        for sign in (-1, 1):
            point = np.array([float(sign), 0., 0.])
            ax.scatter(*point, color=RED, s=65, marker="x", linewidth=2.4, depthshade=False)
            ax.quiver(*point, 0., 1., 0., length=.5, arrow_length_ratio=.25, color=ORANGE, linewidth=2.4)
            ax.text(sign*1.14, .01, -.08, r"$+e_1$" if sign > 0 else r"$-e_1$", fontsize=12, color=RED)
    ax.set(xlim=(-1.3, 1.3), ylim=(-1.3, 1.3), zlim=(-1.15, 1.15))
    ax.set_box_aspect((1, 1, 1), zoom=1.16)
    ax.view_init(elev=21, azim=-56)
    ax.set_axis_off()


def controls_figure(out):
    fig = plt.figure(figsize=(16, 11.6))
    grid = fig.add_gridspec(2, 2, left=.045, right=.98, bottom=.11, top=.91,
                          hspace=.1, wspace=.13, height_ratios=[1, 1.1])
    fig.suptitle("Native controls: changing information or agreement changes the answer", fontsize=22, weight="bold", y=.982)
    fig.text(.5, .943, "Record names and plotted positions provide no extra native information. Scores and plane equations do.", ha="center", fontsize=13, color=GRAY)

    a = fig.add_subplot(grid[0, 0]); panel(a, "1  Unscored unordered pair")
    a.text(0, .88, "Input: two tokens; either one is a legal mark; all renamings.", fontsize=12)
    token(a, (.23, .69), "A", radius=.065)
    token(a, (.63, .69), "B", radius=.065)
    arrow(a, (.31, .69), (.55, .69), GRAY, True)
    a.text(.43, .79, "exchange", ha="center", fontsize=12, color=GRAY)
    a.text(0, .49, "Every singleton moves under this exchange.", fontsize=14, color=RED)
    token(a, (.23, .3), "A", selected=True, radius=.065)
    token(a, (.63, .3), "B", selected=True, radius=.065)
    a.text(0, .12, "Keep both: the least invariant nonempty set has size 2.", fontsize=13, color=GREEN)
    a.text(0, .015, "Green rings are the derived selection; no leftmost-token rule is implied.", fontsize=11, color=GRAY)

    b = fig.add_subplot(grid[0, 1]); panel(b, "2  Distinct scores carried by the tokens")
    b.text(0, .88, "Input adds a rational score to each token.", fontsize=12)
    for x, name, score in ((.12, "amber", "7/3"), (.39, "birch", "2/3"), (.67, "zz", "7/3"), (.94, "aa", "2/3")):
        b.scatter([x], [.69], s=100, color=INK)
        b.text(x, .78, name, ha="center", fontsize=13, weight="bold")
        b.text(x, .59, r"$"+score+r"$", ha="center", fontsize=16)
    arrow(b, (.48, .69), (.57, .69), GRAY)
    b.text(.525, .79, "rename", ha="center", fontsize=11, color=GRAY)
    b.text(0, .43, "Minimum-score rule:  birch → aa", fontsize=14, color=GREEN)
    b.text(0, .32, "Maximum-score rule:  amber → zz", fontsize=14, color=BLUE)
    b.text(0, .15, "Both singleton rules commute with renaming.\nNaturality alone does not prefer minimum over maximum.", fontsize=12.5, linespacing=1.5)
    b.text(0, .015, "A temporary name order cannot create information absent from the input.", fontsize=11, color=GRAY)

    c = fig.add_subplot(grid[1, 0], projection="3d")
    sphere_plot(c, False)
    c.set_title(r"3  $a=0$: tangent planes $x\cdot v=0$", loc="left", pad=5, fontsize=16)
    c.text2D(.0, .94, r"$P_n e_1=e_1-n(n\cdot e_1)/(n\cdot n)$", transform=c.transAxes, fontsize=13)
    c.text2D(.0, .04, r"The $e_1$ projection vanishes at $x=\pm e_1$.", transform=c.transAxes, fontsize=12, color=RED)
    c.text2D(.0, -.035, r"Orange: $e_2$ is a legal local replacement at either zero.", transform=c.transAxes, fontsize=11.5, color=ORANGE)
    c.text2D(.0, -.11, "The degree-two obstruction excludes every continuous global choice.", transform=c.transAxes, fontsize=11.2, color=RED)

    d = fig.add_subplot(grid[1, 1], projection="3d")
    sphere_plot(d, True)
    d.set_title(r"4  $a=2$: changed planes $(x+2e_3)\cdot v=0$", loc="left", pad=5, fontsize=16)
    d.text2D(.0, .94, r"$n=x+2e_3$,  $n_3\geq1$", transform=d.transAxes, fontsize=13)
    d.text2D(.0, .04, r"$\|P_n e_1\|^2=(n_2^2+n_3^2)/(n\cdot n)>0$.", transform=d.transAxes, fontsize=12, color=GREEN)
    d.text2D(.0, -.035, r"$v=P_n e_1/\|P_n e_1\|$ is a continuous global rule.", transform=d.transAxes, fontsize=11.5, color=GREEN)
    d.text2D(.0, -.11, "Both inputs admit legal unit arrows at every original point x.", transform=d.transAxes, fontsize=11.2)
    fig.text(.5, .018, "Arrows are evaluated at sample sphere points. The exact formulas and certificate checks establish the stated global claims.", ha="center", fontsize=11, color=GRAY)
    save(fig, out, "native-controls")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    result = exact_checks()
    (args.out_dir/"figure_checks.json").write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    style()
    common_figure(args.out_dir)
    controls_figure(args.out_dir)
    print(json.dumps({"exact_checks_passed": result["exact_check_count"],
        "outputs": [str((args.out_dir/name).resolve()) for name in
            ("common-inference.svg", "common-inference.png", "native-controls.svg", "native-controls.png", "figure_checks.json")]}, indent=2))


if __name__ == "__main__":
    main()
