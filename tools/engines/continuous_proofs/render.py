#!/usr/bin/env python3
"""Data-bound continuous vector views for cg/1 certificates.

This module is a display consumer, never a proof producer.  Mathematical claims
are the exact expressions in the independently checked certificate.  Polylines,
field arrows, decimal labels, and interaction shading use floating arithmetic.
The same certificate expressions drive SVG snapshots and linked HTML controls.
No problem-name or world-name dispatch occurs here.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import html
import itertools
import json
import math
from pathlib import Path
from typing import Any


INK = "#172c43"
BLUE = "#2367bc"
TEAL = "#087f7b"
PURPLE = "#8050ad"
ORANGE = "#cc6932"
GRAY = "#6a7a8d"
GRID = "#dce5ed"
PAPER = "#ffffff"
BG = "#f2f5f8"


def expression(source: Any) -> list:
    """Parse the numeric display fragment without eval or sympify."""
    if isinstance(source, (int, float)):
        return ["n", source]
    source = str(source)
    if len(source) > 65536:
        raise ValueError("Expression exceeds display parser limit")
    tree = ast.parse(source, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > 10000:
        raise ValueError("Expression exceeds display parser tree limit")

    def walk(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return ["n", node.value]
        if isinstance(node, ast.Name) and not node.id.startswith("_"):
            return ["v", node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            return ["neg" if isinstance(node.op, ast.USub) else "pos", walk(node.operand)]
        operations = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Pow: "^"}
        if isinstance(node, ast.BinOp) and type(node.op) in operations:
            return [operations[type(node.op)], walk(node.left), walk(node.right)]
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"sqrt", "log", "sin", "cos", "xlogx", "Abs"} and len(node.args) == 1 and not node.keywords:
            return [node.func.id, walk(node.args[0])]
        raise ValueError(f"Unsupported display expression syntax: {type(node).__name__}")

    return walk(tree.body)


def number(tree: list, env: dict[str, float]) -> float:
    """Evaluate a parsed expression numerically; nonreal points return NaN."""
    op = tree[0]
    try:
        if op == "n":
            return float(tree[1])
        if op == "v":
            return float(env.get(tree[1], math.nan))
        a = number(tree[1], env)
        if op == "neg":
            return -a
        if op == "pos":
            return a
        if op == "sqrt":
            return math.sqrt(a)
        if op == "log":
            return math.log(a)
        if op == "sin":
            return math.sin(a)
        if op == "cos":
            return math.cos(a)
        if op == "Abs":
            return abs(a)
        if op == "xlogx":
            return a * math.log(a) if a > 0 else (0.0 if a == 0 else math.nan)
        b = number(tree[2], env)
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            return a / b
        if op == "^":
            val = a**b
            return float(val) if not isinstance(val, complex) else math.nan
    except (ValueError, ZeroDivisionError, OverflowError):
        return math.nan
    return math.nan


def value(source: Any, env=None) -> float:
    return number(expression(source), env or {})


def canonical(value_: Any) -> str:
    return json.dumps(value_, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value_: Any) -> str:
    return hashlib.sha256(canonical(value_).encode()).hexdigest()


def fmt(x: float, digits=4) -> str:
    if not math.isfinite(x):
        return "undefined"
    if x == 0:
        return "0"
    return f"{x:.{digits}g}"


def esc(text) -> str:
    return html.escape(str(text), quote=True)


def comparison_trees(source):
    root = ast.parse(str(source), mode="eval").body
    operators = {ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==", ast.NotEq: "!="}
    if not isinstance(root, ast.Compare) or any(type(op) not in operators for op in root.ops):
        raise ValueError("Unsupported comparison")
    terms = [root.left]+list(root.comparators)
    return [[operators[type(op)], expression(ast.unparse(terms[i])), expression(ast.unparse(terms[i+1]))] for i, op in enumerate(root.ops)]


def comparisons_hold(conditions, env):
    for op, ltree, rtree in conditions:
        left, right = number(ltree, env), number(rtree, env)
        if not (math.isfinite(left) and math.isfinite(right)):
            return False
        if not {"<": left < right, "<=": left <= right, ">": left > right, ">=": left >= right, "==": left == right, "!=": left != right}[op]:
            return False
    return True


def polynomial_coefficients(tree, variable):
    """Exact expression trees for coefficients; evaluation is deferred to display."""
    def add(a, b, op="+"):
        return [[op, a[i] if i < len(a) else ["n", 0], b[i] if i < len(b) else ["n", 0]] for i in range(max(len(a), len(b)))]

    def mul(a, b):
        out = [["n", 0] for _ in range(len(a)+len(b)-1)]
        for i, left in enumerate(a):
            for j, right in enumerate(b):
                out[i+j] = ["+", out[i+j], ["*", left, right]]
        return out

    op = tree[0]
    if op == "v" and tree[1] == variable:
        return [["n", 0], ["n", 1]]
    if op in ("v", "n"):
        return [tree]
    if op in ("neg", "pos"):
        return [[op, t] for t in polynomial_coefficients(tree[1], variable)]
    if op in ("+", "-", "*"):
        left, right = polynomial_coefficients(tree[1], variable), polynomial_coefficients(tree[2], variable)
        return mul(left, right) if op == "*" else add(left, right, op)
    if op == "/":
        left, right = polynomial_coefficients(tree[1], variable), polynomial_coefficients(tree[2], variable)
        if len(right) != 1:
            raise ValueError("Nonpolynomial denominator")
        return [["/", t, right[0]] for t in left]
    if op == "^":
        base = polynomial_coefficients(tree[1], variable)
        power = number(tree[2], {})
        if len(base) == 1:
            return [tree]
        if not math.isfinite(power) or power < 0 or power != int(power) or power > 8:
            raise ValueError("Unsupported polynomial power")
        result = [["n", 1]]
        for _ in range(int(power)):
            result = mul(result, base)
        return result
    child = polynomial_coefficients(tree[1], variable)
    if len(child) == 1:
        return [tree]
    raise ValueError("Nonpolynomial expression")


def quadratic_roots(coefficients, env):
    """Closed-form roots of an exact coefficient tree, rounded only for display."""
    coeff = [number(t, env) for t in coefficients]
    while len(coeff) > 1 and coeff[-1] == 0:
        coeff.pop()
    if not all(math.isfinite(x) for x in coeff):
        return [], False
    if len(coeff) == 1:
        return [], coeff[0] == 0
    if len(coeff) == 2:
        return [-coeff[0]/coeff[1]], False
    if len(coeff) != 3:
        raise ValueError("A quadratic display rule received higher degree")
    c, b, a = coeff
    disc = b*b-4*a*c
    if disc < 0:
        return [], False
    if disc == 0:
        return [-b/(2*a)], False
    # Product of roots avoids cancellation in the root close to zero.
    q = -.5*(b+math.copysign(math.sqrt(disc), b))
    roots = [q/a, c/q] if q else [0.0]
    return sorted(set(roots)), False


def entropy(values) -> float:
    return -sum(x * math.log2(x) for x in values if x > 0)


def information(p: list[float], shape: list[int]) -> dict:
    """Three-axis entropy and conditional product distribution for display."""
    outcomes = list(itertools.product(*(range(n) for n in shape)))
    subsets = [s for size in range(1, 4) for s in itertools.combinations(range(3), size)]
    marginals = {}
    for subset in subsets:
        slots = {}
        for prob, outcome in zip(p, outcomes):
            key = tuple(outcome[k] for k in subset)
            slots[key] = slots.get(key, 0.0) + prob
        marginals[subset] = slots
    h = {s: entropy(list(marginals[s].values())) for s in subsets}
    mutual = h[(0,)] + h[(1,)] - h[(0, 1)]
    conditional = h[(0, 2)] + h[(1, 2)] - h[(2,)] - h[(0, 1, 2)]
    q = []
    for outcome in outcomes:
        x, y, z = outcome
        pz = marginals[(2,)][(z,)]
        q.append(marginals[(0, 2)][(x, z)] * marginals[(1, 2)][(y, z)] / pz if pz > 0 else 0.0)
    hellinger = sum((math.sqrt(max(a, 0.0)) - math.sqrt(max(b, 0.0))) ** 2 for a, b in zip(p, q)) / math.log(2)
    return {"mutual": max(0.0, mutual), "conditional": max(0.0, conditional), "interaction": mutual - conditional, "q": q, "hellinger": hellinger, "marginals": [[marginals[(i,)][(v,)] for v in range(shape[i])] for i in range(3)], "entropies": [h[s] for s in subsets]}


def axis(x, y, width, height, xr, yr, xlabel="", ylabel="", key="") -> dict:
    return {"x": x, "y": y, "w": width, "h": height, "xr": list(xr), "yr": list(yr), "xlabel": xlabel, "ylabel": ylabel, "key": key}


def xy(a, x, y):
    return (a["x"] + (x-a["xr"][0])/(a["xr"][1]-a["xr"][0])*a["w"], a["y"]+a["h"]-(y-a["yr"][0])/(a["yr"][1]-a["yr"][0])*a["h"])


def text(x, y, content, size=15, color=INK, anchor="start", weight=400, extra=""):
    return f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{esc(content)}</text>'


def line(x1, y1, x2, y2, color=GRAY, width=1.5, dash="", extra=""):
    return f'<line x1="{x1:.10f}" y1="{y1:.10f}" x2="{x2:.10f}" y2="{y2:.10f}" stroke="{color}" stroke-width="{width}"' + (f' stroke-dasharray="{dash}"' if dash else "") + f' {extra}/>'


def circle(x, y, r=5, fill=BLUE, stroke=PAPER, width=2, extra=""):
    return f'<circle cx="{x:.10f}" cy="{y:.10f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def rect(x, y, w, h, fill, stroke="none", radius=0, extra=""):
    return f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{fill}" stroke="{stroke}" rx="{radius}" {extra}/>'


def axes_markup(a, ticks=4):
    out = [rect(a["x"], a["y"], a["w"], a["h"], PAPER)]
    for i in range(ticks+1):
        vx = a["xr"][0] + (a["xr"][1]-a["xr"][0])*i/ticks
        vy = a["yr"][0] + (a["yr"][1]-a["yr"][0])*i/ticks
        px, py = xy(a, vx, vy)
        out += [line(px, a["y"], px, a["y"]+a["h"], GRID, 1), line(a["x"], py, a["x"]+a["w"], py, GRID, 1)]
        out += [text(px, a["y"]+a["h"]+25, fmt(vx, 3), 12, GRAY, "middle"), text(a["x"]-12, py+4, fmt(vy, 3), 12, GRAY, "end")]
    if a["xr"][0] <= 0 <= a["xr"][1]:
        px, _ = xy(a, 0, 0)
        out += [line(px, a["y"], px, a["y"]+a["h"], "#a8b8c7", 1.3)]
    if a["yr"][0] <= 0 <= a["yr"][1]:
        _, py = xy(a, 0, 0)
        out += [line(a["x"], py, a["x"]+a["w"], py, "#a8b8c7", 1.3)]
    out += [text(a["x"]+a["w"]/2, a["y"]+a["h"]+49, a["xlabel"], 14, INK, "middle"), text(a["x"]-15, a["y"]-14, a["ylabel"], 14, INK)]
    return "".join(out)


def path(a, pts, color=BLUE, width=2.5, dash="", extra=""):
    parts = []
    active = False
    for p in pts:
        if p is None or not all(math.isfinite(v) for v in p):
            active = False
            continue
        x, y = xy(a, *p)
        parts.append(f'{"L" if active else "M"}{x:.10f},{y:.10f}')
        active = True
    return f'<path d="{" ".join(parts)}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"' + (f' stroke-dasharray="{dash}"' if dash else "") + f' {extra}/>'


def samples(lo, hi, n=360):
    return [lo + (hi-lo)*i/n for i in range(n+1)]


def contour(a, fun, color, width=1.5, nx=52, ny=40):
    """Marching-cell display interpolation; its zero equation is certified separately."""
    xs, ys = samples(*a["xr"], nx), samples(*a["yr"], ny)
    vals = [[fun(x, y) for x in xs] for y in ys]
    out = []
    for j in range(ny):
        for i in range(nx):
            vs = [vals[j][i], vals[j][i+1], vals[j+1][i+1], vals[j+1][i]]
            ps = [(xs[i], ys[j]), (xs[i+1], ys[j]), (xs[i+1], ys[j+1]), (xs[i], ys[j+1])]
            if not all(math.isfinite(v) for v in vs):
                continue
            crossings = []
            for k in range(4):
                l = (k+1) % 4
                if (vs[k] >= 0) != (vs[l] >= 0):
                    t = vs[k]/(vs[k]-vs[l])
                    crossings.append((ps[k][0]+t*(ps[l][0]-ps[k][0]), ps[k][1]+t*(ps[l][1]-ps[k][1])))
            for k in range(0, len(crossings)-1, 2):
                out += [path(a, crossings[k:k+2], color, width)]
    return "".join(out)


def arrow_field(a, vector, states, env, color=ORANGE, nx=16, ny=10):
    out = []
    for x in samples(*a["xr"], nx)[1:-1]:
        for y in samples(*a["yr"], ny)[1:-1]:
            local = dict(env, **{states[0]: x, states[1]: y})
            vx, vy = (number(tree, local) for tree in vector[:2])
            sx = vx*a["w"]/(a["xr"][1]-a["xr"][0])
            sy = -vy*a["h"]/(a["yr"][1]-a["yr"][0])
            norm = math.hypot(sx, sy)
            if not math.isfinite(norm) or norm < 1e-9:
                continue
            x0, y0 = xy(a, x, y)
            length = 16
            sx, sy = sx/norm*length, sy/norm*length
            out += [line(x0-sx/2, y0-sy/2, x0+sx/2, y0+sy/2, color, 1.1, extra='marker-end="url(#arrow)" opacity=".66"')]
    return "".join(out)


def svg_start(model, height, subtitle, selection=None):
    binding = {"spec_sha256": model["spec_sha256"], "certificate_sha256": model["certificate_sha256"], "record_paths": model["record_paths"], "display_parameters": env_of(model), "selection": selection or {}, "arithmetic": "floating display samples; exact expressions are certificate data"}
    warning = "" if comparisons_hold(model.get("parameter_constraints", []), env_of(model)) else text(46, 95, "Outside the source parameter domain: certificate conclusions do not apply to these display values.", 12, PURPLE)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 {height}" role="img" aria-labelledby="title-{model["id"]}"><title id="title-{model["id"]}">{esc(model["title"])}</title><metadata>{esc(canonical(binding))}</metadata><defs><marker id="arrow" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto"><path d="M0,0 L5,2.5 L0,5 Z" fill="{ORANGE}"/></marker>' + "".join(f'<clipPath id="clip-{model["id"]}-{key}"><rect x="{a["x"]}" y="{a["y"]}" width="{a["w"]}" height="{a["h"]}"/></clipPath>' for key, a in model.get("axes", {}).items()) + f'</defs><rect width="1440" height="{height}" fill="{BG}"/><g font-family="Inter, Segoe UI, DejaVu Sans, sans-serif">' + text(46, 43, model["title"], 24, INK, weight=700) + text(46, 70, subtitle, 14, GRAY) + f'<g data-layer="domain-warning">{warning}</g>'


def svg_end(height, note="Curves and decimal labels are display approximations; proof obligations use the exact certificate expressions."):
    return line(46, height-53, 1394, height-53, GRID) + text(46, height-27, note, 12, GRAY) + "</g></svg>"


def clipped(model, key, content, role="geometry"):
    return f'<g data-layer="{role}-{key}" clip-path="url(#clip-{model["id"]}-{key})">{content}</g>'


def build_parameters(spec):
    display = spec.get("display", {})
    values = display.get("parameters", {})
    ranges = display.get("ranges", {})
    out = []
    for name in spec.get("parameters", []):
        exact = values.get(name, "1")
        v = value(exact)
        if not math.isfinite(v):
            v = 1.0
        lo, hi = ranges.get(name, [min(-2.0, v-1), max(2.0, v+1)])
        lo, hi = value(lo), value(hi)
        if not (math.isfinite(lo) and math.isfinite(hi) and lo < hi):
            lo, hi = v-2, v+2
        out.append({"name": name, "value": v, "exact": str(exact), "min": lo, "max": hi})
    return out


def env_of(model):
    return {p["name"]: p["value"] for p in model["parameters"]}


def conic_data(model, env, t=0.3):
    rec = model["record"]
    if model["mode"] == "variance":
        u, v = [number(e, env) for e in model["weight_trees"]]
        if not (u > 0 and v > 0):
            return None
        lo, hi = -1/v, 1/u
        local = dict(env, s=1.0)
        coordinate = "r"
    else:
        lo, hi = -1.0, 1.0
        local = dict(env, m=1.0)
        coordinate = "d"
    qroots, qzero = quadratic_roots(model["radicand_coefficients"], local)
    eroots, equality_all = quadratic_roots(model["equality_coefficients"], local)
    qcoeff = [number(t, local) for t in model["radicand_coefficients"]]
    while len(qcoeff) > 1 and qcoeff[-1] == 0:
        qcoeff.pop()

    def qvalue(x):
        if len(qcoeff) == 3 and len(qroots) == 2:
            return qcoeff[2]*(x-qroots[0])*(x-qroots[1])
        if len(qcoeff) == 3 and len(qroots) == 1:
            return qcoeff[2]*(x-qroots[0])**2
        if len(qcoeff) == 2 and qroots:
            return qcoeff[1]*(x-qroots[0])
        return number(model["qtree"], dict(local, **{coordinate: x}))

    pts, target = [], []
    roots_in_section = [x for x in qroots if lo <= x <= hi]
    partition = sorted(set([lo, hi]+roots_in_section))
    middles = [(left+right)/2 for left, right in zip(partition, partition[1:])]
    for x in sorted(set(samples(lo, hi, 480)+roots_in_section+middles+([x for x in eroots if lo < x < hi]))):
        at = dict(local, **{coordinate: x})
        q, l = qvalue(x), number(model["ltree"], at)
        pts.append((x, 0.0) if x in roots_in_section else ((x, math.sqrt(q)) if q >= 0 else None))
        target.append((x, l))
    ymax = max([p[1] for p in pts if p] + [p[1] for p in target if math.isfinite(p[1])] + [1])*1.23
    ymin = min(0.0, min((p[1] for p in target if math.isfinite(p[1])), default=0.0))*1.15
    x = lo+(hi-lo)*t
    at = dict(local, **{coordinate: x})
    q = qvalue(x)
    h = math.sqrt(q) if q >= 0 else math.nan
    a, b = [number(tree, at) for tree in model["pullback_trees"]]
    return {"lo": lo, "hi": hi, "xr": [lo-(hi-lo)*.05, hi+(hi-lo)*.05], "yr": [ymin, max(ymax, 1.25)], "curve": pts, "target": target, "x": x, "h": h, "a": a, "b": b, "at": at, "coordinate": coordinate, "radicand_roots": roots_in_section, "equality_roots": [x for x in eroots if lo < x < hi and number(model["ltree"], dict(local, **{coordinate: x})) >= 0], "equality_all": equality_all}


def conic_layers(model, data, env):
    a = model["axes"]["conic"]
    a["xr"], a["yr"] = data["xr"], data["yr"]
    out = [path(a, data["target"], ORANGE, 2, "8 5"), path(a, data["curve"], BLUE, 3.6)]
    for x in (data["lo"], data["hi"]):
        at = dict(data["at"], **{data["coordinate"]: x})
        q = number(model["qtree"], at)
        if q >= 0 or x in data["radicand_roots"]:
            px, py = xy(a, x, 0.0 if x in data["radicand_roots"] else math.sqrt(q))
            out += [circle(px, py, 6, PAPER, BLUE, 2.5, extra='data-role="open endpoint"')]
    if math.isfinite(data["h"]):
        px, py = xy(a, data["x"], data["h"])
        target_y = number(model["ltree"], data["at"])
        _, ly = xy(a, data["x"], target_y)
        out += [line(px, py, px, ly, TEAL, 2.5), circle(px, py, 7, TEAL)]
    for x in data["radicand_roots"]:
        if data["lo"] < x < data["hi"]:
            out += [circle(*xy(a, x, 0), 4.5, BLUE, PAPER, 1.5, 'data-role="included radicand-zero"')]
    if data["equality_all"]:
        out += [path(a, data["curve"], PURPLE, 1.8, "3 5", 'data-role="equality entire locus"')]
    for x in data["equality_roots"]:
        y = number(model["ltree"], dict(data["at"], **{data["coordinate"]: x}))
        out += [circle(*xy(a, x, y), 4.5, PURPLE, PAPER, 1.5, 'data-role="equality"')]
    return "".join(out)


def quadratic_svg(model):
    env = env_of(model)
    data = conic_data(model, env)
    if data is None:
        return unsupported_svg(model, "The selected display weights are outside the open positive weight domain.")
    model["axes"]["conic"]["xr"] = data["xr"]
    model["axes"]["conic"]["yr"] = data["yr"]
    a, b = model["axes"]["conic"], model["axes"]["inputs"]
    scale = min(705/(a["xr"][1]-a["xr"][0]), 360/(a["yr"][1]-a["yr"][0]))
    a["w"], a["h"] = (a["xr"][1]-a["xr"][0])*scale, (a["yr"][1]-a["yr"][0])*scale
    a["x"], a["y"] = 90+(705-a["w"])/2, 150+(360-a["h"])/2
    endpoints = [dict(data["at"], **{data["coordinate"]: x}) for x in (data["lo"], data["hi"])]
    maximum = max(number(t, point) for t in model["pullback_trees"] for point in endpoints)*1.08
    b["xr"] = b["yr"] = [0, maximum]
    out = [svg_start(model, 920, "A positive scaling section turns the graph into a conic. Equal horizontal and vertical units preserve its metric geometry.")]
    out += [text(70, 116, "01  ADAPTED CONIC", 13, GRAY, weight=700), text(910, 116, "02  INPUT SECTION", 13, GRAY, weight=700)]
    out += [text(320, 116, ", ".join(f'{p["name"]} ≈ {fmt(p["value"])}' for p in model["parameters"]), 13, INK, extra='data-readout="parameters"')]
    out += [f'<g data-axis="conic">{axes_markup(a)}</g>', clipped(model, "conic", conic_layers(model, data, env)), f'<g data-axis="inputs">{axes_markup(b)}</g>']
    input_curve = []
    for x in samples(data["lo"], data["hi"]):
        at = dict(data["at"], **{data["coordinate"]: x})
        input_curve.append(tuple(number(tree, at) for tree in model["pullback_trees"]))
    geometry = path(b, [(0, 0), (maximum, maximum)], "#a5c9cf", 1.5, "5 5") + path(b, input_curve, BLUE, 3)
    for x, y in (input_curve[0], input_curve[-1]):
        px, py = xy(b, x, y)
        geometry += circle(px, py, 6, PAPER, BLUE, 2)
    px, py = xy(b, data["a"], data["b"])
    geometry += circle(px, py, 7, TEAL)
    out += [clipped(model, "inputs", geometry), text(78, 587, "Solid blue: sampled conic equation", 14, BLUE), text(378, 587, "Dashed orange: comparison height", 14, ORANGE), text(78, 613, "Hollow endpoints: a = 0 or b = 0, excluded from the domain", 13, GRAY)]
    rec = model["record"]
    q = rec.get("variance", {}).get("reduced", rec.get("reduced", rec["radicand"]))
    equality = f'{rec["variance"]["factor"]}*r**2' if rec.get("variance") else rec.get("comparison_reduced", rec.get("equality", "unavailable"))
    out += [rect(58, 640, 1324, 190, PAPER, GRID, 12), text(80, 671, "EXACT DATA BINDING", 12, GRAY, weight=700), text(80, 702, f'{rec["height"]}² = {q}', 18, INK, weight=600), text(80, 734, f'Equality: {equality} = 0, with the original domain and h = target', 14, PURPLE)]
    if model["mode"] == "variance":
        out += [text(80, 766, f'Weighted section s = 1; {rec["variance"]["pullback"]}', 14, GRAY)]
    else:
        out += [text(80, 766, f'm = 1; {rec.get("pullback", {})}; d belongs to (-1, 1)', 14, GRAY)]
    out += [text(80, 798, f'Selected: {rec["variables"][0]} ≈ {fmt(data["a"])}; {rec["variables"][1]} ≈ {fmt(data["b"])}; {rec["height"]} ≈ {fmt(data["h"])}', 14, TEAL, extra='data-readout="selected"')]
    out += [svg_end(920)]
    return "".join(out)


def parameter_svg(model):
    env = env_of(model)
    a = model["axes"]["parameter"]
    names = model["parameter_names"]
    out = [svg_start(model, 810, "Exact parameter boundaries are supplied by the coefficient analysis. Background colours summarize signs at display samples."), text(78, 116, "PARAMETER REGIMES", 13, GRAY, weight=700), axes_markup(a)]
    tiles = []
    nx, ny = 44, 34
    dx, dy = (a["xr"][1]-a["xr"][0])/nx, (a["yr"][1]-a["yr"][0])/ny
    for i in range(nx):
        for j in range(ny):
            x, y = a["xr"][0]+(i+.5)*dx, a["yr"][0]+(j+.5)*dy
            at = dict(env, **{names[0]: x, names[1]: y})
            aa, bb = number(model["A"], at), number(model["B"], at)
            if aa < 0 or aa+bb < 0:
                color = "#eceff3"
            elif aa <= 1 and aa+bb <= 1:
                color = "#cfede6"
            elif aa >= 1 and aa+bb >= 1:
                color = "#dae6f7"
            else:
                color = "#f7e4d1"
            px, py = xy(a, x-dx/2, y+dy/2)
            tiles += [rect(px, py, a["w"]/nx+.3, a["h"]/ny+.3, color)]
    for i, tree in enumerate(model["boundaries"]):
        tiles += [contour(a, lambda x, y, tree=tree: number(tree, dict(env, **{names[0]: x, names[1]: y})), [INK, PURPLE, GRAY, TEAL, BLUE][i % 5], 1.8)]
    px, py = xy(a, env[names[0]], env[names[1]])
    out += [clipped(model, "parameter", "".join(tiles))]
    out += [f'<g data-layer="parameter-point">{circle(px, py, 7, INK, PAPER, 3)}</g>']
    labels = [("#cfede6", "Everywhere real and upper bounded by the mean"), ("#dae6f7", "Everywhere real and lower bounded by the mean"), ("#f7e4d1", "Everywhere real; the comparison changes with the input"), ("#eceff3", "Not real on the entire positive input cone")]
    for i, (color, label) in enumerate(labels):
        out += [rect(920, 160+44*i, 18, 18, color, GRID, 3), text(950, 174+44*i, label, 13)]
    out += [text(920, 390, "Boundary equations", 17, INK, weight=600)]
    for i, eq in enumerate(model["boundary_text"]):
        out += [text(920, 425+34*i, f'{eq} = 0', 15, [INK, PURPLE, GRAY, TEAL, BLUE][i % 5])]
    out += [text(920, 632, "A + B·t,  0 ≤ t < 1", 19, INK, weight=600), text(920, 663, "t = d²/m²; the endpoint t = 1 is excluded.", 13, GRAY), text(920, 692, "Exact degenerate and restricted-real cases are", 13, GRAY), text(920, 714, "specified in the certificate and scope proof.", 13, GRAY), svg_end(810)]
    return "".join(out)


def probability_point(model, params=None, slice_index=0):
    if model["slices"]:
        s = model["slices"][slice_index]
        pvalues = params if params is not None else model["initial_slice_weights"][slice_index]
        env = dict(env_of(model), **dict(zip(s["parameters"], pvalues)))
        return [max(0, number(tree, env)) for tree in s["map_trees"]]
    if model["witnesses"]:
        return [value(x, env_of(model)) for x in model["witnesses"][0]["probabilities"]]
    return [1/len(model["coordinates"])]*len(model["coordinates"])


def simplex_xy(a, params):
    u = params[0] if params else 0
    v = params[1] if len(params) > 1 else 0
    return xy(a, u+.5*v, v*math.sqrt(3)/2 if len(params) > 1 else math.sqrt(3)/4)


def probability_geometry(model, p, params, slice_index=0):
    info = information(p, model["shape"])
    a, b = model["axes"]["simplex"], model["axes"]["information"]
    layers = {}
    sx, sy = simplex_xy(a, params)
    layers["simplex-point"] = circle(sx, sy, 7, INK, PAPER, 3)
    ix, iy = xy(b, info["mutual"], info["conditional"])
    layers["information-point"] = circle(ix, iy, 8, INK, PAPER, 3)
    tiles = []
    for i, prob in enumerate(p):
        x, y = 83+i*160, 631
        side = 86*math.sqrt(max(0, prob))
        qside = 86*math.sqrt(max(0, info["q"][i]))
        tiles += [rect(x, y, 96, 96, "#f8fafc", GRID, 7), rect(x+48-side/2, y+48-side/2, side, side, "#b7d2f0"), rect(x+48-qside/2, y+48-qside/2, qside, qside, "none", ORANGE, 0, 'stroke-width="1.8"')]
        tiles += [text(x+48, y+115, model["outcomes"][i], 13, GRAY, "middle"), text(x+48, y+138, f'p ≈ {fmt(prob)}', 13, INK, "middle")]
    layers["probabilities"] = "".join(tiles)
    bars = []
    for k, marginal in enumerate(info["marginals"]):
        x, y = 92+k*430, 823
        bars += [text(x, y-13, f'{model["axes_names"][k]} marginal', 13, GRAY), rect(x, y, 310, 20, "#dae5ef", radius=3), rect(x, y, 310*marginal[0], 20, TEAL, radius=3), text(x, y+44, "   |   ".join(f'{v}: {fmt(prob)}' for v, prob in enumerate(marginal)), 13, INK)]
    layers["marginals"] = "".join(bars)
    layers["readout"] = text(80, 934, f'I(X;Y) ≈ {fmt(info["mutual"])}    I(X;Y|Z) ≈ {fmt(info["conditional"])}    interaction ≈ {fmt(info["interaction"])} bits', 18, INK, weight=600) + text(80, 967, f'Conditional divergence lower bound: Σ(√p − √q)² / ln 2 ≈ {fmt(info["hellinger"])} bits', 15, TEAL)
    return layers


def probability_svg(model, slice_index=0):
    a, b = model["axes"]["simplex"], model["axes"]["information"]
    params = model["initial_slice_weights"][slice_index] if model["slices"] else [.4]
    p = probability_point(model, params, slice_index)
    out = [svg_start(model, 1070, "Affine probability weights are linked to two nonnegative information coordinates. The diagonal records interaction sign without signed areas.", {"slice": model["slices"][slice_index]["name"] if model["slices"] else None, "affine_weights": params}), text(78, 115, "01  CONTINUOUS SIMPLEX SECTION", 13, GRAY, weight=700), text(815, 115, "02  NONNEGATIVE INFORMATION PLANE", 13, GRAY, weight=700)]
    out += [rect(60, 130, 626, 394, PAPER, GRID, 12), f'<g data-axis="information">{axes_markup(b)}</g>']
    base = []
    if model["slices"]:
        s = model["slices"][slice_index]
        dimensions = len(s["parameters"])
        if dimensions == 2:
            n = 23
            for i in range(n):
                for j in range(n-i):
                    center = [(i+1/3)/n, (j+1/3)/n]
                    probs = probability_point(model, center, slice_index)
                    interaction = information(probs, model["shape"])["interaction"]
                    color = "#d7ede6" if interaction >= 0 else "#e7ddf2"
                    points = [simplex_xy(a, [i/n, j/n]), simplex_xy(a, [(i+1)/n, j/n]), simplex_xy(a, [i/n, (j+1)/n])]
                    base += [f'<polygon points="{" ".join(f"{x:.3f},{y:.3f}" for x, y in points)}" fill="{color}" stroke="{color}" stroke-width=".3"/>']
                    if i+j < n-1:
                        points = [simplex_xy(a, [(i+1)/n, j/n]), simplex_xy(a, [(i+1)/n, (j+1)/n]), simplex_xy(a, [i/n, (j+1)/n])]
                        interaction = information(probability_point(model, [(i+2/3)/n, (j+2/3)/n], slice_index), model["shape"])["interaction"]
                        color = "#d7ede6" if interaction >= 0 else "#e7ddf2"
                        base += [f'<polygon points="{" ".join(f"{x:.3f},{y:.3f}" for x, y in points)}" fill="{color}" stroke="{color}" stroke-width=".3"/>']
            edge = [simplex_xy(a, uv) for uv in ([0, 0], [1, 0], [0, 1], [0, 0])]
            base += [f'<path d="M{edge[0][0]},{edge[0][1]} ' + " ".join(f'L{x},{y}' for x, y in edge[1:]) + f'" fill="none" stroke="{GRAY}" stroke-width="1.5"/>']
            vertex_params = [[0, 0], [1, 0], [0, 1]]
        else:
            x1, y1 = simplex_xy(a, [0])
            x2, y2 = simplex_xy(a, [1])
            base += [line(x1, y1, x2, y2, BLUE, 4)]
            vertex_params = [[0], [1]]
        for i, uv in enumerate(vertex_params):
            px, py = simplex_xy(a, uv)
            label = s["vertices"][i] if i < len(s["vertices"]) else ("residual weight" if i == 0 else s["parameters"][i-1])
            base += [circle(px, py, 5, PAPER, GRAY, 1.5), text(px, py+25 if i != 2 else py-15, label, 13, INK, "middle")]
        base += [text(84, 495, "Green: I(X;Y) ≥ I(X;Y|Z)   ·   Violet: I(X;Y) < I(X;Y|Z)", 12, GRAY)]
    else:
        base += [text(100, 290, "No affine slice was supplied; select a supplied exact point.", 15, GRAY)]
    out += [f'<g data-layer="slice-base">{"".join(base)}</g>']
    info_base = [path(b, [(0, 0), (1.08, 1.08)], INK, 2, "6 5")]
    if model["slices"]:
        s = model["slices"][slice_index]
        for v in ([0] if len(s["parameters"]) == 1 else samples(0, 1, 10)):
            points = []
            for u in samples(0, 1-v, 100):
                inf = information(probability_point(model, [u, v], slice_index), model["shape"])
                points.append((inf["mutual"], inf["conditional"]))
            info_base += [path(b, points, "#a9b9cc", 1.0)]
        if len(s["parameters"]) == 2:
            for u in samples(0, 1, 10):
                points = []
                for v in samples(0, 1-u, 100):
                    inf = information(probability_point(model, [u, v], slice_index), model["shape"])
                    points.append((inf["mutual"], inf["conditional"]))
                info_base += [path(b, points, "#a9b9cc", 1.0)]
    for witness in model["witnesses"]:
        inf = information([value(p, env_of(model)) for p in witness["probabilities"]], model["shape"])
        px, py = xy(b, inf["mutual"], inf["conditional"])
        info_base += [circle(px, py, 5, PAPER, BLUE, 2), text(px+10 if inf["mutual"] < .8 else px-10, py-10, witness["name"], 12, BLUE, "start" if inf["mutual"] < .8 else "end")]
    out += [f'<g data-layer="base-information">{"".join(info_base)}</g>']
    out += [text(1140, 424, "positive interaction", 13, TEAL), text(850, 223, "negative interaction", 13, PURPLE), text(84, 591, "03  PROBABILITY AS SQUARE AREA", 13, GRAY, weight=700), text(585, 591, "Blue area: pxyz     Orange outline: qxyz = pxz pyz / pz (zero when pz = 0)", 13, GRAY)]
    layers = probability_geometry(model, p, params, slice_index)
    for key, layer in layers.items():
        out += [f'<g data-layer="{key}">{layer}</g>']
    out += [text(80, 997, "Exact equality: pxyz pz = pxz pyz for every outcome. The square-root distance is zero exactly when p = q.", 13, GRAY), svg_end(1070, "Shading, mapped curves, and decimal values are floating display samples. The diagonal and nonnegativity/equality assertions are exact certificate claims.")]
    return "".join(out)


def equilibrium_points(record, env, coordinates=None):
    points = []
    for eq in record.get("equilibria", []):
        try:
            p = [value(t, env) for t in eq["point"]]
            local = dict(env, **dict(zip(record.get("states", []), p)))
            conditions = [c for source in eq.get("conditions", []) for c in comparison_trees(source)]
            if not comparisons_hold(conditions, local):
                continue
            if coordinates:
                p = [p[record["states"].index(k)] for k in coordinates]
            if len(p) == 2 and all(math.isfinite(x) for x in p):
                det = value(eq["determinant"], env)
                trace = value(eq["trace"], env)
                disc = value(eq["discriminant"], env)
                if det < 0:
                    kind = "saddle"
                elif det > 0 and trace < 0:
                    kind = "attracting spiral" if disc < 0 else "attracting node"
                elif det > 0 and trace > 0:
                    kind = "repelling spiral" if disc < 0 else "repelling node"
                elif det > 0 and trace == 0:
                    kind = "center" if record.get("mechanical") and value(record["mechanical"]["damping"], env) == 0 else "linear elliptic"
                else:
                    kind = "nonhyperbolic"
                points.append({"point": p, "kind": kind, "energy": value(eq.get("energy", "0"), env), "exact": eq})
        except (ValueError, TypeError, KeyError):
            continue
    return points


def root_samples(fun, lo, hi, count=800):
    xs = samples(lo, hi, count)
    roots = []
    prev_x, prev_y = xs[0], fun(xs[0])
    for x in xs[1:]:
        y = fun(x)
        if math.isfinite(prev_y) and math.isfinite(y):
            if prev_y == 0:
                roots.append(prev_x)
            elif y*prev_y < 0:
                l, h, fl = prev_x, x, prev_y
                for _ in range(45):
                    mid = (l+h)/2
                    fm = fun(mid)
                    if fm*fl <= 0:
                        h = mid
                    else:
                        l, fl = mid, fm
                roots.append((l+h)/2)
        prev_x, prev_y = x, y
    if math.isfinite(prev_y) and prev_y == 0:
        roots.append(prev_x)
    unique = []
    for x in roots:
        if not unique or abs(x-unique[-1]) > (hi-lo)*1e-5:
            unique.append(x)
    return unique


def mechanical_level(model, energy, env=None):
    """Certified biquadratic interval structure, evaluated without merging roots.

    The smaller squared root is computed from the product of roots.  In
    particular, an energy strictly below a barrier cannot acquire a spurious
    connection through that barrier through a residual tolerance.
    """
    env = env or env_of(model)
    lo, hi = model["axes"]["phase"]["xr"]
    if model.get("biquadratic_trees"):
        c4, c2, c0 = [number(t, env) for t in model["biquadratic_trees"]]
        constant = c0-energy
        disc = c2*c2-4*c4*constant
        if not all(math.isfinite(v) for v in [c4, c2, c0, energy]) or c4 <= 0 or disc < 0:
            return {"roots": [], "intervals": [], "biquadratic": True}
        if disc == 0:
            s0 = s1 = -c2/(2*c4)
        else:
            auxiliary = -.5*(c2+math.copysign(math.sqrt(disc), c2))
            s0, s1 = sorted([auxiliary/c4, constant/auxiliary]) if auxiliary else (0.0, 0.0)
        roots = sorted(set(q for s in [s0, s1] if s >= 0 for q in [-math.sqrt(s), math.sqrt(s)]))
        intervals = []
        if s1 >= 0:
            outer, inner = math.sqrt(s1), math.sqrt(max(s0, 0))
            candidates = [(-outer, -inner), (inner, outer)] if inner > 0 else [(-outer, outer)]
            intervals = [[max(left, lo), min(right, hi)] for left, right in candidates if max(left, lo) <= min(right, hi)]
        return {"roots": [q for q in roots if lo <= q <= hi], "intervals": intervals, "biquadratic": True, "squared_roots": [s0, s1], "coefficient": c4}
    potential, qname = model["potential_tree"], model["q"]
    fun = lambda q: number(potential, dict(env, **{qname: q}))-energy
    roots = root_samples(fun, lo, hi)
    for tree in model.get("critical_point_trees", []):
        q = number(tree, env)
        if lo <= q <= hi and fun(q) == 0 and q not in roots:
            roots.append(q)
    roots.sort()
    intervals = []
    edges = sorted(set([lo, hi]+roots))
    for left, right in zip(edges, edges[1:]):
        if fun((left+right)/2) < 0:
            intervals.append([left, right])
    for q in roots:
        if not any(left <= q <= right for left, right in intervals):
            intervals.append([q, q])
    return {"roots": roots, "intervals": intervals, "biquadratic": False}


def energy_paths(a, potential, qname, env, energy, color=BLUE, width=2.6, dash="", level=None):
    upper, lower = [], []
    if level is None:
        raise ValueError("Phase energy curves require an explicit admissible interval decomposition")
    for left, right in level["intervals"]:
        if left == right:
            upper += [(left, 0), None]
            lower += [(left, 0), None]
            continue
        for i, q in enumerate(samples(left, right, 450)):
            if level.get("biquadratic") and "squared_roots" in level:
                s0, s1 = level["squared_roots"]
                kinetic = 2*level["coefficient"]*(s1-q*q)*(q*q-s0)
                # Membership in the analytically derived interval establishes
                # nonnegativity; max only removes evaluation roundoff there.
                kinetic = max(kinetic, 0)
            else:
                kinetic = 2*(energy-number(potential, dict(env, **{qname: q})))
            if q in level["roots"]:
                kinetic = 0
            if kinetic >= 0:
                p = math.sqrt(kinetic)
                upper.append((q, p))
                lower.append((q, -p))
            else:
                upper.append(None)
                lower.append(None)
        upper.append(None)
        lower.append(None)
    return path(a, upper, color, width, dash) + path(a, lower, color, width, dash)


def basin_geometry(model, field_index, a=None):
    """Draw only the certified sublevel subsets and stable-branch enclosure."""
    record = model["records"][field_index]
    mechanical = record["mechanical"]
    tube = mechanical.get("basin_tube")
    if not tube:
        return ""
    env, a = env_of(model), a or model["axes"]["phase"]
    topology = mechanical.get("topology", {})
    energy = value(topology.get("saddle_energy", 0), env)
    level = mechanical_level(model, energy, env)
    out = []
    for left, right in level["intervals"]:
        for l, r, fill in ((left, min(0, right), "#b7d5ed"), (max(0, left), right, "#b4dfd3")):
            if l >= r:
                continue
            upper = []
            for q in samples(l, r, 160):
                if level.get("biquadratic") and "squared_roots" in level:
                    s0, s1 = level["squared_roots"]
                    kinetic = 2*level["coefficient"]*(s1-q*q)*(q*q-s0)
                else:
                    kinetic = 2*(energy-number(model["potential_tree"], dict(env, **{model["q"]: q})))
                upper.append((q, math.sqrt(max(0, kinetic))))
            points = upper+[(q, -p) for q, p in reversed(upper)]
            pixel = [xy(a, *point) for point in points]
            out += [f'<path d="M{" L".join(f"{x:.10f},{y:.10f}" for x, y in pixel)} Z" fill="{fill}" fill-opacity=".65" stroke="none" data-role="certified sublevel basin subset"/>']
    r2, kappa, inner = [value(tube[k], env) for k in ("radius_squared", "stable_rate", "inner_rate")]
    if not (r2 > 0 and kappa >= inner > 0):
        return "".join(out)
    radius = math.sqrt(r2)
    for sign in (-1, 1):
        points = [(0, 0), (sign*radius, -sign*kappa*radius), (sign*radius, -sign*inner*radius)]
        pixel = [xy(a, *point) for point in points]
        out += [f'<path d="M{" L".join(f"{x:.10f},{y:.10f}" for x, y in pixel)} Z" fill="{PURPLE}" fill-opacity=".32" stroke="{PURPLE}" stroke-width="1.2" data-role="certified stable-branch enclosure"/>']
    out += [path(a, [(-radius, kappa*radius), (radius, -kappa*radius)], PURPLE, 1.5, "4 4", 'data-role="exact stable tangent"')]
    return "".join(out)


def topology_text(model, energy, field_index=0):
    topology = model["records"][field_index]["mechanical"].get("topology", {})
    env = dict(env_of(model), E=energy)
    for stratum in topology.get("strata", []):
        conditions = [c for source in stratum.get("conditions", []) for c in comparison_trees(source)]
        if comparisons_hold(conditions, env):
            return f'{stratum["level_components"]} level components; {stratum["regular_turns"]} regular turning points; {stratum["equilibria"]} equilibria on the level'
    return "See the exact level and turning equations."


def mechanical_layers(model, energy, field_index=0):
    env = env_of(model)
    qname, pname = model["q"], model["p"]
    pot = model["potential_tree"]
    ca, va, pa = [model["axes"][k] for k in ("configuration", "potential", "phase")]
    record = model["records"][field_index]
    level = mechanical_level(model, energy, env)
    roots = level["roots"]
    eqs = equilibrium_points(record, env, [qname, pname])
    guides, levels, configs, fields, dots = [], [], [], [], []
    for r in roots:
        px, _ = xy(va, r, 0)
        guides += [line(px, ca["y"]-7, px, pa["y"]+pa["h"], "#b9cad9", 1, "4 5")]
        configs += [circle(*xy(ca, r, .5), 5, BLUE), text(px, ca["y"]+ca["h"]+26, fmt(r), 12, BLUE, "middle")]
    segment = []
    for left, right in level["intervals"]:
        segment += [(left, .5), (right, .5), None]
    configs += [path(ca, segment, BLUE, 7)]
    levels += [path(va, [(va["xr"][0], energy), (va["xr"][1], energy)], BLUE, 2.2), energy_paths(pa, pot, qname, env, energy, BLUE, 3, level=level)]
    for eq in eqs:
        q, p = eq["point"]
        px, py = xy(pa, q, p)
        color = ORANGE if "attracting" in eq["kind"] else (PURPLE if eq["kind"] == "saddle" else TEAL)
        if eq["kind"] == "saddle":
            dots += [f'<path d="M{px},{py-6} L{px+6},{py} L{px},{py+6} L{px-6},{py} Z" fill="{color}" stroke="white" stroke-width="1.5"/>']
        else:
            dots += [circle(px, py, 6, color)]
        dots += [text(px+10, py-12, eq["kind"], 12, color)]
    fields += [arrow_field(pa, model["vectors"][field_index], model["states"], env)]
    interval_text = " ∪ ".join("{"+fmt(left)+"}" if left == right else f'[{fmt(left)}, {fmt(right)}]' for left, right in level["intervals"]) or "empty"
    tube = record["mechanical"].get("basin_tube")
    caption = "Purple band encloses the local stable branches; pale fills are guaranteed low-energy basin subsets." if tube else "Purple dashed: conservative critical energy. The damped stable boundary is shown only when its certified enclosure is available."
    return {"basin": basin_geometry(model, field_index), "guides": "".join(guides), "configuration": "".join(configs), "level": "".join(levels), "field": "".join(fields), "equilibria": "".join(dots), "intervals": text(80, 991, f'E ≈ {fmt(energy)}; displayed admissible q intervals (rounded endpoints): {interval_text}', 14, BLUE), "readout": text(80, 1025, f'Field: {record["field"]}    dH/dt = {record["lie"]}    divergence = {record["divergence"]}', 16, INK, weight=600), "topology": text(80, 1058, topology_text(model, energy, field_index), 13, INK), "basin-caption": text(80, 1085, caption, 13, GRAY)}


def mechanical_svg(model, field_index=0):
    env = env_of(model)
    ca, va, pa = [model["axes"][k] for k in ("configuration", "potential", "phase")]
    out = [svg_start(model, 1150, "One horizontal coordinate is synchronized across all three views. Vertical guides mark V(q) = E; simple roots are turning points.", {"field": model["records"][field_index]["field"], "energy": model["energy"]}), text(78, 116, "01  CONFIGURATION", 13, GRAY, weight=700), text(900, 116, ", ".join(f'{p["name"]} ≈ {fmt(p["value"])}' for p in model["parameters"]), 13, INK, extra='data-readout="parameters"'), text(78, 282, "02  POTENTIAL AND ENERGY", 13, GRAY, weight=700), text(78, 604, "03  PHASE PLANE", 13, GRAY, weight=700)]
    out += [rect(ca["x"], ca["y"], ca["w"], ca["h"], PAPER), line(ca["x"], ca["y"]+ca["h"]*.5, ca["x"]+ca["w"], ca["y"]+ca["h"]*.5, GRID, 3), f'<g data-axis="potential">{axes_markup(va)}</g>', f'<g data-axis="phase">{axes_markup(pa)}</g>']
    pot = model["potential_tree"]
    potential_curve = path(va, [(q, number(pot, dict(env, **{model["q"]: q}))) for q in samples(*va["xr"], 650)], INK, 3)
    critical = []
    eqs = equilibrium_points(model["records"][0], env, [model["q"], model["p"]])
    seen = []
    for eq in eqs:
        q, _ = eq["point"]
        e = eq["energy"]
        critical += [circle(*xy(va, q, e), 5, PURPLE)]
        if e not in seen:
            seen.append(e)
            critical += [path(va, [(va["xr"][0], e), (va["xr"][1], e)], PURPLE, 1.3, "5 5"), text(va["x"]+va["w"]-8, xy(va, 0, e)[1]-8, f'critical E ≈ {fmt(e)}', 12, PURPLE, "end")]
    out += [clipped(model, "potential", potential_curve+"".join(critical), "base")]
    layers = mechanical_layers(model, model["energy"], field_index)
    out += [f'<g data-layer="basin" clip-path="url(#clip-{model["id"]}-phase)">{layers.pop("basin")}</g>']
    separatrices = []
    for eq in eqs:
        if eq["kind"] == "saddle":
            separatrices += [energy_paths(pa, pot, model["q"], env, eq["energy"], PURPLE, 2.2, "7 5", mechanical_level(model, eq["energy"], env))]
    out += [clipped(model, "phase", "".join(separatrices), "critical-level")]
    for key, layer in layers.items():
        out += [f'<g data-layer="{key}">{layer}</g>']
    out += [svg_end(1150, "Blue: selected energy geometry; orange: selected vector field. Closely spaced roots remain distinct in the interval data, even below display resolution.")]
    return "".join(out)


def basin_svg(model):
    field_index = model["basin_field_index"]
    env, a = env_of(model), model["axes"]["phase"]
    record = model["records"][field_index]
    mech = record["mechanical"]
    tube, topo = mech["basin_tube"], mech["topology"]
    energy = value(topo["saddle_energy"], env)
    out = [svg_start(model, 970, "Certified sublevel basin subsets and a rigorous local enclosure of the stable manifold are distinct geometric statements."), text(78, 116, "DAMPED FIELD AND CERTIFIED BASIN GEOMETRY", 13, GRAY, weight=700), f'<g data-axis="phase">{axes_markup(a)}</g>']
    geometry = basin_geometry(model, field_index, a)
    geometry += energy_paths(a, model["potential_tree"], model["q"], env, energy, GRAY, 2, "7 5", mechanical_level(model, energy, env))
    geometry += arrow_field(a, model["vectors"][field_index], model["states"], env, nx=19, ny=17)
    for eq in equilibrium_points(record, env, model["states"]):
        geometry += circle(*xy(a, *eq["point"]), 6, PURPLE if eq["kind"] == "saddle" else ORANGE)
    out += [clipped(model, "phase", geometry, "basin")]
    out += [text(900, 162, "GUARANTEED BASIN SUBSETS", 13, GRAY, weight=700), text(900, 198, f'H < {topo["saddle_energy"]}, q < 0  →  ({topo["well_positions"][0]}, 0)', 16, BLUE), text(900, 230, f'H < {topo["saddle_energy"]}, q > 0  →  ({topo["well_positions"][1]}, 0)', 16, TEAL), text(900, 278, "No higher-energy basin is assigned by q sign.", 13, GRAY), text(900, 333, "CERTIFIED ADJACENT STABLE BRANCHES", 13, GRAY, weight=700), text(900, 370, "0 < q ≤ r:  −κq ≤ p ≤ −cq", 19, PURPLE, weight=600), text(900, 402, "The negative branch follows by central reflection.", 13, GRAY), text(900, 442, f'r² = {tube["radius_squared"]}', 15), text(900, 474, f'κ = {tube["stable_rate"]}', 14), text(900, 506, f'c = {tube["inner_rate"]}', 14), text(900, 551, "p = −κq is the exact tangent at the saddle.", 14, PURPLE), text(900, 595, "The purple band encloses the manifold.", 14, GRAY), text(900, 622, "It does not assert that either straight bound", 14, GRAY), text(900, 649, "is the nonlinear invariant manifold.", 14, GRAY), text(900, 704, "The dashed grey energy curve is the old", 14, GRAY), text(900, 731, "conservative separatrix. Damping breaks", 14, GRAY), text(900, 758, "its invariance: dH/dt = "+record["lie"], 14, GRAY), text(90, 873, f'Field parameters: '+", ".join(f'{p["name"]} ≈ {fmt(p["value"])}' for p in model["parameters"]), 14, INK, extra='data-readout="parameters"'), svg_end(970)]
    return "".join(out)


def polynomial_svg(model):
    a = model["axes"]["phase"]
    env = env_of(model)
    rec = model["record"]
    states = model["states"]
    out = [svg_start(model, 860, "A generic equation-driven view uses vector-field nullclines, scalar levels, and supplied singularity equations. No mechanical coordinates are assumed."), text(78, 116, "01  IMPLICIT LOCI AND VECTOR FIELD", 13, GRAY, weight=700), f'<g data-axis="phase">{axes_markup(a)}</g>']
    geo = []
    for tree, color in zip(model["vector_trees"], [TEAL, PURPLE]):
        geo += [contour(a, lambda x, y, tree=tree: number(tree, dict(env, **{states[0]: x, states[1]: y})), color, 2.7)]
    if model.get("scalar_tree"):
        for e in model["levels"]:
            geo += [contour(a, lambda x, y, e=e: number(model["scalar_tree"], dict(env, **{states[0]: x, states[1]: y}))-e, BLUE, 1.1)]
    geo += [arrow_field(a, model["vector_trees"], states, env, nx=19, ny=14)]
    for eq in equilibrium_points(rec, env):
        px, py = xy(a, *eq["point"])
        geo += [circle(px, py, 6, INK), text(px+10, py-10, eq["kind"], 12, INK)]
    out += [clipped(model, "phase", "".join(geo))]
    out += [text(945, 155, "EXACT DEFINING EQUATIONS", 13, GRAY, weight=700)]
    lines = [(f'{states[i]} derivative = {v}', [TEAL, PURPLE][i % 2]) for i, v in enumerate(rec.get("vector", []))]
    if rec.get("scalar") is not None:
        lines += [(f'Scalar = {rec["scalar"]}', BLUE), (f'Lie derivative = {rec.get("lie", "unavailable")}', INK)]
    for i, (s, color) in enumerate(lines):
        out += [text(945, 195+32*i, s, 14, color)]
    top = 195+32*len(lines)+35
    out += [text(945, top, "EQUILIBRIUM LINEARIZATIONS", 13, GRAY, weight=700)]
    for i, eq in enumerate(rec.get("equilibria", [])[:6]):
        out += [text(945, top+32+i*59, f'{eq.get("point", [])}', 13, INK), text(945, top+54+i*59, f'tr = {eq.get("trace", "?")}; det = {eq.get("determinant", "?")}; Δ = {eq.get("discriminant", "?")}', 12, GRAY)]
    out += [text(80, 744, "Teal / violet: derivative = 0   ·   Blue: scalar levels   ·   Orange: normalized field arrows", 13, GRAY), text(80, 773, "Implicit curves are display interpolations. Nonhyperbolic points require the higher-order conclusions stated by the checker.", 13, GRAY), svg_end(860)]
    return "".join(out)


def univariate_svg(model):
    env, name = env_of(model), model["states"][0]
    fa, ha = model["axes"]["derivative"], model["axes"]["scalar"]
    vector = model["vector_trees"][0]
    scalar = model.get("scalar_tree")
    curve = [(x, number(vector, dict(env, **{name: x}))) for x in samples(*fa["xr"], 650)]
    hcurve = [(x, number(scalar, dict(env, **{name: x}))) for x in samples(*ha["xr"], 650)] if scalar else []
    out = [svg_start(model, 1030, "The state coordinate aligns the derivative graph, scalar graph, and certified equilibria. Every displayed curve is evaluated from its exact expression."), text(78, 116, "01  DERIVATIVE GRAPH", 13, GRAY, weight=700), f'<g data-axis="derivative">{axes_markup(fa)}</g>', text(78, 513, "02  SCALAR GRAPH", 13, GRAY, weight=700), f'<g data-axis="scalar">{axes_markup(ha)}</g>', clipped(model, "derivative", path(fa, curve, TEAL, 3)), clipped(model, "scalar", path(ha, hcurve, BLUE, 3))]
    marks = []
    for eq in model["record"].get("equilibria", []):
        if len(eq.get("point", [])) != 1:
            continue
        x = value(eq["point"][0], env)
        if not math.isfinite(x):
            continue
        local = dict(env, **{name: x})
        if not comparisons_hold([c for source in eq.get("conditions", []) for c in comparison_trees(source)], local):
            continue
        slope = value(eq.get("jacobian", [[eq.get("trace", 0)]])[0][0], env)
        label = "attracting" if slope < 0 else "repelling" if slope > 0 else "nonhyperbolic"
        px, py = xy(fa, x, 0)
        marks += [line(px, fa["y"], px, ha["y"]+ha["h"], GRID, 1, "4 4"), circle(px, py, 6, ORANGE if slope > 0 else TEAL), text(px+10, py-12, label, 13, INK)]
        if scalar:
            marks += [circle(*xy(ha, x, number(scalar, local)), 6, BLUE)]
    out += [f'<g data-layer="one-equilibria">{"".join(marks)}</g>', '<g data-layer="one-selection"></g>', text(90, 925, "Field = "+str(model["record"]["vector"][0])+"; scalar = "+str(model["record"].get("scalar", "not supplied")), 15, INK), svg_end(1030)]
    return "".join(out)


def discriminant_svg(model):
    a = model["axes"]["parameter"]
    names, env = model["parameter_names"], env_of(model)
    out = [svg_start(model, 810, "Elimination provides exact necessary algebraic conditions for a singular equilibrium. Original equations and parameter constraints determine admissibility."), text(78, 116, "PARAMETER DEPENDENCE OF SINGULARITY CONDITIONS", 13, GRAY, weight=700), axes_markup(a)]
    geo = []
    colors = [BLUE, PURPLE, TEAL, ORANGE]
    for i, tree in enumerate(model["boundary_trees"]):
        if len(names) == 1:
            fn = lambda x, tree=tree: number(tree, dict(env, **{names[0]: x}))
            geo += [path(a, [(x, fn(x)) for x in samples(*a["xr"], 650)], colors[i % 4], 2.5)]
            for root in root_samples(fn, *a["xr"]):
                geo += [circle(*xy(a, root, 0), 5, colors[i % 4])]
        else:
            geo += [contour(a, lambda x, y, tree=tree: number(tree, dict(env, **{names[0]: x, names[1]: y})), colors[i % 4], 2.5)]
    out += [clipped(model, "parameter", "".join(geo)), text(950, 160, "EXACT RESULTANT EQUATIONS", 13, GRAY, weight=700)]
    for i, source in enumerate(model["boundary_text"]):
        out += [text(950, 203+46*i, source+" = 0", 15, colors[i % 4])]
    out += [text(950, 610, "The display does not assert that every", 13, GRAY), text(950, 634, "resultant zero has an admissible real", 13, GRAY), text(950, 658, "equilibrium. Inspect the original singular", 13, GRAY), text(950, 682, "equations and elimination assumptions below.", 13, GRAY), svg_end(810)]
    return "".join(out)


def unsupported_svg(model, reason):
    model.setdefault("axes", {})
    return svg_start(model, 300, "The renderer reports its mathematical coverage explicitly.") + text(70, 145, "No supported geometric record", 24, INK, weight=700) + text(70, 188, reason, 15, GRAY) + svg_end(300)


def _range(display, name, default):
    pair = display.get("ranges", {}).get(name, default)
    values = [value(x) for x in pair]
    return values if len(values) == 2 and all(math.isfinite(x) for x in values) and values[0] < values[1] else default


def build_models(spec, cert):
    parameters = build_parameters(spec)
    conditions = []
    for source in spec.get("domain", []):
        try:
            names = {node.id for node in ast.walk(ast.parse(source, mode="eval")) if isinstance(node, ast.Name)}
            if names <= set(spec.get("parameters", [])):
                conditions.extend(comparison_trees(source))
        except (ValueError, SyntaxError):
            pass
    common = {"spec_sha256": digest(spec), "certificate_sha256": digest(cert), "parameters": parameters, "parameter_constraints": conditions}
    title = spec.get("name", "Continuous geometry")
    models = []

    def one_dimensional(rec, section, index):
        name = rec["states"][0]
        xr = _range(spec.get("display", {}), name, [-2, 2])
        vt = expression(rec["vector"][0])
        ht = expression(rec["scalar"]) if rec.get("scalar") is not None else None
        env = {p["name"]: p["value"] for p in parameters}

        def bounds(tree):
            vals = [number(tree, dict(env, **{name: x})) for x in samples(*xr, 200)] if tree else [0, 1]
            vals = [x for x in vals if math.isfinite(x)] or [0, 1]
            lo, hi = min(0, min(vals)), max(0, max(vals))
            span = max(hi-lo, 1)
            return [lo-.1*span, hi+.1*span]

        model = dict(common, id=f"{section}-{index+1}-one", kind="univariate", title=title+" · one-dimensional flow", record=rec, record_paths=[f"{section}/{index}"], states=rec["states"], vector_trees=[vt], scalar_tree=ht)
        model["axes"] = {"derivative": axis(140, 155, 1160, 255, xr, bounds(vt), name, "derivative", "derivative"), "scalar": axis(140, 550, 1160, 255, xr, bounds(ht), name, "scalar", "scalar")}
        return model
    for i, rec in enumerate(cert.get("quadratics", [])):
        model = dict(common, id=f"quadratic-{i+1}", kind="quadratic", title=title+" · adapted conic", record=rec, record_paths=[f"quadratics/{i}"], cases=spec.get("display", {}).get("cases", []))
        variance = rec.get("variance")
        model["mode"] = "variance" if variance else "exchange"
        model["qtree"] = expression(variance["reduced"] if variance else rec.get("reduced", rec["radicand"]))
        model["ltree"] = expression(variance["target"] if variance else rec.get("target_reduced", rec["target"]))
        coordinate = "r" if variance else "d"
        equality_tree = expression(f'({variance["factor"]})*r**2') if variance else expression(rec.get("comparison_reduced", rec["comparison"]))
        model["radicand_coefficients"] = polynomial_coefficients(model["qtree"], coordinate)
        model["equality_coefficients"] = polynomial_coefficients(equality_tree, coordinate)
        pb = variance["pullback"] if variance else rec.get("pullback", {})
        model["pullback_trees"] = [expression(pb.get(v, v)) for v in rec["variables"]]
        if variance:
            model["weight_trees"] = [expression(x) for x in variance["weights"]]
        model["axes"] = {"conic": axis(90, 150, 705, 360, [-1.1, 1.1], [0, 1.5], "r / s" if variance else "d / m", "h / s" if variance else "h / m", "conic"), "inputs": axis(955, 150, 360, 360, [0, 2.1], [0, 2.1], rec["variables"][0], rec["variables"][1], "inputs")}
        models.append(model)
        if rec.get("symmetric") and len(parameters) == 2:
            s = rec["symmetric"]
            pm = dict(common, id=f"quadratic-{i+1}-parameters", kind="parameter", title=title+" · parameter boundaries", record=rec, record_paths=[f"quadratics/{i}/symmetric"], parameter_names=[p["name"] for p in parameters], A=expression(s["A"]), B=expression(s["B"]), boundaries=[expression(x) for x in s["parameter_boundaries"]], boundary_text=s["parameter_boundaries"])
            pm["axes"] = {"parameter": axis(90, 150, 760, 540, [parameters[0]["min"], parameters[0]["max"]], [parameters[1]["min"], parameters[1]["max"]], parameters[0]["name"], parameters[1]["name"], "parameter")}
            models.append(pm)
    for i, rec in enumerate(cert.get("probabilities", [])):
        probability = spec.get("probability", {})
        shape = probability.get("shape", [2, 2, 2])
        if len(shape) != 3 or math.prod(shape) != 8:
            models.append(dict(common, id=f"probability-{i+1}", kind="unsupported", title=title, axes={}, record_paths=[f"probabilities/{i}"], reason="The square-area display requires three binary axes."))
            continue
        coords = rec["coordinates"]
        model = dict(common, id=f"probability-{i+1}", kind="probability", title=title+" · simplex and information", record=rec, record_paths=[f"probabilities/{i}"], shape=shape, coordinates=coords, axes_names=rec["axes"], outcomes=["".join(map(str, x)) for x in itertools.product(*(range(n) for n in shape))], witnesses=rec.get("witnesses", []), slices=[])
        for s in rec.get("slices", []):
            raw = next((x for x in spec.get("slices", []) if x.get("name") == s.get("name")), {})
            if 1 <= len(s["parameters"]) <= 2:
                model["slices"].append(dict(s, map_trees=[expression(s["map"][c]) for c in coords], vertices=raw.get("vertices", [])))
        model["slices"].sort(key=lambda s: -len(s["parameters"]))
        model["initial_slice_weights"] = []
        display_env = env_of(model)
        for sl in model["slices"]:
            weights = [display_env.get(name, 1/(len(sl["parameters"])+1)) for name in sl["parameters"]]
            if any(w < 0 or w > 1 for w in weights) or sum(weights) > 1:
                weights = [1/(len(sl["parameters"])+1)]*len(sl["parameters"])
            model["initial_slice_weights"].append(weights)
        model["axes"] = {"simplex": axis(125, 160, 485, 290, [0, 1], [0, math.sqrt(3)/2], "", "", "simplex"), "information": axis(825, 145, 490, 340, [0, 1.08], [0, 1.08], "I(X;Y) [bits]", "I(X;Y | Z) [bits]", "information")}
        models.append(model)
    mechanical_groups = {}
    display = spec.get("display", {})
    for i, rec in enumerate(cert.get("flows", [])):
        if len(rec.get("states", [])) == 1:
            models.append(one_dimensional(rec, "flows", i))
        elif rec.get("mechanical") and len(rec.get("states", [])) == 2:
            key = canonical([rec["functional"], rec["scalar"], rec["states"]])
            mechanical_groups.setdefault(key, []).append((i, rec))
        elif len(rec.get("states", [])) == 2:
            model = dict(common, id=f"flow-{i+1}", kind="polynomial", title=title+" · "+rec["field"], record=rec, record_paths=[f"flows/{i}"], states=rec["states"], vector_trees=[expression(x) for x in rec["vector"]], scalar_tree=expression(rec["scalar"]) if rec.get("scalar") is not None else None, levels=[value(x) for x in display.get("levels", [-1, -.5, 0, .5, 1])])
            model["axes"] = {"phase": axis(100, 155, 755, 500, _range(display, rec["states"][0], [-2, 2]), _range(display, rec["states"][1], [-2, 2]), rec["states"][0], rec["states"][1], "phase")}
            models.append(model)
        else:
            models.append(dict(common, id=f"flow-{i+1}", kind="unsupported", title=title, axes={}, record_paths=[f"flows/{i}"], reason="The vector renderer supports one- and two-dimensional fields."))
    for i, group in enumerate(mechanical_groups.values()):
        recs = [r for _, r in group]
        rec = recs[0]
        mech = rec["mechanical"]
        env = {p["name"]: p["value"] for p in parameters}
        q, p = mech["q"], mech["p"]
        potential = expression(mech["potential"])
        critical = [value(x, env) for x in mech.get("critical_values", [])]
        critical = [x for x in critical if math.isfinite(x)] or [0]
        qrange = _range(display, q, [-2.05, 2.05])
        prange = _range(display, p, [-1.8, 1.8])
        vals = [number(potential, dict(env, **{q: x})) for x in samples(*qrange, 250)]
        vals = [x for x in vals if math.isfinite(x)] or [0, 1]
        vrange = _range(display, "V", [min(vals)-.13, min(max(vals)*1.08, max(critical)+1.2)])
        if vrange[1] <= vrange[0]:
            vrange[1] = vrange[0]+1
        min_e, max_e = min(critical)-.05, max(critical)+max(.6, (max(critical)-min(critical))*.7)
        levels = display.get("levels", [])
        interior = [value(e, env) for e in levels if min(critical) < value(e, env) < max(critical)]
        chosen = interior[0] if interior else ((min(critical)+max(critical))/2)
        model = dict(common, id=f"mechanical-{i+1}", kind="mechanical", title=title+" · aligned energy geometry", record_paths=[f"flows/{j}" for j, _ in group], records=recs, states=[q, p], q=q, p=p, potential_tree=potential, vectors=[[expression(r["vector"][r["states"].index(state)]) for state in (q, p)] for r in recs], energy=chosen, energy_range=[min(min_e, chosen), max(max_e, chosen)], supplied_levels=[{"exact": str(e), "value": value(e, env)} for e in levels])
        model["biquadratic_trees"] = [expression(x) for x in mech["biquadratic"]["coefficients"]] if mech.get("biquadratic") else None
        model["critical_point_trees"] = [expression(x) for x in mech.get("critical_points", [])]
        model["basin_tube_trees"] = [{key: expression(r["mechanical"]["basin_tube"][key]) for key in ("radius_squared", "stable_rate", "inner_rate")} if r["mechanical"].get("basin_tube") else None for r in recs]
        model["topology_trees"] = [{"saddle_energy": expression(r["mechanical"]["topology"]["saddle_energy"]), "strata": [dict(st, condition_trees=[c for source in st.get("conditions", []) for c in comparison_trees(source)]) for st in r["mechanical"]["topology"]["strata"]]} if r["mechanical"].get("topology") else None for r in recs]
        model["axes"] = {"configuration": axis(140, 145, 1170, 65, qrange, [0, 1], q, "", "configuration"), "potential": axis(140, 315, 1170, 205, qrange, vrange, q, "V(q)", "potential"), "phase": axis(140, 635, 1170, 280, qrange, prange, q, p, "phase")}
        models.append(model)
        for j, r in enumerate(recs):
            if not (r["mechanical"].get("basin_tube") and r["mechanical"].get("topology")):
                continue
            bm = json.loads(json.dumps(model))
            bm.update(id=f'mechanical-{i+1}-basin-{j+1}', kind="basin", title=title+" · stable boundary enclosure", basin_field_index=j, record=r)
            bm["axes"]["phase"] = axis(135, 150, 650, 650, qrange, prange, q, p, "phase")
            models.append(bm)
    # General algebraic records can have no associated scalar functional.
    known_fields = {r.get("field") for r in cert.get("flows", [])}
    for i, rec in enumerate(cert.get("algebraic", [])):
        if rec.get("field") in known_fields or len(rec.get("states", [])) not in (1, 2) or not rec.get("vector"):
            continue
        if len(rec["states"]) == 1:
            models.append(one_dimensional(rec, "algebraic", i))
            continue
        model = dict(common, id=f"algebraic-{i+1}", kind="polynomial", title=title+" · implicit field geometry", record=rec, record_paths=[f"algebraic/{i}"], states=rec["states"], vector_trees=[expression(x) for x in rec["vector"]], scalar_tree=None, levels=[])
        model["axes"] = {"phase": axis(100, 155, 755, 500, _range(display, rec["states"][0], [-2, 2]), _range(display, rec["states"][1], [-2, 2]), rec["states"][0], rec["states"][1], "phase")}
        models.append(model)
    singular_seen = set()
    for section in ("flows", "algebraic"):
        for i, rec in enumerate(cert.get(section, [])):
            singular = rec.get("singular", {})
            boundaries = []
            resultants = [elimination.get("resultant") for elimination in singular.get("elimination", [])]
            if singular.get("univariate_resultant") is not None:
                resultants.append(singular["univariate_resultant"])
            for source in resultants:
                if source is None:
                    continue
                names = {node.id for node in ast.walk(ast.parse(str(source), mode="eval")) if isinstance(node, ast.Name)}
                if names and names <= set(spec.get("parameters", [])):
                    boundaries.append(str(source))
            if not boundaries or canonical(boundaries) in singular_seen:
                continue
            singular_seen.add(canonical(boundaries))
            names = [p["name"] for p in parameters if any(p["name"] in {node.id for node in ast.walk(ast.parse(eq, mode="eval")) if isinstance(node, ast.Name)} for eq in boundaries)][:2]
            model = dict(common, id=f"singular-{len(singular_seen)}", kind="discriminant", title=title+" · parameter singularities", record=singular, record_paths=[f"{section}/{i}/singular"], parameter_names=names, boundary_text=boundaries, boundary_trees=[expression(eq) for eq in boundaries])
            pmap = {p["name"]: p for p in parameters}
            xr = [pmap[names[0]]["min"], pmap[names[0]]["max"]]
            if len(names) == 1:
                vals = [number(tree, dict(env_of(model), **{names[0]: x})) for tree in model["boundary_trees"] for x in samples(*xr, 240)]
                vals = [x for x in vals if math.isfinite(x)] or [0, 1]
                lo, hi = min(0, min(vals)), max(0, max(vals))
                span = max(1, hi-lo)
                yr = [lo-.08*span, hi+.08*span]
            else:
                yr = [pmap[names[1]]["min"], pmap[names[1]]["max"]]
            model["axes"] = {"parameter": axis(95, 155, 755, 535, xr, yr, names[0], names[1] if len(names) > 1 else "resultant value", "parameter")}
            models.append(model)
    if not models:
        models.append(dict(common, id="unsupported", kind="unsupported", title=title, axes={}, record_paths=[], reason="The certificate supplies no supported geometric record. No geometric conclusion is inferred from an empty result."))
    return models


def make_svg(model, slice_index=0):
    kind = model["kind"]
    if kind == "quadratic":
        return quadratic_svg(model)
    if kind == "parameter":
        return parameter_svg(model)
    if kind == "probability":
        return probability_svg(model, slice_index)
    if kind == "mechanical":
        return mechanical_svg(model)
    if kind == "basin":
        return basin_svg(model)
    if kind == "polynomial":
        return polynomial_svg(model)
    if kind == "univariate":
        return univariate_svg(model)
    if kind == "discriminant":
        return discriminant_svg(model)
    return unsupported_svg(model, model["reason"])


STYLE = r"""
:root{font-family:Inter,Segoe UI,DejaVu Sans,sans-serif;color:#172c43;background:#f2f5f8;font-synthesis:none}
*{box-sizing:border-box}body{margin:0}header{padding:36px 4vw 30px;background:#172c43;color:#fff;border-bottom:5px solid #63b8ad}
header .eyebrow{font-size:12px;letter-spacing:.16em;color:#b8d9e5;font-weight:700}h1{font-size:31px;line-height:1.15;letter-spacing:-.025em;margin:14px 0 16px;max-width:1200px}
header p{max-width:1100px;font-size:14px;line-height:1.65;margin:7px 0;color:#d0deea}.hash{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:11px;word-break:break-all}
nav{display:flex;gap:8px;flex-wrap:wrap;margin-top:23px}nav a{color:#e5f0f7;text-decoration:none;border:1px solid #5c7187;border-radius:6px;padding:7px 10px;font-size:12px}nav a:hover{background:#2a455e}
main{max-width:1800px;margin:0 auto;padding:28px 3vw 50px}.card{background:#fff;border:1px solid #dce5ed;border-radius:13px;margin-bottom:28px;overflow:hidden;box-shadow:0 4px 20px #172c4305}.card-head{padding:21px 25px 16px;display:flex;gap:20px;align-items:flex-start;justify-content:space-between}.card h2{font-size:21px;line-height:1.3;margin:0 0 5px}.card-head p{font-size:13px;line-height:1.55;margin:0;color:#64748a}.tag{font-size:10px;text-transform:uppercase;letter-spacing:.12em;font-weight:700;color:#087f7b;border:1px solid #abd0ca;border-radius:99px;padding:7px 10px;white-space:nowrap}
.controls{display:flex;gap:20px;flex-wrap:wrap;align-items:flex-end;padding:15px 25px;background:#f9fbfd;border-top:1px solid #e5ebf1;border-bottom:1px solid #e5ebf1}.controls label{display:flex;flex-direction:column;gap:6px;font-size:12px;color:#53647a;min-width:150px}.controls input[type=range]{width:190px;accent-color:#2367bc}.controls input[type=number]{width:125px}.controls input,.controls select{font:inherit;color:#172c43;border:1px solid #c5d2df;border-radius:5px;padding:7px;background:#fff}.controls select{max-width:350px}.controls output{font-variant-numeric:tabular-nums;color:#172c43}.controls .inline{display:flex;gap:7px;align-items:center}.controls .point-buttons{display:flex;gap:7px;flex-wrap:wrap}button{font:inherit;font-size:12px;border:1px solid #b7cad9;background:#fff;color:#172c43;padding:8px 11px;border-radius:5px;cursor:pointer}button:hover{background:#eaf2f8}button.active{background:#172c43;color:#fff}button.download{white-space:nowrap}.surface{line-height:0;background:#f2f5f8;overflow:auto}.surface svg{display:block;width:100%;min-width:760px;height:auto}.surface svg text{pointer-events:none}.surface svg .click-target{cursor:crosshair}.foot{padding:15px 25px;font-size:12px;color:#64748a;line-height:1.6}.foot strong{color:#172c43}details{border-top:1px solid #e5ebf1;padding:15px 25px}summary{cursor:pointer;font-size:13px;color:#2367bc;font-weight:600}pre{overflow:auto;white-space:pre-wrap;word-break:break-word;font-size:12px;line-height:1.55;background:#f4f7fa;border-radius:8px;padding:16px;max-height:520px}table{width:100%;border-collapse:collapse;margin:16px 0;font-size:12px}th,td{text-align:left;padding:10px;border-bottom:1px solid #dce5ed;vertical-align:top}th{color:#64748a;font-weight:600;background:#f8fafc}td.neg{color:#8050ad;font-weight:700}.source{background:#fff;border:1px solid #dce5ed;border-radius:10px;overflow:hidden}.legal{font-size:12px;color:#8050ad;padding:0 25px 12px;display:none}.legal.visible{display:block}footer{max-width:1500px;padding:0 3vw 40px;margin:auto;font-size:12px;color:#64748a;line-height:1.7}code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}a{color:#2367bc}
@media(max-width:750px){h1{font-size:25px}header{padding:25px 20px}.card-head{padding:18px;display:block}.tag{display:inline-block;margin-top:10px}.controls{padding:15px 18px;gap:15px}.card h2{font-size:18px}.controls label{min-width:130px}.controls input[type=range]{width:145px}.surface svg{min-width:850px}main{padding:18px 12px}}
"""


SCRIPT = r"""
(() => {
'use strict';
const models=JSON.parse(document.getElementById('q57-data').textContent);
const C={ink:'#172c43',blue:'#2367bc',teal:'#087f7b',purple:'#8050ad',orange:'#cc6932',gray:'#6a7a8d',grid:'#dce5ed'};
const X=s=>String(s).replace(/[&<>\"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const F=(x,d=4)=>!Number.isFinite(x)?'undefined':x===0?'0':Number(x.toPrecision(d)).toString();
const S=(lo,hi,n=360)=>Array.from({length:n+1},(_,i)=>lo+(hi-lo)*i/n);
function N(t,e){const op=t[0];if(op==='n')return +t[1];if(op==='v')return Object.hasOwn(e,t[1])?+e[t[1]]:NaN;const a=N(t[1],e);switch(op){case'neg':return-a;case'pos':return a;case'sqrt':return Math.sqrt(a);case'log':return Math.log(a);case'sin':return Math.sin(a);case'cos':return Math.cos(a);case'Abs':return Math.abs(a);case'xlogx':return a>0?a*Math.log(a):a===0?0:NaN;}const b=N(t[2],e);switch(op){case'+':return a+b;case'-':return a-b;case'*':return a*b;case'/':return a/b;case'^':return Math.pow(a,b);}return NaN;}
const P=(a,x,y)=>[a.x+(x-a.xr[0])/(a.xr[1]-a.xr[0])*a.w,a.y+a.h-(y-a.yr[0])/(a.yr[1]-a.yr[0])*a.h];
const T=(x,y,s,size=15,color=C.ink,anchor='start',weight=400)=>`<text x="${x}" y="${y}" font-size="${size}" fill="${color}" text-anchor="${anchor}" font-weight="${weight}">${X(s)}</text>`;
const L=(x,y,x2,y2,color=C.gray,width=1.5,dash='',extra='')=>`<line x1="${x}" y1="${y}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="${width}" ${dash?`stroke-dasharray="${dash}"`:''} ${extra}/>`;
const O=(x,y,r=5,fill=C.blue,stroke='#fff',width=2,extra='')=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${width}" ${extra}/>`;
const R=(x,y,w,h,fill,stroke='none',radius=0,extra='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}" stroke="${stroke}" rx="${radius}" ${extra}/>`;
function path(a,points,color=C.blue,width=2.5,dash=''){let d='',active=false;for(const p of points){if(!p||!p.every(Number.isFinite)){active=false;continue;}const [x,y]=P(a,...p);d+=`${active?'L':'M'}${x.toFixed(10)},${y.toFixed(10)} `;active=true;}return`<path d="${d}" fill="none" stroke="${color}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round" ${dash?`stroke-dasharray="${dash}"`:''}/>`;}
function axes(a){let s=R(a.x,a.y,a.w,a.h,'#fff');for(let i=0;i<=4;i++){const vx=a.xr[0]+(a.xr[1]-a.xr[0])*i/4,vy=a.yr[0]+(a.yr[1]-a.yr[0])*i/4,[px,py]=P(a,vx,vy);s+=L(px,a.y,px,a.y+a.h,C.grid,1)+L(a.x,py,a.x+a.w,py,C.grid,1)+T(px,a.y+a.h+25,F(vx,3),12,C.gray,'middle')+T(a.x-12,py+4,F(vy,3),12,C.gray,'end');}if(a.xr[0]<=0&&a.xr[1]>=0){const [px]=P(a,0,0);s+=L(px,a.y,px,a.y+a.h,'#a8b8c7',1.3);}if(a.yr[0]<=0&&a.yr[1]>=0){const [,py]=P(a,0,0);s+=L(a.x,py,a.x+a.w,py,'#a8b8c7',1.3);}return s+T(a.x+a.w/2,a.y+a.h+49,a.xlabel,14,C.ink,'middle')+T(a.x-15,a.y-14,a.ylabel,14,C.ink);}
const env=m=>Object.fromEntries(m.parameters.map(p=>[p.name,p.value]));
function put(card,key,markup){const g=card.querySelector(`[data-layer="${key}"]`);if(g)g.innerHTML=markup;}
function setAxis(card,key,a){const g=card.querySelector(`[data-axis="${key}"]`);if(g)g.innerHTML=axes(a);const clip=card.querySelector(`clipPath[id="clip-${card.id}-${key}"] rect`);if(clip){for(const[k,v]of Object.entries({x:a.x,y:a.y,width:a.w,height:a.h}))clip.setAttribute(k,v);}}
function ent(v){return-v.reduce((a,p)=>a+(p>0?p*Math.log2(p):0),0);}
function info(p,shape){const outcomes=[];for(let x=0;x<shape[0];x++)for(let y=0;y<shape[1];y++)for(let z=0;z<shape[2];z++)outcomes.push([x,y,z]);const subsets=[[0],[1],[2],[0,1],[0,2],[1,2],[0,1,2]],maps={},h={};for(const sub of subsets){const key=sub.join(''),slots={};p.forEach((v,i)=>{const k=sub.map(j=>outcomes[i][j]).join(',');slots[k]=(slots[k]||0)+v;});maps[key]=slots;h[key]=ent(Object.values(slots));}const mutual=h['0']+h['1']-h['01'],conditional=h['02']+h['12']-h['2']-h['012'];const q=outcomes.map(([x,y,z])=>maps['2'][z]>0?maps['02'][`${x},${z}`]*maps['12'][`${y},${z}`]/maps['2'][z]:0);return{mutual:Math.max(0,mutual),conditional:Math.max(0,conditional),interaction:mutual-conditional,q,hellinger:p.reduce((s,v,i)=>s+(Math.sqrt(Math.max(0,v))-Math.sqrt(Math.max(0,q[i])))**2,0)/Math.log(2),marginals:[0,1,2].map(k=>Object.values(maps[k]))};}
function simplex(a,uv){return P(a,(uv[0]||0)+.5*(uv[1]||0),uv.length>1?(uv[1]||0)*Math.sqrt(3)/2:Math.sqrt(3)/4);}
function probability(m,uv,idx){const sl=m.slices[idx],e=env(m);if(!sl)return m.witness_values?.[0]||m.coordinates.map(()=>1/m.coordinates.length);sl.parameters.forEach((k,i)=>e[k]=uv[i]||0);return sl.map_trees.map(t=>Math.max(0,N(t,e)));}
function quadRoots(trees,e){const c=trees.map(t=>N(t,e));while(c.length>1&&c[c.length-1]===0)c.pop();if(!c.every(Number.isFinite))return{roots:[],all:false};if(c.length===1)return{roots:[],all:c[0]===0};if(c.length===2)return{roots:[(-c[0]/c[1])||0],all:false};if(c.length!==3)return{roots:[],all:false};const[cc,b,a]=c,D=b*b-4*a*cc;if(D<0)return{roots:[],all:false};if(D===0)return{roots:[(-b/(2*a))||0],all:false};const q=-.5*(b+(b<0?-1:1)*Math.sqrt(D));return{roots:[q/a,cc/q].filter((x,i,v)=>v.indexOf(x)===i).sort((a,b)=>a-b),all:false};}
function updateQuadratic(card,m,state){
 const e=env(m);let lo=-1,hi=1,local={...e,m:1},coord='d';
 if(m.mode==='variance'){const[u,v]=m.weight_trees.map(t=>N(t,e));if(!(u>0&&v>0)){put(card,'geometry-conic','');put(card,'geometry-inputs','');return;}lo=-1/v;hi=1/u;local={...e,s:1};coord='r';}
 const qr=quadRoots(m.radicand_coefficients,local),er=quadRoots(m.equality_coefficients,local),qroots=qr.roots.filter(x=>lo<=x&&x<=hi),eroots=er.roots.filter(x=>lo<x&&x<hi&&N(m.ltree,{...local,[coord]:x})>=0);
 const qc=m.radicand_coefficients.map(t=>N(t,local));while(qc.length>1&&qc[qc.length-1]===0)qc.pop();const qvalue=x=>qc.length===3&&qr.roots.length===2?qc[2]*(x-qr.roots[0])*(x-qr.roots[1]):qc.length===3&&qr.roots.length===1?qc[2]*(x-qr.roots[0])**2:qc.length===2&&qr.roots.length?qc[1]*(x-qr.roots[0]):N(m.qtree,{...local,[coord]:x});const partition=[...new Set([lo,hi,...qroots])].sort((a,b)=>a-b),middles=partition.slice(1).map((r,i)=>(partition[i]+r)/2);const curve=[],target=[],xs=[...new Set([...S(lo,hi,480),...qroots,...eroots,...middles])].sort((a,b)=>a-b);
 for(const x of xs){const at={...local,[coord]:x},q=qvalue(x);curve.push(qroots.includes(x)?[x,0]:q>=0?[x,Math.sqrt(q)]:null);target.push([x,N(m.ltree,at)]);}
 const ymax=Math.max(1,...curve.filter(Boolean).map(p=>p[1]),...target.map(p=>p[1]).filter(Number.isFinite))*1.23,ymin=Math.min(0,...target.map(p=>p[1]).filter(Number.isFinite))*1.15;
 const a=m.axes.conic,b=m.axes.inputs;a.xr=[lo-(hi-lo)*.05,hi+(hi-lo)*.05];a.yr=[ymin,Math.max(ymax,1.25)];const sc=Math.min(705/(a.xr[1]-a.xr[0]),360/(a.yr[1]-a.yr[0]));a.w=(a.xr[1]-a.xr[0])*sc;a.h=(a.yr[1]-a.yr[0])*sc;a.x=90+(705-a.w)/2;a.y=150+(360-a.h)/2;
 const inputs=S(lo,hi).map(x=>m.pullback_trees.map(t=>N(t,{...local,[coord]:x}))),max=Math.max(...inputs[0],...inputs[inputs.length-1])*1.08;b.xr=[0,max];b.yr=[0,max];setAxis(card,'conic',a);setAxis(card,'inputs',b);
 let c=path(a,target,C.orange,2,'8 5')+path(a,curve,C.blue,3.6);
 for(const x of [lo,hi]){const q=N(m.qtree,{...local,[coord]:x});if(q>=0||qroots.includes(x))c+=O(...P(a,x,qroots.includes(x)?0:Math.sqrt(q)),6,'#fff',C.blue,2.5,'data-role="open endpoint"');}
 const x=lo+(hi-lo)*state.t,at={...local,[coord]:x},q=qvalue(x),h=q>=0?Math.sqrt(q):NaN,vals=m.pullback_trees.map(t=>N(t,at));
 if(Number.isFinite(h)){const[px,py]=P(a,x,h),[,ly]=P(a,x,N(m.ltree,at));c+=L(px,py,px,ly,C.teal,2.5)+O(px,py,7,C.teal);}
 for(const x of qroots)if(lo<x&&x<hi)c+=O(...P(a,x,0),4.5,C.blue,'#fff',1.5,'data-role="included radicand-zero"');
 if(er.all)c+=path(a,curve,C.purple,1.8,'3 5');
 for(const x of eroots)c+=O(...P(a,x,N(m.ltree,{...local,[coord]:x})),4.5,C.purple,'#fff',1.5,'data-role="equality"');
 put(card,'geometry-conic',c);let inp=path(b,[[0,0],[max,max]],'#a5c9cf',1.5,'5 5')+path(b,inputs,C.blue,3);for(const p of [inputs[0],inputs[inputs.length-1]])inp+=O(...P(b,...p),6,'#fff',C.blue,2);inp+=O(...P(b,...vals),7,C.teal);put(card,'geometry-inputs',inp);
 const pr=card.querySelector('[data-readout="parameters"]');if(pr)pr.textContent=m.parameters.map(p=>`${p.name} ≈ ${F(p.value)}`).join(', ');const readout=card.querySelector('[data-readout="selected"]');if(readout)readout.textContent=`Selected: ${m.record.variables[0]} ≈ ${F(vals[0])}; ${m.record.variables[1]} ≈ ${F(vals[1])}; ${m.record.height} ≈ ${F(h)}`;
}
function probabilityBase(card,m,state){const a=m.axes.simplex,b=m.axes.information,s=m.slices[state.slice];let base='';if(s){const dim=s.parameters.length;if(dim===2){const n=23;for(let i=0;i<n;i++)for(let j=0;j<n-i;j++){for(const flip of [false,true]){if(flip&&i+j>=n-1)continue;const uv=flip?[(i+2/3)/n,(j+2/3)/n]:[(i+1/3)/n,(j+1/3)/n],inter=info(probability(m,uv,state.slice),m.shape).interaction,color=inter>=0?'#d7ede6':'#e7ddf2',points=(flip?[[i+1,j],[i+1,j+1],[i,j+1]]:[[i,j],[i+1,j],[i,j+1]]).map(([u,v])=>simplex(a,[u/n,v/n]));base+=`<polygon points="${points.map(p=>p.join(',')).join(' ')}" fill="${color}" stroke="${color}" stroke-width=".3"/>`;}}const edge=[[0,0],[1,0],[0,1],[0,0]].map(uv=>simplex(a,uv));base+=`<path d="M${edge.map(p=>p.join(',')).join(' L')}" fill="none" stroke="${C.gray}" stroke-width="1.5"/>`;}else{const[x1,y1]=simplex(a,[0]),[x2,y2]=simplex(a,[1]);base+=L(x1,y1,x2,y2,C.blue,4);}const vertices=dim===2?[[0,0],[1,0],[0,1]]:[[0],[1]];vertices.forEach((uv,i)=>{const[px,py]=simplex(a,uv),name=s.vertices[i]||(i===0?'residual weight':s.parameters[i-1]);base+=O(px,py,5,'#fff',C.gray,1.5)+T(px,py+(i===2?-15:25),name,13,C.ink,'middle');});base+=T(84,495,'Green: I(X;Y) ≥ I(X;Y|Z)   ·   Violet: I(X;Y) < I(X;Y|Z)',12,C.gray);}put(card,'slice-base',base);let ib=path(b,[[0,0],[1.08,1.08]],C.ink,2,'6 5');if(s){for(const v of (s.parameters.length===1?[0]:S(0,1,10))){const pts=S(0,1-v,100).map(u=>{const f=info(probability(m,[u,v],state.slice),m.shape);return[f.mutual,f.conditional];});ib+=path(b,pts,'#a9b9cc',1);}if(s.parameters.length===2)for(const u of S(0,1,10)){const pts=S(0,1-u,100).map(v=>{const f=info(probability(m,[u,v],state.slice),m.shape);return[f.mutual,f.conditional];});ib+=path(b,pts,'#a9b9cc',1);}}m.witness_values.forEach((p,i)=>{const f=info(p,m.shape),[px,py]=P(b,f.mutual,f.conditional);ib+=O(px,py,5,'#fff',C.blue,2)+T(px+(f.mutual<.8?10:-10),py-10,m.witnesses[i].name,12,C.blue,f.mutual<.8?'start':'end');});put(card,'base-information',ib);}
function updateProbability(card,m,state){const sl=m.slices[state.slice],uv=state.uv;if(sl&&sl.parameters.length===1)uv[1]=0;const p=state.witness===null?probability(m,uv,state.slice):m.witness_values[state.witness],f=info(p,m.shape);put(card,'simplex-point',state.witness===null?O(...simplex(m.axes.simplex,sl?.parameters.length===1?[uv[0]]:uv),7,C.ink,'#fff',3):'');put(card,'information-point',O(...P(m.axes.information,f.mutual,f.conditional),8,C.ink,'#fff',3));let tiles='';p.forEach((prob,i)=>{const x=83+i*160,y=631,side=86*Math.sqrt(Math.max(0,prob)),qs=86*Math.sqrt(Math.max(0,f.q[i]));tiles+=R(x,y,96,96,'#f8fafc',C.grid,7)+R(x+48-side/2,y+48-side/2,side,side,'#b7d2f0')+R(x+48-qs/2,y+48-qs/2,qs,qs,'none',C.orange,0,'stroke-width="1.8"')+T(x+48,y+115,m.outcomes[i],13,C.gray,'middle')+T(x+48,y+138,`p ≈ ${F(prob)}`,13,C.ink,'middle');});put(card,'probabilities',tiles);let bars='';f.marginals.forEach((mar,k)=>{const x=92+k*430,y=823;bars+=T(x,y-13,`${m.axes_names[k]} marginal`,13,C.gray)+R(x,y,310,20,'#dae5ef','none',3)+R(x,y,310*mar[0],20,C.teal,'none',3)+T(x,y+44,mar.map((v,i)=>`${i}: ${F(v)}`).join('   |   '),13);});put(card,'marginals',bars);put(card,'readout',T(80,934,`I(X;Y) ≈ ${F(f.mutual)}    I(X;Y|Z) ≈ ${F(f.conditional)}    interaction ≈ ${F(f.interaction)} bits`,18,C.ink,'start',600)+T(80,967,`Conditional divergence lower bound: Σ(√p − √q)² / ln 2 ≈ ${F(f.hellinger)} bits`,15,C.teal));card.querySelectorAll('[data-probability-weight]').forEach((input,i)=>{input.value=uv[i];const out=input.parentElement.querySelector('output');if(out)out.textContent=F(uv[i]);input.parentElement.style.display=sl&&i<sl.parameters.length?'flex':'none';if(sl&&i<sl.parameters.length)input.parentElement.querySelector('span').textContent=sl.parameters[i];});card.querySelectorAll('[data-witness]').forEach(b=>b.classList.toggle('active',state.witness===+b.dataset.witness));}
function roots(fn,lo,hi){const xs=S(lo,hi,800),rs=[];let px=xs[0],py=fn(px);for(const x of xs.slice(1)){const y=fn(x);if(Number.isFinite(y)&&Number.isFinite(py)){if(py===0)rs.push(px);else if(y*py<0){let l=px,h=x,fl=py;for(let i=0;i<45;i++){const mid=(l+h)/2,fm=fn(mid);if(fm*fl<=0)h=mid;else{l=mid;fl=fm;}}rs.push((l+h)/2);}}px=x;py=y;}if(py===0)rs.push(px);return rs.filter((x,i)=>i===0||Math.abs(x-rs[i-1])>(hi-lo)*1e-5);}
function levelGeometry(m,e,E){const[lo,hi]=m.axes.phase.xr;if(m.biquadratic_trees){const[c4,c2,c0]=m.biquadratic_trees.map(t=>N(t,e)),constant=c0-E,D=c2*c2-4*c4*constant;if(![c4,c2,c0,E].every(Number.isFinite)||c4<=0||D<0)return{roots:[],intervals:[],biquadratic:true};let s0,s1;if(D===0)s0=s1=-c2/(2*c4);else{const aux=-.5*(c2+(c2<0?-1:1)*Math.sqrt(D));[s0,s1]=aux?[aux/c4,constant/aux].sort((a,b)=>a-b):[0,0];}const roots=[...new Set([s0,s1].filter(s=>s>=0).flatMap(s=>[-Math.sqrt(s),Math.sqrt(s)]))].sort((a,b)=>a-b).filter(x=>lo<=x&&x<=hi);let intervals=[];if(s1>=0){const outer=Math.sqrt(s1),inner=Math.sqrt(Math.max(s0,0));intervals=(inner>0?[[-outer,-inner],[inner,outer]]:[[-outer,outer]]).map(([l,r])=>[Math.max(l,lo),Math.min(r,hi)]).filter(([l,r])=>l<=r);}return{roots,intervals,biquadratic:true,squared_roots:[s0,s1],coefficient:c4};}const fun=q=>N(m.potential_tree,{...e,[m.q]:q})-E,rs=roots(fun,lo,hi);for(const t of m.critical_point_trees||[]){const q=N(t,e);if(lo<=q&&q<=hi&&fun(q)===0&&!rs.includes(q))rs.push(q);}rs.sort((a,b)=>a-b);const edges=[...new Set([lo,hi,...rs])].sort((a,b)=>a-b),intervals=[];for(let i=0;i<edges.length-1;i++)if(fun((edges[i]+edges[i+1])/2)<0)intervals.push([edges[i],edges[i+1]]);for(const q of rs)if(!intervals.some(([l,r])=>l<=q&&q<=r))intervals.push([q,q]);return{roots:rs,intervals,biquadratic:false};}
function energyPaths(a,pot,q,e,E,color=C.blue,width=2.6,dash='',level){if(!level)return'';const up=[],down=[];for(const[left,right]of level.intervals){for(const x of S(left,right,450)){let k;if(level.biquadratic&&level.squared_roots){const[s0,s1]=level.squared_roots;k=Math.max(0,2*level.coefficient*(s1-x*x)*(x*x-s0));}else k=2*(E-N(pot,{...e,[q]:x}));if(level.roots.includes(x))k=0;if(k>=0){const y=Math.sqrt(k);up.push([x,y]);down.push([x,-y]);}else{up.push(null);down.push(null);}}up.push(null);down.push(null);}return path(a,up,color,width,dash)+path(a,down,color,width,dash);}
function arrows(a,vec,states,e,nx=16,ny=10){let s='';for(const x of S(...a.xr,nx).slice(1,-1))for(const y of S(...a.yr,ny).slice(1,-1)){const env={...e,[states[0]]:x,[states[1]]:y};let sx=N(vec[0],env)*a.w/(a.xr[1]-a.xr[0]),sy=-N(vec[1],env)*a.h/(a.yr[1]-a.yr[0]),norm=Math.hypot(sx,sy);if(!Number.isFinite(norm)||norm<1e-9)continue;const[px,py]=P(a,x,y);sx=sx/norm*16;sy=sy/norm*16;s+=L(px-sx/2,py-sy/2,px+sx/2,py+sy/2,C.orange,1.1,'','marker-end="url(#arrow)" opacity=".66"');}return s;}
function equilibria(m,field,e){const list=m.equilibrium_trees?.[field]||[];return list.map(eq=>{const point=eq.point.map(t=>N(t,e)),det=N(eq.determinant,e),tr=N(eq.trace,e),disc=N(eq.discriminant,e);let kind='nonhyperbolic';if(det<0)kind='saddle';else if(det>0&&tr<0)kind=disc<0?'attracting spiral':'attracting node';else if(det>0&&tr>0)kind=disc<0?'repelling spiral':'repelling node';else if(det>0&&tr===0)kind=m.kind==='mechanical'?'center':'linear elliptic';return{point,kind,energy:N(eq.energy,e),valid:holds(eq.conditions||[],e)};}).filter(q=>q.valid&&q.point.every(Number.isFinite));}
function basinGeometry(m,field,a=m.axes.phase){const tube=m.basin_tube_trees?.[field],topo=m.topology_trees?.[field],e=env(m);if(!tube||!topo||!holds(m.parameter_constraints||[],e))return'';const E=N(topo.saddle_energy,e),level=levelGeometry(m,e,E);let out='';for(const[left,right]of level.intervals){for(const[l,r,color]of [[left,Math.min(0,right),'#b7d5ed'],[Math.max(0,left),right,'#b4dfd3']]){if(l>=r)continue;const up=S(l,r,160).map(q=>{let k;if(level.biquadratic&&level.squared_roots){const[s0,s1]=level.squared_roots;k=2*level.coefficient*(s1-q*q)*(q*q-s0);}else k=2*(E-N(m.potential_tree,{...e,[m.q]:q}));return[q,Math.sqrt(Math.max(k,0))];}),points=[...up,...up.slice().reverse().map(([q,p])=>[q,-p])].map(p=>P(a,...p));out+=`<path d="M${points.map(p=>p.join(',')).join(' L')} Z" fill="${color}" fill-opacity=".65" stroke="none" data-role="certified sublevel basin subset"/>`;}}const r2=N(tube.radius_squared,e),k=N(tube.stable_rate,e),c=N(tube.inner_rate,e);if(!(r2>0&&k>=c&&c>0))return out;const r=Math.sqrt(r2);for(const sign of[-1,1]){const ps=[[0,0],[sign*r,-sign*k*r],[sign*r,-sign*c*r]].map(p=>P(a,...p));out+=`<path d="M${ps.map(p=>p.join(',')).join(' L')} Z" fill="${C.purple}" fill-opacity=".32" stroke="${C.purple}" stroke-width="1.2" data-role="certified stable-branch enclosure"/>`;}return out+path(a,[[-r,k*r],[r,-k*r]],C.purple,1.5,'4 4');}
function topologyText(m,E,field){const t=m.topology_trees?.[field],e={...env(m),E};if(t)for(const st of t.strata)if(holds(st.condition_trees,e))return`${st.level_components} level components; ${st.regular_turns} regular turning points; ${st.equilibria} equilibria on the level`;return'See the exact level and turning equations.';}
function updateBasin(card,m,state){const e=env(m),a=m.axes.phase,field=m.basin_field_index,E=N(m.topology_trees[field].saddle_energy,e);let geo=basinGeometry(m,field,a)+energyPaths(a,m.potential_tree,m.q,e,E,C.gray,2,'7 5',levelGeometry(m,e,E))+arrows(a,m.vectors[field],m.states,e,19,17);for(const eq of equilibria(m,field,e))geo+=O(...P(a,...eq.point),6,eq.kind==='saddle'?C.purple:C.orange);put(card,'basin-phase',geo);}
function updateMechanical(card,m,state){
 const e=env(m),ca=m.axes.configuration,va=m.axes.potential,pa=m.axes.phase,pot=m.potential_tree,E=state.energy,eqs=equilibria(m,state.field,e),level=levelGeometry(m,e,E),rr=level.roots;let guides='',configs='',dots='';put(card,'basin',basinGeometry(m,state.field));
 for(const r of rr){const[px]=P(va,r,0);guides+=L(px,ca.y-7,px,pa.y+pa.h,'#b9cad9',1,'4 5');configs+=O(...P(ca,r,.5),5,C.blue)+T(px,ca.y+ca.h+26,F(r),12,C.blue,'middle');}
 const segments=level.intervals.flatMap(([l,r])=>[[l,.5],[r,.5],null]);configs+=path(ca,segments,C.blue,7);put(card,'guides',guides);put(card,'configuration',configs);put(card,'level',path(va,[[va.xr[0],E],[va.xr[1],E]],C.blue,2.2)+energyPaths(pa,pot,m.q,e,E,C.blue,3,'',level));put(card,'field',arrows(pa,m.vectors[state.field],m.states,e));
 for(const eq of eqs){const[px,py]=P(pa,...eq.point),color=eq.kind.includes('attracting')?C.orange:eq.kind==='saddle'?C.purple:C.teal;dots+=(eq.kind==='saddle'?`<path d="M${px},${py-6} L${px+6},${py} L${px},${py+6} L${px-6},${py} Z" fill="${color}" stroke="white" stroke-width="1.5"/>`:O(px,py,6,color))+T(px+10,py-12,eq.kind,12,color);}put(card,'equilibria',dots);
 let pbase=path(va,S(...va.xr,650).map(q=>[q,N(pot,{...e,[m.q]:q})]),C.ink,3),seps='',seen=[];for(const eq of equilibria(m,0,e)){pbase+=O(...P(va,eq.point[0],eq.energy),5,C.purple);if(!seen.includes(eq.energy)){seen.push(eq.energy);pbase+=path(va,[[va.xr[0],eq.energy],[va.xr[1],eq.energy]],C.purple,1.3,'5 5')+T(va.x+va.w-8,P(va,0,eq.energy)[1]-8,`critical E ≈ ${F(eq.energy)}`,12,C.purple,'end');}if(eq.kind==='saddle')seps+=energyPaths(pa,pot,m.q,e,eq.energy,C.purple,2.2,'7 5',levelGeometry(m,e,eq.energy));}put(card,'base-potential',pbase);put(card,'critical-level-phase',seps);const intervalText=level.intervals.map(([l,r])=>l===r?`{${F(l)}}`:`[${F(l)}, ${F(r)}]`).join(' ∪ ')||'empty';put(card,'intervals',T(80,991,`E ≈ ${F(E)}; displayed admissible q intervals (rounded endpoints): ${intervalText}`,14,C.blue));const record=m.records[state.field];put(card,'readout',T(80,1025,`Field: ${record.field}    dH/dt = ${record.lie}    divergence = ${record.divergence}`,16,C.ink,'start',600));put(card,'topology',T(80,1058,topologyText(m,E,state.field),13,C.ink));put(card,'basin-caption',T(80,1085,m.basin_tube_trees?.[state.field]?'Purple band encloses the local stable branches; pale fills are guaranteed low-energy basin subsets.':'Purple dashed: conservative critical energy. The damped stable boundary is shown only when its certified enclosure is available.',13,C.gray));const o=card.querySelector('[data-energy-value]');if(o)o.textContent=F(E,5);
}
function contour(a,fn,color,width=1.5,nx=52,ny=40){const xs=S(...a.xr,nx),ys=S(...a.yr,ny),vs=ys.map(y=>xs.map(x=>fn(x,y)));let out='';for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const v=[vs[j][i],vs[j][i+1],vs[j+1][i+1],vs[j+1][i]],p=[[xs[i],ys[j]],[xs[i+1],ys[j]],[xs[i+1],ys[j+1]],[xs[i],ys[j+1]]];if(!v.every(Number.isFinite))continue;const ps=[];for(let k=0;k<4;k++){const l=(k+1)%4;if((v[k]>=0)!==(v[l]>=0)){const t=v[k]/(v[k]-v[l]);ps.push([p[k][0]+t*(p[l][0]-p[k][0]),p[k][1]+t*(p[l][1]-p[k][1])]);}}for(let k=0;k<ps.length-1;k+=2)out+=path(a,ps.slice(k,k+2),color,width);}return out;}
function updatePolynomial(card,m,state){const e=env(m),a=m.axes.phase,at=(x,y)=>({...e,[m.states[0]]:x,[m.states[1]]:y});let geo='';m.vector_trees.forEach((t,i)=>geo+=contour(a,(x,y)=>N(t,at(x,y)),[C.teal,C.purple][i%2],2.7));if(m.scalar_tree)for(const E of m.levels)geo+=contour(a,(x,y)=>N(m.scalar_tree,at(x,y))-E,C.blue,1.1);geo+=arrows(a,m.vector_trees,m.states,e,19,14);for(const eq of equilibria(m,0,e)){const[px,py]=P(a,...eq.point);geo+=O(px,py,6,C.ink)+T(px+10,py-10,eq.kind,12,C.ink);}put(card,'geometry-phase',geo);}
function updateUnivariate(card,m,state){const e=env(m),name=m.states[0],fa=m.axes.derivative,ha=m.axes.scalar,vt=m.vector_trees[0],ht=m.scalar_tree;const fc=S(...fa.xr,650).map(x=>[x,N(vt,{...e,[name]:x})]),hc=ht?S(...ha.xr,650).map(x=>[x,N(ht,{...e,[name]:x})]):[];function range(points){const ys=points.map(p=>p[1]).filter(Number.isFinite),lo=Math.min(0,...ys),hi=Math.max(0,...ys),span=Math.max(hi-lo,1);return[lo-.1*span,hi+.1*span];}fa.yr=range(fc);ha.yr=range(hc);setAxis(card,'derivative',fa);setAxis(card,'scalar',ha);put(card,'geometry-derivative',path(fa,fc,C.teal,3));put(card,'geometry-scalar',path(ha,hc,C.blue,3));let marks='';for(const eq of m.equilibrium_trees?.[0]||[]){const x=N(eq.point[0],e),local={...e,[name]:x};if(!Number.isFinite(x)||!holds(eq.conditions,local))continue;const slope=N(eq.slope,e),[px,py]=P(fa,x,0),label=slope<0?'attracting':slope>0?'repelling':'nonhyperbolic';marks+=L(px,fa.y,px,ha.y+ha.h,C.grid,1,'4 4')+O(px,py,6,slope>0?C.orange:C.teal)+T(px+10,py-12,label,13);if(ht)marks+=O(...P(ha,x,N(ht,local)),6,C.blue);}put(card,'one-equilibria',marks);const x=fa.xr[0]+state.t*(fa.xr[1]-fa.xr[0]),local={...e,[name]:x},f=N(vt,local),h=ht?N(ht,local):NaN;let selected=O(...P(fa,x,f),7,C.ink,'#fff',3);if(ht)selected+=O(...P(ha,x,h),7,C.ink,'#fff',3);selected+=T(90,886,`${name} ≈ ${F(x)}; derivative ≈ ${F(f)}; scalar ≈ ${F(h)}`,14,C.ink);put(card,'one-selection',selected);}
function holds(cs,e){return cs.every(([op,l,r])=>{const a=N(l,e),b=N(r,e);if(!Number.isFinite(a)||!Number.isFinite(b))return false;return{'<':a<b,'<=':a<=b,'>':a>b,'>=':a>=b,'==':a===b,'!=':a!==b}[op];});}
function refresh(card,m,state){const legal=holds(m.parameter_constraints||[],env(m)),notice=card.querySelector('.legal');if(notice){notice.textContent='These display parameters are outside the supplied parameter domain. The certificate claims do not apply here.';notice.classList.toggle('visible',!legal);}put(card,'domain-warning',legal?'':T(46,95,'Outside the source parameter domain: certificate conclusions do not apply to these display values.',12,C.purple));const parameterReadout=card.querySelector('[data-readout="parameters"]');if(parameterReadout)parameterReadout.textContent='Display parameters: '+m.parameters.map(p=>`${p.name} ≈ ${F(p.value)}`).join(', ');if(m.kind==='parameter'){put(card,'parameter-point',O(...P(m.axes.parameter,...m.parameter_names.map(n=>env(m)[n])),7,C.ink,'#fff',3));}if(m.kind==='quadratic')updateQuadratic(card,m,state);if(m.kind==='probability')updateProbability(card,m,state);if(m.kind==='mechanical')updateMechanical(card,m,state);if(m.kind==='polynomial')updatePolynomial(card,m,state);if(m.kind==='basin')updateBasin(card,m,state);if(m.kind==='univariate')updateUnivariate(card,m,state);}
const cards=[];
for(const m of models){const card=document.getElementById(m.id);if(!card)continue;const state={t:.3,slice:0,uv:m.initial_slice_weights?.[0]?.slice()||[.4,0],witness:null,energy:m.energy,field:0};cards.push({card,m,state});card.querySelectorAll('[data-parameter]').forEach(input=>input.addEventListener('input',()=>{const v=Number(input.value);if(!Number.isFinite(v))return;const name=input.dataset.parameter;for(const other of cards){const p=other.m.parameters.find(p=>p.name===name);if(p)p.value=v;other.card.querySelectorAll('[data-parameter]').forEach(x=>{if(x.dataset.parameter===name)x.value=v;});refresh(other.card,other.m,other.state);}}));card.querySelector('[data-one-position]')?.addEventListener('input',ev=>{state.t=+ev.target.value;refresh(card,m,state);});card.querySelector('[data-conic-position]')?.addEventListener('input',ev=>{state.t=+ev.target.value;refresh(card,m,state);});card.querySelector('[data-conic-case]')?.addEventListener('change',ev=>{const cs=m.case_values[+ev.target.value];for(const [name,v]of Object.entries(cs)){for(const other of cards){const p=other.m.parameters.find(p=>p.name===name);if(p)p.value=v;other.card.querySelectorAll('[data-parameter]').forEach(x=>{if(x.dataset.parameter===name)x.value=v;});refresh(other.card,other.m,other.state);}}});card.querySelector('[data-slice]')?.addEventListener('change',ev=>{state.slice=+ev.target.value;state.witness=null;state.uv=m.initial_slice_weights[state.slice].slice();probabilityBase(card,m,state);refresh(card,m,state);});card.querySelectorAll('[data-probability-weight]').forEach((input,i)=>input.addEventListener('input',()=>{state.witness=null;state.uv[i]=+input.value;if(state.uv[0]+state.uv[1]>1)state.uv[1-i]=1-state.uv[i];refresh(card,m,state);}));card.querySelectorAll('[data-witness]').forEach(button=>button.addEventListener('click',()=>{state.witness=+button.dataset.witness;refresh(card,m,state);}));card.querySelector('[data-energy]')?.addEventListener('input',ev=>{state.energy=+ev.target.value;refresh(card,m,state);});card.querySelector('[data-field]')?.addEventListener('change',ev=>{state.field=+ev.target.value;refresh(card,m,state);});card.querySelectorAll('[data-energy-preset]').forEach(button=>button.addEventListener('click',()=>{state.energy=+button.dataset.energyPreset;const input=card.querySelector('[data-energy]');if(input)input.value=state.energy;refresh(card,m,state);}));card.querySelector('[data-download]')?.addEventListener('click',()=>{const svg=card.querySelector('svg');const meta=svg.querySelector('metadata');if(meta){const binding=JSON.parse(meta.textContent);binding.display_parameters=env(m);binding.selection={energy:state.energy,field:m.records?.[state.field]?.field,slice:m.slices?.[state.slice]?.name,affine_weights:state.uv,witness:state.witness===null?null:m.witnesses?.[state.witness]?.name,position:state.t};meta.textContent=JSON.stringify(binding);}const blob=new Blob([new XMLSerializer().serializeToString(svg)],{type:'image/svg+xml'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=m.id+'-current.svg';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});if(m.kind==='probability'){card.querySelector('svg')?.addEventListener('click',ev=>{const svg=ev.currentTarget,p=svg.createSVGPoint();p.x=ev.clientX;p.y=ev.clientY;const pt=p.matrixTransform(svg.getScreenCTM().inverse()),a=m.axes.simplex;if(pt.x<a.x-10||pt.x>a.x+a.w+10||pt.y<a.y-10||pt.y>a.y+a.h+10)return;const sl=m.slices[state.slice];if(!sl)return;let v=sl.parameters.length===2?(a.y+a.h-pt.y)/a.h:0,u=(pt.x-a.x)/a.w-.5*v;v=Math.max(0,Math.min(1,v));u=Math.max(0,Math.min(1-v,u));state.uv=[u,v];state.witness=null;refresh(card,m,state);});refresh(card,m,state);}}
window.Q57={models,states:cards.map(x=>x.state),refresh:()=>cards.forEach(x=>refresh(x.card,x.m,x.state)),evaluate:N,information:info,levelGeometry,quadRoots};
})();
"""


def _equilibrium_trees(rec, coordinates=None):
    out = []
    for eq in rec.get("equilibria", []):
        if len(eq.get("point", [])) not in (1, 2):
            continue
        point = eq["point"]
        if coordinates:
            point = [point[rec["states"].index(name)] for name in coordinates]
        out.append({"point": [expression(x) for x in point], "determinant": expression(eq.get("determinant", 0)), "trace": expression(eq.get("trace", 0)), "discriminant": expression(eq.get("discriminant", 0)), "energy": expression(eq.get("energy", 0)), "slope": expression(eq.get("jacobian", [[eq.get("trace", 0)]])[0][0]), "conditions": [c for source in eq.get("conditions", []) for c in comparison_trees(source)]})
    return out


def controls(model):
    out = []
    kind = model["kind"]
    if kind == "quadratic":
        if model.get("cases"):
            out += ['<label>Supplied parameter cases<select data-conic-case>']
            for i, case in enumerate(model["cases"]):
                label = ", ".join(f'{k} = {v}' for k, v in case.items())
                out += [f'<option value="{i}">{esc(label)}</option>']
            out += ['</select></label>']
        out += ['<label>Selected positive input<input type="range" data-conic-position min="0.001" max="0.999" step="0.001" value="0.3" aria-label="Position along positive input section"></label>']
    if kind in ("quadratic", "mechanical", "polynomial", "basin", "univariate"):
        for p in model["parameters"]:
            out += [f'<label>{esc(p["name"])} <span class="inline"><input type="number" data-parameter="{esc(p["name"])}" value="{p["value"]}" step="0.05" aria-label="{esc(p["name"])}"></span></label>']
    if kind == "univariate":
        out += ['<label>Selected state<input type="range" data-one-position min="0" max="1" step="0.001" value="0.3" aria-label="Selected state position"></label>']
    if kind == "probability":
        if model["slices"]:
            out += ['<label>Affine section<select data-slice>']
            for i, s in enumerate(model["slices"]):
                out += [f'<option value="{i}">{esc(s["name"])}</option>']
            out += ['</select></label>']
            for i in range(2):
                name = model["slices"][0]["parameters"][i] if i < len(model["slices"][0]["parameters"]) else "second weight"
                out += [f'<label><span>{esc(name)}</span><input type="range" data-probability-weight="{i}" min="0" max="1" step="0.001" value="{.4 if i == 0 else 0}" aria-label="Affine weight {i+1}"><output>0</output></label>']
        out += ['<div><div class="point-buttons">']
        for i, w in enumerate(model["witnesses"]):
            out += [f'<button type="button" data-witness="{i}">{esc(w["name"])}</button>']
        out += ['</div></div>']
    if kind == "mechanical":
        out += [f'<label>Energy E <output data-energy-value>{fmt(model["energy"])}</output><input type="range" data-energy min="{model["energy_range"][0]}" max="{model["energy_range"][1]}" step="0.001" value="{model["energy"]}" aria-label="Energy level"></label>', '<label>Vector field<select data-field>']
        for i, r in enumerate(model["records"]):
            out += [f'<option value="{i}">{esc(r["field"])}</option>']
        out += ['</select></label><div class="point-buttons">']
        seen = set()
        for rec in model["records"]:
            for critical in rec["mechanical"].get("critical_values", []):
                e = value(critical, env_of(model))
                if math.isfinite(e) and e not in seen:
                    out += [f'<button type="button" data-energy-preset="{e}">Critical E = {esc(critical)}</button>']
                    seen.add(e)
        out += ['</div>']
    out += ['<button type="button" class="download" data-download>Download current SVG</button>']
    return '<div class="controls">'+"".join(out)+"</div>"


def witness_table(model):
    rows = []
    for w in model["witnesses"]:
        interaction = value(w["interaction"], env_of(model))
        rows += ["<tr><td>"+esc(w["name"])+"</td><td>"+esc(w["mutual"])+"</td><td>"+esc(w["conditional"])+f'</td><td class="{"neg" if interaction < 0 else ""}">'+esc(w["interaction"])+"</td><td><code>"+esc(", ".join(str(x) for x in w["venn_atoms"]))+"</code></td></tr>"]
    return '<details open><summary>Exact witnesses and the nonnegative-region obstruction</summary><p class="foot">The seven signed solutions of the entropy incidence equations are listed as numbers. A negative value rules out nonnegative region measure for that witness; it is never drawn as an area.</p><table><thead><tr><th>Input point</th><th>I(X;Y)</th><th>I(X;Y | Z)</th><th>Interaction</th><th>Seven exact atom values, certificate order</th></tr></thead><tbody>'+"".join(rows)+"</tbody></table></details>"


def render(spec: dict, cert: dict, outdir: Path) -> list[str]:
    """Emit self-contained HTML, vector snapshots, and a precise binding index.

    Callers must run the independent checker before this display consumer.  A
    supplied certificate source hash is checked here to prevent stale bindings.
    """
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    if cert.get("spec_sha256") and cert["spec_sha256"] != digest(spec):
        raise ValueError("Certificate does not bind to the supplied specification")
    models = build_models(spec, cert)
    paths, entries, cards = [], [], []
    for model in models:
        if model["kind"] == "probability":
            model["witness_values"] = [[value(x, env_of(model)) for x in w["probabilities"]] for w in model["witnesses"]]
        if model["kind"] == "quadratic":
            model["case_values"] = [{k: value(v) for k, v in case.items()} for case in model.get("cases", [])]
        if model["kind"] in ("mechanical", "polynomial", "basin", "univariate"):
            model["equilibrium_trees"] = [_equilibrium_trees(r, model["states"]) for r in model.get("records", [model.get("record", {})])]
        svg = make_svg(model)
        filename = model["id"]+".svg"
        p = outdir/filename
        p.write_text(svg, encoding="utf-8")
        paths.append(str(p.resolve()))
        entries.append({"file": filename, "kind": model["kind"], "record_paths": model["record_paths"], "sha256": hashlib.sha256(svg.encode()).hexdigest()})
        extra_files = []
        if model["kind"] == "probability":
            for j in range(1, len(model["slices"])):
                fname = f'{model["id"]}-slice-{j+1}.svg'
                text_ = probability_svg(model, j)
                (outdir/fname).write_text(text_, encoding="utf-8")
                paths.append(str((outdir/fname).resolve()))
                extra_files.append(fname)
                entries.append({"file": fname, "kind": model["kind"], "slice": model["slices"][j]["name"], "record_paths": model["record_paths"], "sha256": hashlib.sha256(text_.encode()).hexdigest()})
        if model["kind"] == "quadratic":
            for j, case in enumerate(model.get("case_values", [])):
                duplicate = json.loads(json.dumps(model))
                for par in duplicate["parameters"]:
                    par["value"] = case.get(par["name"], par["value"])
                text_ = quadratic_svg(duplicate)
                fname = f'{model["id"]}-case-{j+1}.svg'
                (outdir/fname).write_text(text_, encoding="utf-8")
                paths.append(str((outdir/fname).resolve()))
                extra_files.append(fname)
                entries.append({"file": fname, "kind": model["kind"], "parameters": case, "record_paths": model["record_paths"], "sha256": hashlib.sha256(text_.encode()).hexdigest()})
        if model["kind"] == "mechanical":
            for j in range(1, len(model["records"])):
                # Retain the conservative critical levels while changing the
                # selected field. This is a geometric comparison, not a basin claim.
                text_ = mechanical_svg(model, j)
                fname = f'{model["id"]}-field-{j+1}.svg'
                (outdir/fname).write_text(text_, encoding="utf-8")
                paths.append(str((outdir/fname).resolve()))
                extra_files.append(fname)
                entries.append({"file": fname, "kind": model["kind"], "field": model["records"][j]["field"], "record_paths": model["record_paths"], "sha256": hashlib.sha256(text_.encode()).hexdigest()})
            for j, level in enumerate(model.get("supplied_levels", [])):
                duplicate = json.loads(json.dumps(model))
                duplicate["energy"] = level["value"]
                text_ = mechanical_svg(duplicate)
                fname = f'{model["id"]}-level-{j+1}.svg'
                (outdir/fname).write_text(text_, encoding="utf-8")
                paths.append(str((outdir/fname).resolve()))
                extra_files.append(fname)
                entries.append({"file": fname, "kind": model["kind"], "energy": level["exact"], "record_paths": model["record_paths"], "sha256": hashlib.sha256(text_.encode()).hexdigest()})
        record = model.get("record", model.get("records", {}))
        descriptions = {"quadratic": "Move the selected input, or select a supplied parameter case. The scaling section and the original input section stay linked.", "parameter": "The five exact coefficient boundaries organize real-domain, conic-degeneracy, and comparison regimes.", "probability": "Change affine weights or click the simplex section. Select an exact input point to inspect its probability squares and information coordinates.", "mechanical": "Move the energy level to align the permitted positions and both phase branches. Switch fields to inspect conservation versus dissipation.", "basin": "The stable manifold is enclosed by a certified band near the saddle. Separate sublevel regions guarantee attraction to the two minima.", "polynomial": "Nullclines, scalar contours, and Jacobian data are derived from the supplied field. Parameter edits alter the displayed vector geometry.", "univariate": "The state axis links the derivative graph, scalar graph, and exact equilibrium positions. Move the selected state or adjust display parameters.", "discriminant": "Exact elimination expressions define necessary singularity loci. Their original equations and side conditions remain inspectable.", "unsupported": "The source and certificate remain inspectable even when the display vocabulary has no matching geometric rule."}
        links = ' · '.join(f'<a href="{esc(f)}">{esc(f)}</a>' for f in [filename]+extra_files)
        cards += [f'<section class="card" id="{model["id"]}" data-model="{model["id"]}"><div class="card-head"><div><h2>{esc(model["title"])}</h2><p>{descriptions[model["kind"]]}</p></div><span class="tag">{esc(model["kind"])} · vector view</span></div>', controls(model), '<p class="legal"></p>', '<div class="surface">'+svg+'</div>', '<div class="foot"><strong>Static vector snapshots:</strong> '+links+'</div>']
        if model["kind"] == "probability":
            cards += [witness_table(model)]
        cards += ['<details><summary>Inspect exact certificate expressions and data binding</summary><pre>'+esc(json.dumps({"record_paths": model["record_paths"], "spec_sha256": model["spec_sha256"], "certificate_sha256": model["certificate_sha256"], "exact_record": record}, indent=2, ensure_ascii=False))+'</pre></details></section>']
    title = spec.get("name", "Continuous geometry")
    nav = "".join(f'<a href="#{m["id"]}">{esc(m["kind"].replace("_", " "))}</a>' for m in models)
    encoded = json.dumps(models, separators=(",", ":"), ensure_ascii=False).replace("<", "\\u003c").replace("&", "\\u0026")
    page = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+esc(title)+' · Continuous geometry</title><style>'+STYLE+'</style></head><body><header><div class="eyebrow">CONTINUOUS GEOMETRY · EQUATIONS TO LINKED VIEWS</div><h1>'+esc(title)+'</h1><p>Every view is bound to exact mathematical records. The independent checker establishes the symbolic claims; curves, arrow directions, shading, and decimal labels are floating display approximations.</p><p class="hash">Specification SHA-256 '+digest(spec)+'<br>Certificate SHA-256 '+digest(cert)+'</p><nav>'+nav+'</nav></header><main>'+"".join(cards)+'<section class="source"><details><summary>Inspect the complete raw specification</summary><pre>'+esc(json.dumps(spec, indent=2, ensure_ascii=False))+'</pre></details></section></main><footer>This page is self-contained and requires no network connection. The renderer does not infer a theorem from a sampled plot. Exact equality loci, exclusions, and limitations are those stated by the certificate and accompanying scope proof. SVG exports preserve vector geometry and source bindings.</footer><script id="q57-data" type="application/json">'+encoded+'</script><script>'+SCRIPT+'</script></body></html>'
    (outdir/"index.html").write_text(page, encoding="utf-8")
    paths.insert(0, str((outdir/"index.html").resolve()))
    index = {"schema": "cg-view-index/1", "spec_sha256": digest(spec), "certificate_sha256": digest(cert), "html": "index.html", "views": entries, "display_arithmetic": "floating approximation; no numerical sample establishes a proof claim", "scope": "quadratic sections; three-binary probability affine sections; planar mechanical and one- or two-dimensional polynomial fields"}
    (outdir/"view-index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    paths.append(str((outdir/"view-index.json").resolve()))
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("outdir", type=Path)
    args = parser.parse_args()
    paths = render(json.loads(args.spec.read_text()), json.loads(args.certificate.read_text()), args.outdir)
    print(json.dumps({"rendered": paths}, indent=2))


if __name__ == "__main__":
    main()

