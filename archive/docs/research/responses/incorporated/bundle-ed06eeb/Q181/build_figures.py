#!/usr/bin/env python3
"""Build Q181 figures and a reader sheet without answers or producer traces.

Python 3.10+, matplotlib. The two exact checkers use only the standard library.
Run from this directory: python3 build_figures.py

The small assignment layout search enumerates placements on a 3 by 3 grid.
Its per-connected-set grid objectives are: no false contacts or crossings;
minimum sum of squared directed endpoint distances; minimum grid bounding
area; a deterministic tie-break. Subsequent rigid rotation and packing
preserve incidence and endpoint distances, but do not optimize page area.
It does NOT claim to minimize human comprehension time or all drawing costs.
Native supports are computed by the exact checkers. No input supplies cycles,
row multipliers, coordinates, or a verdict label to this script.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations
from pathlib import Path
import html
import json
import math
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

import assignment_check as ac
import linear_check as lc

ROOT = Path(__file__).resolve().parent
INK = "#173447"
BLUE = "#24627a"
GOLD = "#b16a26"
PALE_BLUE = "#dcebf0"
PALE_GOLD = "#f7e5cf"
GRAY = "#62717a"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "svg.fonttype": "none", "axes.titleweight": "bold",
    "figure.facecolor": "white", "savefig.facecolor": "white",
})


def cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def on_segment(a, b, p):
    return (cross(a, b, p) == 0 and
            min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and
            min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))


def proper_crossing(a, b, c, d):
    return cross(a, b, c)*cross(a, b, d) < 0 and cross(c, d, a)*cross(c, d, b) < 0


def contact_layout(adjacency):
    """An exact finite layout search, with disconnected sets separated.

    Up to five vertices per connected set are supported by this small grid.
    Larger native instances remain supported by assignment_check.py; this
    bounded physical realization reports a limit instead of inventing edges.
    """
    n = len(adjacency)
    undirected = {tuple(sorted((i, j))) for i in range(n) for j in adjacency[i]}
    neighbors = [set() for _ in range(n)]
    for i, j in undirected:
        neighbors[i].add(j)
        neighbors[j].add(i)
    groups = []
    unseen = set(range(n))
    while unseen:
        seed = min(unseen)
        stack, group = [seed], set()
        while stack:
            i = stack.pop()
            if i in group:
                continue
            group.add(i)
            stack.extend(neighbors[i]-group)
        unseen -= group
        groups.append(tuple(sorted(group)))
    grid = tuple((x, y) for x in (-1, 0, 1) for y in (-1, 0, 1))
    positions, offset, tried = {}, 0.0, 0
    for group in groups:
        if len(group) > 5:
            raise ValueError("The declared 3x3 layout search supports at most five connected vertices.")
        edges = sorted(e for e in undirected if e[0] in group)
        if len(group) == 1:
            best = {group[0]: (0, 0)}
        else:
            best, best_score = None, None
            for values in permutations(grid, len(group)):
                tried += 1
                p = dict(zip(group, values))
                if any(on_segment(p[i], p[j], p[k]) for i, j in edges for k in group if k not in (i, j)):
                    continue
                if any(proper_crossing(p[a], p[b], p[c], p[d])
                       for k, (a, b) in enumerate(edges) for c, d in edges[k+1:]
                       if len({a, b, c, d}) == 4):
                    continue
                xs, ys = zip(*values)
                length = sum((p[i][0]-p[j][0])**2+(p[i][1]-p[j][1])**2
                             for i in group for j in adjacency[i])
                area = (max(xs)-min(xs)+1)*(max(ys)-min(ys)+1)
                center = sum(xs)**2 + sum(ys)**2
                score = (length, area, center, values)
                if best_score is None or score < best_score:
                    best, best_score = p, score
            if best is None:
                raise ValueError("No admissible layout on the declared finite grid.")
        xs, ys = zip(*best.values())
        cx, cy = sum(xs)/len(xs), sum(ys)/len(ys)
        # Rotation preserves incidences and endpoint distances, not grid
        # membership or the axis-aligned bounding-area tie-break.
        sxx = sum((x-cx)**2 for x in xs)
        syy = sum((y-cy)**2 for y in ys)
        sxy = sum((x-cx)*(y-cy) for x, y in zip(xs, ys))
        angle = .5*math.atan2(2*sxy, sxx-syy) if len(group)>1 else 0.0
        cs, sn = math.cos(angle), math.sin(angle)
        turned = {i: ((x-cx)*cs+(y-cy)*sn, -(x-cx)*sn+(y-cy)*cs) for i, (x, y) in best.items()}
        lo, hi = min(x for x, _ in turned.values()), max(x for x, _ in turned.values())
        for i, (x, y) in turned.items():
            positions[i] = (x-lo+offset, y)
        offset += max(hi-lo, .35)+1.35
    return positions, tried


def draw_assignment(ax, problem, title, positions=None):
    adjacency = ac.exchange_adjacency(problem)
    if positions is None:
        positions, tried = contact_layout(adjacency)
    else:
        tried = 0
    radius = .16
    node_patches = {}
    for i, (x, y) in positions.items():
        node_patches[i] = Circle((x, y), radius, facecolor="white", edgecolor=INK, linewidth=1.8, zorder=4)
        ax.add_patch(node_patches[i])
    for i, successors in enumerate(adjacency):
        for j in sorted(successors):
            a, b = positions[i], positions[j]
            reciprocal = i in adjacency[j]
            curvature = .28 if reciprocal else 0.0
            arrow = FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=15,
                                    linewidth=2.1, color=BLUE,
                                    connectionstyle=f"arc3,rad={curvature}",
                                    patchA=node_patches[i], patchB=node_patches[j],
                                    shrinkA=0, shrinkB=0, zorder=1)
            ax.add_patch(arrow)
            dx, dy = b[0]-a[0], b[1]-a[1]
            norm = math.hypot(dx, dy)
            displacement = -.27 if reciprocal else .14
            tx = (a[0]+b[0])/2-displacement*dy/norm
            ty = (a[1]+b[1])/2+displacement*dx/norm
            ax.text(tx, ty, f"{problem.workers[i]}→{problem.workers[j]}",
                    ha="center", va="center", fontsize=9, color=BLUE,
                    bbox={"facecolor":"white", "edgecolor":"none", "pad":1.0}, zorder=3)
    for i, (x, y) in positions.items():
        ax.text(x, y, problem.workers[i], ha="center", va="center", color=INK, fontsize=13, zorder=5)
    xs, ys = zip(*positions.values())
    ax.set_xlim(min(xs)-.55, max(xs)+.55)
    ax.set_ylim(min(ys)-.65, max(ys)+.65)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, loc="left", color=INK, pad=10)
    return positions, tried


def save(fig, name):
    fig.savefig(ROOT/f"{name}.svg", bbox_inches="tight")
    fig.savefig(ROOT/f"{name}.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def format_fraction(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def draw_runs(ax, runs, origin, y, color, pale, unit=.72):
    start = origin
    for run in runs:
        width = float(run["length"])*unit
        ax.add_patch(Rectangle((start, y), width, .40, facecolor=pale, edgecolor=color, linewidth=1.5))
        for tick in range(1, math.ceil(float(run["length"]))):
            xx = start + tick*unit
            ax.plot([xx, xx], [y, y+.07], color=color, linewidth=.7)
        weight = run["weight"]
        row_tag = run["row_id"] if weight == 1 else f'{format_fraction(weight)}·{run["row_id"]}'
        ax.text(start+width/2, y+.20, f'{row_tag}: {format_fraction(run["length"])}',
                ha="center", va="center", fontsize=10, color=INK)
        start += width
    return start


def draw_strips(ax, certificate, title):
    x = 0.4
    for strip in certificate["strips"]:
        width = float(max(strip["positive_total"], strip["negative_total"]))*.72
        name = "constant" if strip["kind"] == "constant" else strip["name"]+" coefficient"
        ax.text(x+width/2, 1.65, name, ha="center", va="center", color=INK, fontsize=12)
        ax.text(x-.12, 1.2, "+", ha="right", va="center", color=BLUE)
        ax.text(x-.12, .45, "−", ha="right", va="center", color=GOLD)
        draw_runs(ax, strip["positive"], x, 1.0, BLUE, PALE_BLUE)
        draw_runs(ax, strip["negative"], x, .25, GOLD, PALE_GOLD)
        ax.plot([x, x], [.16, 1.48], color=GRAY, linewidth=.8)
        ends = (strip["positive_total"], strip["negative_total"])
        for endpoint in sorted(set(ends)):
            xx = x+float(endpoint)*.72
            ax.plot([xx, xx], [.13, 1.48], color=GRAY, linewidth=.8, linestyle=(0, (2, 3)))
        x += width+1.05
    ax.plot([.4, 1.12], [-.28, -.28], color=INK, linewidth=1.6)
    ax.text(.76, -.52, "1 unit", ha="center", color=GRAY, fontsize=9)
    ax.set_xlim(-.05, max(7.5, x-.45))
    ax.set_ylim(-.7, 2.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, loc="left", color=INK)


def native_examples():
    a = ac.make_problem(({1,2}, {2,3}, {1,3}))
    b = ac.make_problem(({1,2}, {1,2}, {3}))
    c = ac.make_problem(({1,2}, {2,3}, {1,3,4}, {4,5}, {3,5}))
    renamed = ("P", "K", "R", "M", "T")
    d = ac.AssignmentProblem(renamed, tuple("job_"+w for w in renamed),
            tuple(frozenset("job_"+renamed[int(j[1:])-1] for j in row) for row in c.allowed),
            tuple("job_"+w for w in renamed))
    return a, b, c, d


def strip_ablation(ax, strip, assembled, title):
    origin = .6
    draw_runs(ax, strip["positive"], origin, 2.05, BLUE, PALE_BLUE)
    ax.text(.45, 2.25, "+", ha="right", va="center", color=BLUE)
    if assembled:
        draw_runs(ax, strip["negative"], origin, 1.10, GOLD, PALE_GOLD)
        ax.text(.45, 1.30, "−", ha="right", va="center", color=GOLD)
    else:
        for k, run in enumerate(strip["negative"]):
            draw_runs(ax, [run], origin, 1.10-k*.85, GOLD, PALE_GOLD)
            ax.text(.45, 1.30-k*.85, "−", ha="right", va="center", color=GOLD)
    ax.plot([origin, origin], [.15, 2.6], color=GRAY, linewidth=.8)
    ax.set_xlim(0, 4.0)
    ax.set_ylim(-.1, 3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, loc="left", color=INK)


def svg_body(path):
    data = path.read_text()
    return data[data.index("<svg"):]


def build():
    started = time.perf_counter()
    a, b, c, d = native_examples()
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.7))
    evaluations = 0
    for problem, title, ax in zip((a,b,c), ("A", "B", "C"), axes.flat):
        pos, count = draw_assignment(ax, problem, title)
        evaluations += count
        if title == "C":
            c_positions = pos
    draw_assignment(axes[1,1], d, "D", c_positions)
    fig.subplots_adjust(hspace=.33, wspace=.22)
    save(fig, "assignment_figures")

    data = lc.example_inputs()
    analyses = {name: lc.analyze(**kwargs) for name, kwargs in data.items()}
    certificates = {}
    for name in ("G", "L"):
        candidates = analyses[name]["minimal_infeasible_certificates"]
        if len(candidates) != 1:
            raise ValueError("The worked example does not have its proved unique minimal support.")
        certificates[name] = candidates[0]
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.7))
    draw_strips(axes[0], certificates["G"], "I")
    draw_strips(axes[1], certificates["L"], "II")
    fig.subplots_adjust(hspace=.28)
    save(fig, "inequality_figures")

    fig, axes = plt.subplots(1, 2, figsize=(11, 3.4))
    strip = next(s for s in certificates["G"]["strips"] if s["kind"] == "constant")
    strip_ablation(axes[0], strip, True, "III")
    strip_ablation(axes[1], strip, False, "IV")
    save(fig, "arrangement_ablation")

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7))
    draw_assignment(axes[0], a, "V")
    ax = axes[1]
    for k, name in enumerate(a.workers):
        ax.add_patch(Circle((.7+k*1.1, 2.7), .14, facecolor="white", edgecolor=INK, linewidth=1.5))
        ax.text(.7+k*1.1, 2.7, name, ha="center", va="center", color=INK)
    for k, (i, j) in enumerate(((1,2), (0,1), (2,0))):
        y = 2.05-k*.72
        ax.add_patch(FancyArrowPatch((.5,y),(3.0,y),arrowstyle="-|>",mutation_scale=15,color=BLUE,linewidth=2.1))
        ax.text(1.75,y+.16,f"{a.workers[i]}→{a.workers[j]}",ha="center",color=BLUE,fontsize=10)
    ax.set_xlim(0,3.6); ax.set_ylim(0,3.1); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("VI",loc="left",color=INK)
    save(fig, "contact_ablation")

    fig, axes = plt.subplots(1,3,figsize=(13,3.3),gridspec_kw={"width_ratios":[1.3,1.3,1]})
    for ax, terms, title in zip(axes[:2], (("ac","ad","bc","bd"),("ac","bc","ad","bd")), ("VII","VIII")):
        for j,t in enumerate(terms):
            ax.add_patch(Rectangle((j,1),1,.8,edgecolor=BLUE,facecolor=PALE_BLUE,linewidth=1.4))
            ax.text(j+.5,1.4,t,ha="center",va="center",color=INK,fontsize=13)
        ax.set_xlim(-.15,4.15);ax.set_ylim(0,2.5);ax.set_aspect("equal");ax.axis("off")
        ax.set_title(title,loc="left",color=INK)
    ax=axes[2]
    # Positive sample a=1,b=2,c=2,d=1. The symbolic boundaries label the family.
    for x,y,w,h,t in ((0,2,2,1,"ac"),(2,2,1,1,"ad"),(0,0,2,2,"bc"),(2,0,1,2,"bd")):
        ax.add_patch(Rectangle((x,y),w,h,edgecolor=BLUE,facecolor=PALE_BLUE,linewidth=1.4))
        ax.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=13,color=INK)
    for x,t in ((1,"c"),(2.5,"d")):
        ax.text(x,3.17,t,ha="center",color=INK)
    for y,t in ((2.5,"a"),(1,"b")):
        ax.text(-.16,y,t,ha="right",va="center",color=INK)
    ax.set_xlim(-.5,3.2);ax.set_ylim(-.15,3.55);ax.set_aspect("equal");ax.axis("off")
    ax.set_title("IX",loc="left",color=INK)
    save(fig,"factor_contact_figures")

    assignment_legend = """<p>Worker and job names are distinct sorts. The reference assignment gives worker <i>i</i> job <i>j</i><sub>i</sub>. Each circle names one worker. An arrow labelled <i>i</i>→<i>k</i> means that worker <i>i</i> permits job <i>j</i><sub>k</sub>. Every worker also permits their reference job; the arrows give <b>all</b> other permissions. Jobs must be distinct in a complete assignment. D renames 1,2,3,4,5 as P,K,R,M,T, and renames their reference jobs correspondingly.</p>
    <p><b>Question.</b> For A, B, C and D, recover every feasible assignment. Which workers are fixed? For each worker who can change jobs, which other workers must change whenever that worker changes?</p>
    <p><b>Permitted acts.</b> Read a name; follow an arrow to its endpoint; check equal endpoint names; keep a list; revisit a branch. A cycle may be selected by giving each worker on it the reference job of its successor. Cycles selected together must have distinct workers. Workers on no selected cycle keep their reference jobs. Check the resulting assignment against the stated permissions and distinctness rule. Justify that the cycle inspection was exhaustive.</p>"""
    inequality_legend = """<p>Each rectangle denotes the magnitude of a <b>coefficient</b> contributed by the tagged native row, not the value of an unknown variable. Upper rails add positive coefficients; lower rails add absolute values of negative coefficients. Adjacent rectangles add their lengths. Each rail pair has a common origin and scale. The numeral on a rectangle gives its exact length in the displayed unit. Every selected row is used with multiplier 1; unselected rows have multiplier 0. Each selected row contributes all its nonzero variable and constant coefficients, once each in the appropriate lane; check these against the original inequalities below. Equal variable-rail endpoints license cancellation of that variable after the rows are added. In the constant lane, compare the two total endpoints and translate their signed difference back to the summed inequality. A zero-length rail has no rectangle.</p>
    <p><b>Question.</b> For I and II, do real values of x and y satisfy all four native inequalities? Recover nonnegative multipliers for original rows that justify any negative answer. Do not assume that missing a certificate establishes a positive answer.</p>
    <table><thead><tr><th>Row</th><th>I</th><th>II</th></tr></thead><tbody><tr><td>r1</td><td>−x ≤ −2</td><td>−x ≤ −2</td></tr><tr><td>r2</td><td>−y ≤ −2</td><td>−y ≤ 0</td></tr><tr><td>r3</td><td>x + y ≤ 3</td><td>x + y ≤ 3</td></tr><tr><td>r4</td><td>x ≤ 10</td><td>x ≤ 1</td></tr></tbody></table>"""
    body = f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Q181 reader sheet</title>
    <style>body{{max-width:980px;margin:36px auto;padding:0 24px;color:#173447;font:17px/1.55 system-ui,sans-serif}}h1{{font-size:30px}}h2{{margin-top:38px}}svg{{max-width:100%;height:auto}}table{{border-collapse:collapse;margin:18px 0}}td,th{{border:1px solid #bac9cf;padding:7px 18px;text-align:left}}p{{margin:12px 0}}section{{page-break-inside:avoid}}@media print{{body{{font-size:12pt;margin:10mm}}h2{{page-break-before:auto}}}}</style>
    <h1>Q181 · Reader sheet</h1><p>This sheet supplies figures, legends, native premises and questions. No feasibility verdict, assignment list, or producer trace is printed. The figures expose selected source evidence; the coefficient convention below fixes the weight of each depicted row.</p>
    <section><h2>Assignments</h2>{assignment_legend}{svg_body(ROOT/'assignment_figures.svg')}</section>
    <section><h2>Real inequalities</h2>{inequality_legend}{svg_body(ROOT/'inequality_figures.svg')}</section>
    <section><h2>Arrangement changes</h2><p>III and IV use exactly the same constant rectangles, labels and lengths. The variable cancellations from I apply to both. Recover the same native consequence and record any additional addition or relocation needed.</p>{svg_body(ROOT/'arrangement_ablation.svg')}
    <p>V and VI give the same labelled nonreference permissions. In VI, search the printed arrow labels when an endpoint no longer provides a local continuation. Compare the equality checks needed to recover the same assignments.</p>{svg_body(ROOT/'contact_ablation.svg')}</section>
    <section><h2>Term contacts</h2><p>The native polynomial is ac + ad + bc + bd. In VII and VIII, one local distributivity contraction may combine only adjacent cards. The first contraction must extract a common letter from a,b,c,d; extraction of the unit factor 1 does not count. Which first pairings can be made without relocation? In IX, the four cell areas are their labels; a,b,c,d are positive. Read off the side lengths of the full rectangle. The pictured sample uses a=1,b=2,c=2,d=1; its labelled construction uses the same cumulative boundaries for every positive choice.</p>{svg_body(ROOT/'factor_contact_figures.svg')}</section></html>"""
    (ROOT/"Q181-reader.html").write_text(body)
    (ROOT/"native-inputs.json").write_text(json.dumps({
        "assignments": [{"name":name,"workers":p.workers,"base":p.base,"permissions":{w:sorted(s) for w,s in zip(p.workers,p.allowed)}} for name,p in zip("ABCD",(a,b,c,d))],
        "linear":lc.json_value(data)},indent=2)+"\n")
    summary = {
        "layout_candidates_examined": evaluations,
        "layout_bound": "3x3 integer grid; at most 5 vertices per connected set",
        "layout_objective": "pre-rotation, per-connected-set grid: no false contacts/crossings; squared directed endpoint distances; grid bounding area; tie-break",
        "display_postprocessing": "rigid rotation and separation of connected sets; page area not optimized",
        "native_inputs_supply": "permissions/base or rational A,b only",
        "figures": ["assignment_figures", "inequality_figures", "arrangement_ablation", "contact_ablation", "factor_contact_figures"],
        "linear_analyses": lc.json_value(analyses),
        "seconds": round(time.perf_counter()-started,4),
        "matplotlib_version": matplotlib.__version__,
    }
    (ROOT/"figure-build.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps({k:v for k,v in summary.items() if k != "linear_analyses"},indent=2))


if __name__ == "__main__":
    build()
