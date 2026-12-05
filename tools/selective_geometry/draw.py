#!/usr/bin/env python3
"""Derive a planar distance reading from a rational quadratic law.

Python 3.10+, standard library only.  The source file specifies native points,
a quadratic displacement law, and physical resources.  It supplies no scale,
coordinate change, omission list, or layout.  Run `python3 synthesize.py --help`.
"""

from __future__ import annotations

import argparse
from fractions import Fraction as F
from html import escape
import itertools
import json
from math import isqrt
from pathlib import Path
from typing import Any


def fraction(value: Any) -> F:
    if isinstance(value, float):
        raise ValueError("Use integers or exact fraction strings, not JSON floats.")
    return F(value)


def fs(value: F) -> str:
    return str(value.numerator) if value.denominator == 1 else str(value)


def sqrt_bounds(value: F, digits: int = 18) -> tuple[F, F]:
    """Certified rational bounds, including an exact bound for rational roots."""
    if value < 0:
        raise ValueError("A real square root requires a nonnegative argument.")
    numerator_root = isqrt(value.numerator)
    denominator_root = isqrt(value.denominator)
    if (numerator_root * numerator_root == value.numerator
            and denominator_root * denominator_root == value.denominator):
        root = F(numerator_root, denominator_root)
        return root, root
    denominator = 10 ** digits
    floor_root = isqrt(value.numerator * denominator * denominator // value.denominator)
    return F(floor_root, denominator), F(floor_root + 1, denominator)


def interval_scale(value: F, interval: tuple[F, F]) -> tuple[F, F]:
    products = value * interval[0], value * interval[1]
    return min(products), max(products)


def quadratic(Q: list[list[F]], vector: tuple[F, F]) -> F:
    x, y = vector
    return Q[0][0] * x*x + 2 * Q[0][1] * x*y + Q[1][1] * y*y


def sign(value: F) -> int:
    return (value > 0) - (value < 0)


def difference(left: tuple[F, F], right: tuple[F, F]) -> tuple[F, F]:
    return right[0] - left[0], right[1] - left[1]


def load_source(path: Path) -> tuple[dict, list[list[F]], list[tuple[str, tuple[F, F]]], dict]:
    raw = json.loads(path.read_text())
    Q = [[fraction(x) for x in row] for row in raw["Q"]]
    if len(Q) != 2 or any(len(row) != 2 for row in Q):
        raise ValueError("This implementation requires a 2 by 2 matrix.")
    if Q[0][1] != Q[1][0]:
        raise ValueError("The input quadratic matrix must be symmetric.")
    points = [(str(p["id"]), tuple(fraction(x) for x in p["x"])) for p in raw["points"]]
    if len(points) < 2 or any(len(x) != 2 for _, x in points):
        raise ValueError("Supply at least two named planar points.")
    if len({name for name, _ in points}) != len(points):
        raise ValueError("Point names must be distinct.")
    resources = dict(width=540, height=360, padding=40, endpoint_error="1",
                     required_separation="12", scale_quantum="1")
    resources.update(raw.get("resources", {}))
    for key in ("width", "height", "padding"):
        resources[key] = int(resources[key])
    for key in ("endpoint_error", "required_separation", "scale_quantum"):
        resources[key] = fraction(resources[key])
    if resources["padding"] < 0 or not all(1 <= resources[key] <= 1000000 for key in ("width", "height")):
        raise ValueError("Use nonnegative margins and canvas dimensions between 1 and 1000000 pixels.")
    if resources["width"] <= 2*resources["padding"] or resources["height"] <= 2*resources["padding"]:
        raise ValueError("The drawing rectangle must be larger than its margins.")
    if resources["endpoint_error"] < 0 or resources["required_separation"] < 0 or resources["scale_quantum"] <= 0:
        raise ValueError("Invalid physical resources.")
    return raw, Q, points, resources


def classify(Q: list[list[F]]) -> dict:
    a, b, c = Q[0][0], Q[0][1], Q[1][1]
    determinant = a*c-b*b
    if a > 0 and determinant > 0:
        return {"kind": "positive_definite", "rank": 2, "determinant": fs(determinant),
                "native_similarity": b == 0 and a == c}
    if a >= 0 and c >= 0 and determinant >= 0:
        if a == 0 and c == 0:
            return {"kind": "positive_semidefinite", "rank": 0,
                    "kernel_basis": [["1", "0"], ["0", "1"]],
                    "needed_resource": "All states have zero cost distance; a named-state selector is needed."}
        kernel = (-b, a) if a != 0 else (F(1), F(0))
        return {"kind": "positive_semidefinite", "rank": 1,
                "kernel_basis": [[fs(x) for x in kernel]],
                "needed_resource": "One cost coordinate; distinct native states in a kernel coset need an additional selector."}
    candidates = [(F(1), F(0)), (F(0), F(1))]
    if a > 0:
        candidates.append((-b/a, F(1)))
    elif c > 0:
        candidates.append((F(1), -b/c))
    if a == 0 and b != 0:
        candidates.append((-(c+1)/(2*b), F(1)))
    for v in candidates:
        if quadratic(Q, v) < 0:
            return {"kind": "not_positive_semidefinite", "negative_witness": [fs(x) for x in v],
                    "witness_cost": fs(quadratic(Q, v)),
                    "needed_resource": "A signed reading, such as a difference of two squared lengths, is required."}
    raise AssertionError("The exact classification should always supply a negative witness.")


def fit_chart(points, a: F, t: F, d: F, resources: dict, mode: str) -> dict:
    root_a, root_d = sqrt_bounds(a), sqrt_bounds(d)
    intervals = []
    for name, (x, y) in points:
        intervals.append((name, interval_scale(x+t*y, root_a), interval_scale(y, root_d)))
    lower_x = min(x[0] for _, x, _ in intervals)
    upper_x = max(x[1] for _, x, _ in intervals)
    lower_y = min(y[0] for _, _, y in intervals)
    upper_y = max(y[1] for _, _, y in intervals)
    span_x, span_y = upper_x-lower_x, upper_y-lower_y
    available_x = resources["width"]-2*resources["padding"]
    available_y = resources["height"]-2*resources["padding"]
    bounds = []
    if span_x:
        bounds.append(F(available_x)/span_x)
    if span_y:
        bounds.append(F(available_y)/span_y)
    quantum = resources["scale_quantum"]
    if not bounds:
        scale = quantum
    else:
        limit = min(bounds)
        scale = (limit // quantum)*quantum
        if scale == 0:
            scale = limit
    center_x, center_y = (lower_x+upper_x)/2, (lower_y+upper_y)/2
    output = []
    for name, u, v in intervals:
        midpoint_u, midpoint_v = sum(u)/2, sum(v)/2
        px = F(resources["width"], 2)+scale*(midpoint_u-center_x)
        py = F(resources["height"], 2)-scale*(midpoint_v-center_y)
        output.append(dict(id=name, x=float(px), y=float(py), u=float(midpoint_u), v=float(midpoint_v)))
    return {"width": resources["width"], "height": resources["height"], "mode": mode,
            "scale": float(scale), "scale_exact": fs(scale), "points": output,
            "factor": {"a": fs(a), "t": fs(t), "d": fs(d)},
            "center": [float(center_x), float(center_y)],
            "coordinate_interval_width_at_most": float(max((max(u[1]-u[0], v[1]-v[0]) for _, u, v in intervals), default=F(0))),
            "coordinate_interval_width_at_most_exact": fs(max((max(u[1]-u[0], v[1]-v[0]) for _, u, v in intervals), default=F(0))),
            "bounds": {"u": [fs(lower_x), fs(upper_x)], "v": [fs(lower_y), fs(upper_y)]}}


def pair_records(Q, points, factor) -> list[dict]:
    a, t, d = factor
    records = []
    for (name1, p), (name2, r) in itertools.combinations(points, 2):
        dx, dy = difference(p, r)
        z1, z2 = dx+t*dy, dy
        cost = quadratic(Q, (dx, dy))
        native = dx*dx+dy*dy
        assert cost == a*z1*z1+d*z2*z2
        assert (z1-t*z2, z2) == (dx, dy)
        records.append({"pair": [name1, name2], "native_delta": [fs(dx), fs(dy)],
                        "unscaled_factor_delta": [fs(z1), fs(z2)], "cost": fs(cost),
                        "native_squared_length": fs(native)})
    return records


def physical_certificate(records: list[dict], chart: dict, resources: dict) -> dict:
    values = sorted({F(0)} | {F(p["cost"]) for p in records})
    positive = [v for v in values if v > 0]
    scale = F(chart["scale_exact"])
    eta = resources["endpoint_error"]
    # The public endpoint-error budget includes numerical drawing error.
    # Six-decimal SVG coordinates contribute less than 1e-5 pixel in norm.
    rendering_error = scale*F(chart["coordinate_interval_width_at_most_exact"]) + F(1, 100000)
    render_within_budget = rendering_error <= eta
    required_separation = resources["required_separation"]
    root_intervals = [sqrt_bounds(v) for v in values]
    gap_lower = min((right[0]-left[1] for left, right in zip(root_intervals, root_intervals[1:])), default=F(0))*scale
    gap_upper = min((right[1]-left[0] for left, right in zip(root_intervals, root_intervals[1:])), default=F(0))*scale
    minimum_separation = scale*sqrt_bounds(positive[0])[0] if positive else F(0)
    # Nonidentical names at the same native point cannot be separated by a metric chart.
    has_coincident_names = any(F(p["cost"]) == 0 for p in records)
    native_diameter_squared = max(F(p["native_squared_length"]) for p in records)
    diagonal_squared = F(resources["width"]**2+resources["height"]**2)
    faithful_scale_bound_squared = diagonal_squared/native_diameter_squared if native_diameter_squared else None
    minimum_native_squared = min((F(p["native_squared_length"]) for p in records if F(p["native_squared_length"]) > 0), default=F(0))
    faithful_smallest_separation_upper_squared = (faithful_scale_bound_squared*minimum_native_squared
                                                if faithful_scale_bound_squared is not None else None)
    strict_order_count = 0
    equality_or_order_count = 0
    total = 0
    threshold = gap_lower/2
    for left in records:
        for right in records:
            total += 1
            e1, e2 = F(left["cost"]), F(right["cost"])
            r1, r2 = sqrt_bounds(e1), sqrt_bounds(e2)
            margin = scale * (max(r1[0]-r2[1], r2[0]-r1[1]))
            if render_within_budget and e1 != e2 and margin > 4*eta:
                strict_order_count += 1
            if render_within_budget and gap_lower > 8*eta:
                equality_or_order_count += 1
    return {"width": resources["width"], "height": resources["height"],
            "endpoint_error": fs(eta), "required_observed_separation": fs(required_separation),
            "rendering_error_upper": fs(rendering_error),
            "rendering_within_endpoint_error_budget": render_within_budget,
            "energy_values": [fs(v) for v in values],
            "minimum_center_separation_lower": fs(minimum_separation),
            "centers_resolved": render_within_budget and not has_coincident_names and minimum_separation-2*eta >= required_separation,
            "minimum_unequal_length_gap_bounds": [fs(gap_lower), fs(gap_upper)],
            "minimum_unequal_length_gap_approx": float((gap_lower+gap_upper)/2),
            "all_strict_orders_robust": render_within_budget and gap_lower > 4*eta,
            "all_comparisons_including_equalities_robust_with_finite_catalogue": render_within_budget and gap_lower > 8*eta,
            "equality_threshold": fs(threshold) if render_within_budget and gap_lower > 8*eta else None,
            "guarantee_is_conditional_on_endpoint_error_and_exact_source": True,
            "native_diameter_squared": fs(native_diameter_squared),
            "any_faithful_similarity_scale_upper_squared": fs(faithful_scale_bound_squared) if faithful_scale_bound_squared is not None else None,
            "any_faithful_similarity_smallest_separation_upper_squared": fs(faithful_smallest_separation_upper_squared) if faithful_smallest_separation_upper_squared is not None else None,
            "pair_comparisons_checked": total,
            "strict_comparisons_with_margin_above_4eta": strict_order_count,
            "catalogue_comparisons_certified": equality_or_order_count,
            "fallback_when_uncertified": "Use the exact selected-segment certificate; do not infer equality from unresolved lengths."}


def gram_row(vector) -> tuple[F, F, F]:
    x, y = vector
    return x*x, 2*x*y, y*y


def rref(rows: list[tuple[F, F, F]]) -> list[list[F]]:
    rows = [list(row) for row in rows if any(row)]
    pivot = 0
    for col in range(3):
        selected = next((i for i in range(pivot, len(rows)) if rows[i][col]), None)
        if selected is None:
            continue
        rows[pivot], rows[selected] = rows[selected], rows[pivot]
        coefficient = rows[pivot][col]
        rows[pivot] = [x/coefficient for x in rows[pivot]]
        for i in range(len(rows)):
            if i != pivot and rows[i][col]:
                coefficient = rows[i][col]
                rows[i] = [x-coefficient*y for x, y in zip(rows[i], rows[pivot])]
        pivot += 1
        if pivot == len(rows):
            break
    return [row for row in rows if any(row)]


def equality_necessity(records: list[dict], Q) -> dict:
    rows = []
    witnesses = []
    for left, right in itertools.combinations(records, 2):
        if left["cost"] != right["cost"]:
            continue
        row1 = gram_row(tuple(F(x) for x in left["native_delta"]))
        row2 = gram_row(tuple(F(x) for x in right["native_delta"]))
        row = tuple(x-y for x, y in zip(row1, row2))
        if len(rref(rows+[row])) > len(rows):
            rows.append(row)
            witnesses.append({"segments": [left["pair"], right["pair"]], "equal_cost": left["cost"],
                              "gram_equation_coefficients": [fs(x) for x in row]})
    target = [Q[0][0], Q[0][1], Q[1][1]]
    assert all(sum(x*y for x, y in zip(row, target)) == 0 for row in rows)
    return {"rank_of_homogeneous_gram_equalities": len(rows),
            "energy_equalities_force_metric_up_to_scale": len(rows) == 2,
            "witnesses": witnesses,
            "scope": "Exact equality-as-length in the affine family, for this finite source."}


def make_svg(chart: dict, title: str) -> str:
    """The renderer only sees screen coordinates, axis names, and labels."""
    width, height = chart["width"], chart["height"]
    mode = chart["mode"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',
             f'<title>{escape(title)}</title>',
             '<rect width="100%" height="100%" fill="#ffffff"/>',
             f'<rect x="1" y="1" width="{width-2}" height="{height-2}" fill="none" stroke="#a9afb9"/>',
             '<style>text{font-family:Arial,sans-serif;fill:#172333;font-size:14px}</style>',
             f'<text x="16" y="24">{escape(title)}</text>']
    # Show an ordinary Cartesian grid only if its spacing is readable.
    scale = chart["scale"]
    center_u, center_v = chart["center"]
    if mode == "energy" and scale >= 24:
        us = [p["u"] for p in chart["points"]]
        vs = [p["v"] for p in chart["points"]]
        for u in range(int(min(us))-1, int(max(us))+2):
            px = width/2+scale*(u-center_u)
            if 36 <= px <= width-25:
                parts.append(f'<line x1="{px:.6f}" x2="{px:.6f}" y1="36" y2="{height-30}" stroke="#e2e6ed"/>')
                parts.append(f'<text x="{px:.6f}" y="{height-10}" text-anchor="middle">{u}</text>')
        for v in range(int(min(vs))-1, int(max(vs))+2):
            py = height/2-scale*(v-center_v)
            if 36 <= py <= height-30:
                parts.append(f'<line x1="36" x2="{width-25}" y1="{py:.6f}" y2="{py:.6f}" stroke="#e2e6ed"/>')
                parts.append(f'<text x="22" y="{py+5:.6f}" text-anchor="middle">{v}</text>')
    occupied = []
    for p in chart["points"]:
        x, y = p["x"], p["y"]
        parts.append(f'<circle cx="{x:.6f}" cy="{y:.6f}" r="4" fill="#243c73"/>')
        chosen = None
        for dx, dy in ((9,-8), (9,20), (-24,-8), (-24,20), (25,-25), (25,32), (-40,-25), (-40,32)):
            tx, ty = x+dx, y+dy
            box = (tx-2, ty-15, tx+max(14, 8*len(p["id"]))+2, ty+4)
            if box[0] < 6 or box[1] < 30 or box[2] > width-6 or box[3] > height-20:
                continue
            if all(box[2] < b[0] or b[2] < box[0] or box[3] < b[1] or b[3] < box[1] for b in occupied):
                chosen = tx, ty, box
                break
        if chosen is None:
            chosen = x+9, y-8, (x+7, y-23, x+30, y-4)
        tx, ty, box = chosen
        occupied.append(box)
        if abs(tx-x) > 12 or ty-y > 10:
            parts.append(f'<line x1="{x:.6f}" y1="{y:.6f}" x2="{tx:.6f}" y2="{ty-5:.6f}" stroke="#687283" stroke-width="0.7"/>')
        parts.append(f'<text x="{tx:.6f}" y="{ty:.6f}">{escape(p["id"])}</text>')
    parts.append('</svg>')
    return '\n'.join(parts)


def synthesize(path: Path, output: Path) -> dict:
    raw, Q, points, resources = load_source(path)
    status = classify(Q)
    output.mkdir(parents=True, exist_ok=True)
    result = {"id": raw.get("id", path.stem), "status": status}
    if status["kind"] != "positive_definite":
        result["status"]["implemented_action"] = "Emit this exact obstruction or required extra resource; no unsupported planar chart is drawn."
        (output/"certificate.json").write_text(json.dumps(result, indent=2)+'\n')
        return result
    a, b, c = Q[0][0], Q[0][1], Q[1][1]
    t, d = b/a, c-b*b/a
    assert a > 0 and d > 0
    assert [[a, a*t], [a*t, a*t*t+d]] == Q
    chart = fit_chart(points, a, t, d, resources, "energy")
    native = fit_chart(points, F(1), F(0), F(1), resources, "native")
    records = pair_records(Q, points, (a, t, d))
    result.update({"source": {"Q": [[fs(x) for x in row] for row in Q],
                               "points": [{"id": name, "x": [fs(x) for x in p]} for name, p in points]},
                   "chart": chart, "native": native,
                   "certificate": {"factor": {"a": fs(a), "t": fs(t), "d": fs(d),
                                              "identity": "q(dx,dy) = a*(dx+t*dy)^2 + d*dy^2"},
                                   "pairs": records,
                                   "physical": physical_certificate(records, chart, resources),
                                   "finite_necessity": equality_necessity(records, Q)}})
    encoded = json.dumps(result, indent=2)
    (output/"certificate.json").write_text(encoded+'\n')
    (output/"energy.svg").write_text(make_svg(chart, "Displacement cost: squared length is proportional to cost"))
    (output/"native.svg").write_text(make_svg(native, "Native Euclidean geometry: one common scale"))
    template = Path(__file__).with_name("viewer-template.html")
    if template.exists():
        text = template.read_text()
        if text.count("__GEOMETRY_DATA__") != 1:
            raise ValueError("The complete HTML template must have exactly one data insertion token.")
        # Escaping prevents labels from terminating the data script.
        data_text = json.dumps(result).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
        text = (text.replace("__WIDTH__", str(chart["width"]))
                    .replace("__HEIGHT__", str(chart["height"])))
        (output/"viewer.html").write_text(text.replace("__GEOMETRY_DATA__", data_text))
    return result


def selection(result: dict, names: list[str]) -> dict:
    if result["status"]["kind"] != "positive_definite":
        raise ValueError("A selected-segment readout requires a positive-definite chart.")
    points = {p["id"]: tuple(F(x) for x in p["x"]) for p in result["source"]["points"]}
    Q = [[F(x) for x in row] for row in result["source"]["Q"]]
    factor = result["chart"]["factor"]
    a, t, d = F(factor["a"]), F(factor["t"]), F(factor["d"])
    rows = []
    for left, right in (names[:2], names[2:]):
        dx, dy = difference(points[left], points[right])
        energy, native = quadratic(Q, (dx, dy)), dx*dx+dy*dy
        rows.append({"pair": [left, right], "native_delta": [fs(dx), fs(dy)],
                     "unscaled_factor_delta": [fs(dx+t*dy), fs(dy)],
                     "factor_weights": [fs(a), fs(d)], "cost": fs(energy),
                     "native_squared_length": fs(native)})
    E1, E2 = F(rows[0]["cost"]), F(rows[1]["cost"])
    N1, N2 = F(rows[0]["native_squared_length"]), F(rows[1]["native_squared_length"])
    s = F(result["chart"]["scale_exact"])
    e1, e2 = sqrt_bounds(E1), sqrt_bounds(E2)
    margin = s*max(e1[0]-e2[1], e2[0]-e1[1])
    eta = F(result["certificate"]["physical"]["endpoint_error"])
    return {"selected": rows, "cost_comparison": sign(E1-E2), "native_length_comparison": sign(N1-N2),
            "this_order_transfers": sign(E1-E2) == sign(N1-N2),
            "length_ratio_transfers": N1*E2 == N2*E1 if E1 and E2 else None,
            "strict_cost_comparison_has_geometric_margin": (
                result["certificate"]["physical"]["rendering_within_endpoint_error_budget"]
                and E1 != E2 and margin > 4*eta
            ),
            "strict_margin_lower_pixels": fs(margin) if E1 != E2 else "0",
            "exact_witness_verified": all(F(row["cost"]) == a*F(row["unscaled_factor_delta"][0])**2+d*F(row["unscaled_factor_delta"][1])**2 for row in rows)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--select", nargs=4, metavar=("P", "Q", "R", "S"), help="Compare displacements P→Q and R→S after synthesis.")
    args = parser.parse_args()
    result = synthesize(args.source, args.output)
    if args.select:
        selected = selection(result, args.select)
        (args.output/"selection.json").write_text(json.dumps(selected, indent=2)+'\n')
        print(json.dumps(selected, indent=2))
    else:
        print(json.dumps({"id": result["id"], "status": result["status"],
                          "physical": result.get("certificate", {}).get("physical", {})}, indent=2))


if __name__ == "__main__":
    main()
