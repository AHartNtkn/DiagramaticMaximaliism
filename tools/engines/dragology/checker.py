#!/usr/bin/env python3
"""Standalone, isolated exact checker. No producer or sibling imports.

This verifier reconstructs the certificate from input. Rectangle unions are
computed by elementary grid cells, reader bounds by closure of partition masks,
and all geometry by rational signs. Run with Python's -I isolation flag.
"""
import json
import sys
from fractions import Fraction as Q
from hashlib import sha256
from math import isqrt


INFINITY = "infinity"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value):
    require(type(value) in (int, str), "exact rational required")
    if type(value) is int:
        return Q(value)
    try:
        q = Q(value)
    except (ValueError, ZeroDivisionError):
        raise ValueError("invalid rational") from None
    require(str(q) == value, "rational must be canonical")
    return q


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def names(value, title, required=False):
    require(type(value) is list, title + " must be an array")
    require(all(type(x) is str and x for x in value), title + " must have nonempty string IDs")
    require(len(set(value)) == len(value), title + " has repeated IDs")
    require(not required or bool(value), title + " is empty")
    return value


def mapping(value, title):
    require(type(value) is dict, title + " must be a map")
    return value


def array(value, title):
    require(type(value) is list, title + " must be an array")
    return value


def point(value):
    require(type(value) is list and len(value) == 2, "two coordinates required")
    return (number(value[0]), number(value[1]))


def det(a, b, c):
    return a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1])


def decode_record(record):
    mapping(record, "record")
    require(not set(record) - {"x", "y", "w", "h", "text", "kind", "x2", "y2", "region"}, "unknown record field")
    require("x" in record and "y" in record, "anchor coordinates missing")
    result = {"x": number(record["x"]), "y": number(record["y"]),
              "w": number(record.get("w", 0)), "h": number(record.get("h", 0)),
              "text": record.get("text", ""), "kind": record.get("kind", "point")}
    require(result["kind"] in ("rect", "point", "text", "line"), "unknown visual kind")
    require(result["w"] >= 0 and result["h"] >= 0, "negative visual extent")
    require(type(result["text"]) is str, "non-string visual text")
    if result["kind"] == "line":
        require("x2" in record and "y2" in record, "line endpoint missing")
        result["x2"], result["y2"] = number(record["x2"]), number(record["y2"])
    else:
        require("x2" not in record and "y2" not in record, "non-line has line endpoint")
    if "region" in record:
        require(type(record["region"]) is str and bool(record["region"]), "bad region ID")
        result["region"] = record["region"]
    return result


def decode_geometry(raw):
    mapping(raw, "geometry")
    tag = raw.get("type")
    allowed = {"segment": {"type", "a", "b"}, "polygon": {"type", "vertices"},
               "circle": {"type", "center", "radius", "cover"}, "parabola": {"type"},
               "v": {"type"}, "parallel_lines": {"type", "gap"}}
    require(tag in allowed, "unsupported geometry")
    require(set(raw) <= allowed[tag], "extra geometry field")
    g = {"type": tag}
    if tag == "segment":
        g["a"], g["b"] = point(raw.get("a")), point(raw.get("b"))
        require(g["a"] != g["b"], "zero-length segment")
    if tag == "polygon":
        vs = [point(v) for v in array(raw.get("vertices"), "vertices")]
        require(len(vs) >= 3 and len(vs) == len(set(vs)), "not enough distinct polygon vertices")
        signed_area = Q(0)
        for i in range(len(vs)):
            a, b = vs[i], vs[(i + 1) % len(vs)]
            signed_area += a[0] * b[1] - b[0] * a[1]
            for p in vs:
                require(det(a, b, p) >= 0, "polygon is not counterclockwise convex")
        require(signed_area > 0, "polygon area is zero")
        g["vertices"] = vs
    if tag == "circle":
        g["center"], g["radius"], g["cover"] = point(raw.get("center")), number(raw.get("radius")), raw.get("cover", 1)
        require(g["radius"] > 0 and type(g["cover"]) is int and g["cover"] >= 1, "bad circle domain")
    if tag == "parallel_lines":
        g["gap"] = number(raw.get("gap"))
        require(g["gap"] > 0, "gap is not positive")
    return g


def decode_native(raw):
    mapping(raw, "native contract")
    require(set(raw) == {"type", "lines", "left", "right"} and raw["type"] == "boundary_matching", "native contract type or fields invalid")
    lines = names(raw["lines"], "native lines", True)
    left = [point(p) for p in array(raw["left"], "left boundary")]
    right = [point(p) for p in array(raw["right"], "right boundary")]
    for positions in (left, right):
        require(len(positions) == len(lines) and len(set(positions)) == len(lines), "native boundary cardinality or distinctness fails")
    return {"type": "boundary_matching", "lines": lines, "left": left, "right": right}


class Input:
    def __init__(self, raw):
        mapping(raw, "input")
        # Independently walk every JSON value, including opaque view/model
        # metadata. JavaScript Number cannot preserve larger integers or the
        # lexical distinction between 1 and 1.0; exact scalars use strings.
        pending = [raw]
        while pending:
            item = pending.pop()
            if item is None or type(item) in (str, bool):
                continue
            if type(item) is int:
                require(-9007199254740991 <= item <= 9007199254740991,
                        "JSON integer exceeds the exact browser range; use a string")
            elif type(item) is list:
                pending.extend(item)
            elif type(item) is dict:
                require(all(type(k) is str for k in item), "JSON keys must be strings")
                pending.extend(item.values())
            else:
                raise ValueError("only safe integer JSON numbers are portable; use exact strings")
        canonical(raw)
        require(type(raw.get("version")) is int and raw["version"] == 1, "unknown version")
        require(all(type(raw.get(k)) is str and bool(raw[k]) for k in ("id", "world")), "input ID/world missing")
        self.raw = raw
        self.kind = raw.get("kind")
        require(self.kind in ("finite", "continuous"), "unknown input kind")
        if self.kind == "continuous":
            cs = array(raw.get("candidates"), "candidates")
            require(all(type(c) is dict for c in cs), "bad candidate record")
            names([c.get("id") for c in cs], "candidate IDs", True)
            self.curves = [(c["id"], decode_geometry(c.get("geometry"))) for c in cs]
            self.queries = [point(p) for p in array(raw.get("queries", []), "queries")]
            return
        self.states = sorted(names(raw.get("states"), "states", True))
        self.handles = sorted(names(raw.get("handles"), "handles", True))
        require(raw.get("initial") in self.states, "initial state unknown")
        transitions = set()
        for e in array(raw.get("transitions"), "transitions"):
            mapping(e, "transition")
            require(set(e) == {"source", "handle", "target"}, "transition fields differ")
            require(e["source"] in self.states and e["target"] in self.states and e["handle"] in self.handles, "illegal transition ID")
            transitions.add((e["source"], e["handle"], e["target"]))
        self.edges = sorted(transitions)
        self.targets = {(s, h): sorted({t for a, b, t in self.edges if s == a and h == b}) for s in self.states for h in self.handles}
        layouts = array(raw.get("layouts"), "layouts")
        require(all(type(c) is dict for c in layouts), "bad layout")
        names([c.get("id") for c in layouts], "layout IDs", True)
        self.layouts, self.native_contracts = [], {}
        for layout in layouts:
            rr = mapping(layout.get("renders"), "renders")
            require(set(rr) == set(self.states), "state render table differs from states")
            nr = {}
            for s in self.states:
                records = mapping(rr[s], "visual records")
                require(all(type(k) is str and bool(k) for k in records), "bad record ID")
                nr[s] = {rid: decode_record(r) for rid, r in records.items()}
            for s, h, t in self.edges:
                require(h in nr[s] and h in nr[t], "handle absent at transition endpoint")
            self.layouts.append((layout["id"], nr))
            if "native_contract" in layout:
                self.native_contracts[layout["id"]] = decode_native(layout["native_contract"])
        laws = array(raw.get("law_pairs", []), "law pairs")
        require(all(type(p) is dict for p in laws), "bad law pair")
        names([p.get("id") for p in laws], "law IDs")
        require(all(p.get("left") in self.states and p.get("right") in self.states for p in laws), "law state unknown")
        views = array(raw.get("views", []), "views")
        require(all(type(p) is dict for p in views), "bad view")
        self.view_ids = names([p.get("id") for p in views], "view IDs")
        for v in views:
            require(set(mapping(v.get("values"), "values")) == set(self.states), "view table differs from states")
        for q in array(raw.get("lift_queries", []), "lift queries"):
            require(type(q) is dict and q.get("view") in self.view_ids and "value" in q, "bad lift query")
        squares = array(raw.get("squares", []), "squares")
        require(all(type(p) is dict for p in squares), "bad square")
        names([p.get("id") for p in squares], "square IDs")
        for sq in squares:
            require(all(sq.get(k) in self.states for k in ("source", "left", "right", "join")), "square state unknown")
            for side in ("left", "right"):
                require(sq.get(side + "_handle") in self.handles, "square handle unknown")
                names(sq.get(side + "_support"), "square support")
                region = array(sq.get(side + "_region"), "square region")
                require(len(region) == 4, "rectangle has wrong dimension")
                region = list(map(number, region))
                require(region[0] <= region[2] and region[1] <= region[3], "reversed rectangle")
        if raw.get("reader") is not None:
            rd = mapping(raw["reader"], "reader")
            require(set(mapping(rd.get("answers"), "answers")) == set(self.states), "answers differ from state table")
            for family in ("sequential", "spatial"):
                for call in array(rd.get(family, []), "calls"):
                    mapping(call, "call")
                    if family == "sequential":
                        require(set(call) == {"kind", "record"} and call["kind"] in ("x", "y", "text"), "invalid scalar call")
                        require(type(call["record"]) is str and bool(call["record"]), "bad scalar record")
                    else:
                        require(set(call) == {"kind", "records"} and call["kind"] in ("equal_x", "equal_y", "collinear", "any_crossing"), "invalid spatial call")
                        names(call["records"], "spatial records", True)


def xy(record):
    return record["x"], record["y"]


def norm2(a, b):
    dx, dy = a[0] - b[0], a[1] - b[1]
    return dx * dx + dy * dy


def extent(r):
    xs = [r["x"], r.get("x2", r["x"])]
    ys = [r["y"], r.get("y2", r["y"])]
    return (min(xs) - r["w"] / 2, min(ys) - r["h"] / 2, max(xs) + r["w"] / 2, max(ys) + r["h"] / 2)


def grid_area(rectangles):
    # An independent coordinate-compressed cell computation, with no sweep-line
    # interval merging and no dependence on producer intermediate quantities.
    xs = sorted({z for r in rectangles for z in (r[0], r[2])})
    ys = sorted({z for r in rectangles for z in (r[1], r[3])})
    total = Q(0)
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            u, v = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(r[0] < u < r[2] and r[1] < v < r[3] for r in rectangles):
                total += (xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j])
    return total


def difference(a, b):
    ids = sorted(set(a) | set(b))
    return [i for i in ids if i not in a or i not in b or a[i] != b[i]]


def nearest_target(renders, targets, h, u):
    best, tied = None, []
    for t in sorted(targets):
        d = norm2(u, xy(renders[t][h]))
        if best is None or d < best:
            best, tied = d, [t]
        elif d == best:
            tied.append(t)
    return tied, best


def pointer_result(inp, name, source, h, u):
    require(inp.kind == "finite", "pointer needs finite input")
    require((source, h) in inp.targets, "unknown context")
    candidates = inp.targets[source, h]
    require(bool(candidates), "context has no legal targets")
    renders = dict(inp.layouts).get(name)
    require(renders is not None, "layout unknown")
    tied, best = nearest_target(renders, candidates, h, u)
    return {"legal_targets": candidates, "nearest": tied, "winner": tied[0], "distance2": str(best),
            "anchors": {t: [str(renders[t][h]["x"]), str(renders[t][h]["y"])] for t in candidates}}


def finite_reader(inp, renders):
    raw = inp.raw.get("reader")
    if raw is None:
        return {"sequential_depth": None, "parallel_depth": None, "calls": []}
    call_reports, scalar, all_calls = [], [], []
    for family in ("sequential", "spatial"):
        for call in raw.get(family, []):
            ids = [call["record"]] if family == "sequential" else call["records"]
            outputs, reason = {}, None
            for s in inp.states:
                table = renders[s]
                if not all(i in table for i in ids):
                    reason = "missing record"
                    break
                tag = call["kind"]
                if family == "sequential":
                    value = table[ids[0]][tag]
                    if type(value) is Q:
                        value = str(value)
                elif tag.startswith("equal_"):
                    coords = [table[i][tag[-1]] for i in ids]
                    value = all(c == coords[0] for c in coords)
                elif tag == "collinear":
                    pts = [xy(table[i]) for i in ids]
                    value = True
                    for i in range(len(pts)):
                        for j in range(i + 1, len(pts)):
                            for k in range(j + 1, len(pts)):
                                if det(pts[i], pts[j], pts[k]) != 0:
                                    value = False
                else:
                    if any(table[i]["kind"] != "line" for i in ids):
                        reason = "non-line record"
                        break
                    value = False
                    for i in range(len(ids)):
                        for j in range(i + 1, len(ids)):
                            p, q = table[ids[i]], table[ids[j]]
                            a, b = xy(p), (p["x2"], p["y2"])
                            c, d = xy(q), (q["x2"], q["y2"])
                            signs = [det(a, b, c), det(a, b, d), det(c, d, a), det(c, d, b)]
                            if signs[0] * signs[1] < 0 and signs[2] * signs[3] < 0:
                                value = True
                outputs[s] = value
            record = {"family": family, "call": call, "available": reason is None}
            if reason:
                record["reason"] = reason
            else:
                record["values"] = outputs
                signature = [canonical(outputs[s]) for s in inp.states]
                all_calls.append(signature)
                if family == "sequential":
                    scalar.append(signature)
            call_reports.append(record)
    answer_ids = [canonical(raw["answers"][s]) for s in inp.states]

    def optimal(signatures):
        # Each query is a partition mask family. The closure under intersection
        # is the exact reachable knowledge-state family, ordered by cardinality.
        partitions = []
        for sig in signatures:
            masks = {}
            for i, val in enumerate(sig):
                masks[val] = masks.get(val, 0) | (1 << i)
            partitions.append(list(masks.values()))
        full = (1 << len(inp.states)) - 1
        seen, todo = {full}, [full]
        while todo:
            parent = todo.pop()
            for parts in partitions:
                for p in parts:
                    child = parent & p
                    if child and child not in seen:
                        seen.add(child)
                        todo.append(child)
        depth = {}
        for mask in sorted(seen, key=lambda m: (m.bit_count(), m)):
            answers = {answer_ids[i] for i in range(len(inp.states)) if mask >> i & 1}
            if len(answers) <= 1:
                depth[mask] = 0
                continue
            best = None
            for parts in partitions:
                children = [mask & p for p in parts if mask & p]
                if len(children) == 1:
                    continue
                values = [depth[c] for c in children]
                if all(v is not None for v in values):
                    candidate = max(values) + 1
                    if best is None or candidate < best:
                        best = candidate
            depth[mask] = best
        return INFINITY if depth[full] is None else depth[full]
    return {"sequential_depth": optimal(scalar), "parallel_depth": optimal(all_calls), "calls": call_reports}


def finite_views(inp):
    records = []
    for view in inp.raw.get("views", []):
        distinct = sorted({canonical(view["values"][s]) for s in inp.states})
        fibres = [{"value": json.loads(v), "states": [s for s in inp.states if canonical(view["values"][s]) == v]} for v in distinct]
        queries = []
        for q in inp.raw.get("lift_queries", []):
            if q["view"] == view["id"]:
                lifts = [s for s in inp.states if canonical(view["values"][s]) == canonical(q["value"])]
                queries.append({"value": q["value"], "lifts": lifts, "count": len(lifts)})
        records.append({"id": view["id"], "fibres": fibres, "queries": queries})
    return records


def finite_squares(inp, renders):
    certificates = []
    for sq in inp.raw.get("squares", []):
        support = {k: set(sq[k + "_support"]) for k in ("left", "right")}
        region = {k: tuple(number(v) for v in sq[k + "_region"]) for k in ("left", "right")}
        sr = not (support["left"] & support["right"])
        a, b = region["left"], region["right"]
        rr = max(a[0], b[0]) > min(a[2], b[2]) or max(a[1], b[1]) > min(a[3], b[3])
        edge_records = []
        for side, other in (("left", "right"), ("right", "left")):
            for s, t in ((sq["source"], sq[side]), (sq[other], sq["join"])):
                h = sq[side + "_handle"]
                changed = difference(renders[s], renders[t])
                sweep_good = True
                for rid in sorted(support[side] | {h}):
                    for state in (s, t):
                        if rid in renders[state]:
                            bound = extent(renders[state][rid])
                            for axis in (0, 1):
                                if bound[axis] < region[side][axis] or bound[axis + 2] > region[side][axis + 2]:
                                    sweep_good = False
                edge_records.append({"side": side, "source": s, "handle": h, "target": t,
                                     "edge_exists": (s, h, t) in inp.edges, "changed": changed,
                                     "complement_fixed": not (set(changed) - support[side]), "sweep_in_region": sweep_good})
        certified = sr and rr and all(r["edge_exists"] and r["complement_fixed"] and r["sweep_in_region"] for r in edge_records)
        certificates.append({"id": sq["id"], "support_disjoint": sr, "regions_disjoint": rr, "edges": edge_records, "certified": certified})
    return certificates


def finite_native(inp, name, renders):
    descriptor = inp.native_contracts.get(name)
    if descriptor is None:
        return {"contract": None, "status": "absent", "laws": [], "profile": None, "states": []}
    state_reports = []
    for s in inp.states:
        rs = renders[s]
        failure, permutation = None, None
        if not all(line in rs for line in descriptor["lines"]):
            failure = "missing line record"
        elif not all(rs[line]["kind"] == "line" for line in descriptor["lines"]):
            failure = "non-line record"
        else:
            selected = [rs[line] for line in descriptor["lines"]]
            starts = [(r["x"], r["y"]) for r in selected]
            finishes = [(r["x2"], r["y2"]) for r in selected]
            if sorted(starts) != sorted(descriptor["left"]):
                failure = "left endpoints are not a bijection"
            elif sorted(finishes) != sorted(descriptor["right"]):
                failure = "right endpoints are not a bijection"
            else:
                permutation = []
                for boundary in descriptor["left"]:
                    index = starts.index(boundary)
                    permutation.append(descriptor["right"].index(finishes[index]))
        state_reports.append({"state": s, "applicable": failure is None, "bijection": permutation, "reason": failure})
    valid = not any(r["reason"] is not None for r in state_reports)
    return {"contract": exact_json(descriptor), "status": "verified" if valid else "failed",
            "laws": ["associativity", "left_unit", "right_unit", "inverse"] if valid else [],
            "profile": {"substrate": "selected_line_records", "equivalence": "labelled_endpoint_bijection",
                        "composition": "boundary_gluing_and_path_tracing", "unit": "identity_matching",
                        "inverse": "boundary_reversal", "scope": "ambient_perfect_matchings"}, "states": state_reports}


def finite_report(inp, name, renders):
    contexts, all_aliases, distances = [], [], []
    for s in inp.states:
        for h in inp.handles:
            ts = inp.targets[s, h]
            coordinates = {t: xy(renders[t][h]) for t in ts}
            pairs, aliased, ds = [], [], []
            for i in range(len(ts)):
                for j in range(i + 1, len(ts)):
                    left, right = ts[i], ts[j]
                    ax, ay = coordinates[left]
                    bx, by = coordinates[right]
                    d = (bx - ax) ** 2 + (by - ay) ** 2
                    ds.append(d)
                    pairs.append({"left": left, "right": right, "normal": [str(2 * bx - 2 * ax), str(2 * by - 2 * ay)],
                                  "offset": str(bx * bx + by * by - ax * ax - ay * ay), "distance2": str(d)})
                    if (ax, ay) == (bx, by):
                        pair = {"left": left, "right": right, "anchor": [str(ax), str(ay)]}
                        aliased.append(pair)
                        all_aliases.append({"source": s, "handle": h, **pair})
            delta = min(ds) if ds else None
            if ds:
                distances.append(delta)
            seen, reachable = set(), []
            for t in ts:
                if coordinates[t] not in seen:
                    reachable.append(t)
                    seen.add(coordinates[t])
            contexts.append({"source": s, "handle": h, "targets": ts,
                             "anchors": {t: [str(z) for z in coordinates[t]] for t in ts},
                             "delta2": str(delta) if delta is not None else INFINITY,
                             "margin2": str(delta / 4) if delta is not None else INFINITY,
                             "separated": len(aliased) == 0, "reachable_targets": reachable, "aliases": aliased, "boundaries": pairs})
    delta = min(distances) if distances else None
    reversals, edit_reports = [], []
    for s, h, t in inp.edges:
        choices, best = nearest_target(renders, inp.targets[t, h], h, xy(renders[s][h]))
        has_reverse = (t, h, s) in inp.edges
        reversals.append({"source": s, "handle": h, "target": t, "reverse_edge": has_reverse,
                          "return_nearest": choices, "winner": choices[0] if choices else None,
                          "strict_return": has_reverse and len(choices) == 1 and choices[0] == s})
        changed = difference(renders[s], renders[t])
        rects = []
        for rid in changed:
            for state in (s, t):
                if rid in renders[state]:
                    rects.append(extent(renders[state][rid]))
        edit_reports.append({"source": s, "handle": h, "target": t, "changed": changed, "changed_count": len(changed),
                             "repaint_rectangles": [[str(x) for x in r] for r in rects], "repaint_area": str(grid_area(rects))})
    laws = [{"id": p["id"], "left": p["left"], "right": p["right"],
             "equal_render": renders[p["left"]] == renders[p["right"]]} for p in inp.raw.get("law_pairs", [])]
    reader = finite_reader(inp, renders)
    native = finite_native(inp, name, renders)
    objectives = {"separated_contexts": len([c for c in contexts if c["targets"] and c["separated"]]),
                  "delta2": str(delta) if delta is not None else INFINITY,
                  "worst_repaint_area": str(max([number(e["repaint_area"]) for e in edit_reports] or [Q(0)])),
                  "worst_changed_records": max([e["changed_count"] for e in edit_reports] or [0]),
                  "absorbed_equations": len([p for p in laws if p["equal_render"]]),
                  "observed_laws": sorted([p["id"] for p in laws if p["equal_render"]]),
                  "ambient_laws": len(native["laws"]),
                  "ambient_law_ids": sorted(["boundary_matching:" + law for law in native["laws"]]),
                  "parallel_depth": reader["parallel_depth"]}
    return {"id": name, "contexts": contexts, "delta2": str(delta) if delta is not None else INFINITY,
            "margin2": str(delta / 4) if delta is not None else INFINITY,
            "aliases": all_aliases, "reversal": reversals, "edits": edit_reports, "squares": finite_squares(inp, renders),
            "views": finite_views(inp), "reader": reader, "laws": laws, "native": native, "objectives": objectives}


def radical(a, b, c):
    a, b, c = Q(a), Q(b), Q(c)
    n, d = isqrt(c.numerator), isqrt(c.denominator)
    if b == 0:
        return str(a)
    if n ** 2 == c.numerator and d ** 2 == c.denominator:
        return str(a + b * Q(n, d))
    return {"rational": str(a), "coefficient": str(b), "radicand": str(c)}


def closest_on_segment(u, start, end):
    length2 = norm2(start, end)
    projection = ((u[0] - start[0]) * (end[0] - start[0]) + (u[1] - start[1]) * (end[1] - start[1])) / length2
    if projection < 0:
        projection = Q(0)
    if projection > 1:
        projection = Q(1)
    return ((1 - projection) * start[0] + projection * end[0], (1 - projection) * start[1] + projection * end[1]), projection


def isolate_parameter(x, y):
    sign = -1 if x < 0 else 1
    absolute = x * sign
    coefficient = 1 - 2 * y
    def evaluate(z):
        return z * (2 * z * z + coefficient) - absolute
    upper = Q(1)
    while evaluate(upper) <= 0:
        if evaluate(upper) == 0:
            return str(upper * sign)
        upper += upper
    lower = Q(0)
    for iteration in range(48):
        middle = (upper + lower) / 2
        value = evaluate(middle)
        if not value:
            return str(sign * middle)
        lower, upper = (middle, upper) if value < 0 else (lower, middle)
    interval = [lower, upper] if sign == 1 else [-upper, -lower]
    return {"polynomial": [str(-x), str(coefficient), "0", "2"], "interval": [str(t) for t in interval]}


def continuous_project(name, geometry, u):
    tag, x, y = geometry["type"], u[0], u[1]
    report = {"candidate": name, "type": tag, "pointer": [str(x), str(y)], "parameter_fibre": geometry.get("cover", 1)}
    def entry(p, parameter=None):
        value = {"point": [str(p[0]), str(p[1])], "distance2": str(norm2(p, u))}
        if parameter is not None:
            value["parameter"] = str(parameter)
        return value
    if tag == "segment":
        p, t = closest_on_segment(u, geometry["a"], geometry["b"])
        nearest = [entry(p, t)]
    elif tag == "polygon":
        vertices = geometry["vertices"]
        outside = any(det(vertices[i], vertices[(i + 1) % len(vertices)], u) < 0 for i in range(len(vertices)))
        p = u
        if outside:
            ps = [closest_on_segment(u, vertices[i], vertices[(i + 1) % len(vertices)])[0] for i in range(len(vertices))]
            p = sorted(ps, key=lambda q: (norm2(q, u), q))[0]
        nearest = [entry(p)]
    elif tag == "circle":
        cx, cy = geometry["center"]
        r = geometry["radius"]
        dx, dy = x - cx, y - cy
        d = dx * dx + dy * dy
        if d == 0:
            report.update(nearest="entire_circle", multiplicity=INFINITY, distance2=str(r * r))
            return report
        nearest = [{"point": [radical(cx, r * dx / d, d), radical(cy, r * dy / d, d)],
                    "distance2": radical(d + r * r, -r - r, d)}]
    elif tag == "parabola":
        if x == 0 and 2 * y <= 1:
            nearest = [entry((Q(0), Q(0)), 0)]
        elif x == 0:
            a = y - Q(1, 2)
            nearest = [{"parameter": radical(0, sign, a), "point": [radical(0, sign, a), str(a)], "distance2": str(a + Q(1, 4))} for sign in (-1, 1)]
        else:
            parameter = isolate_parameter(x, y)
            if type(parameter) is str:
                t = number(parameter)
                nearest = [entry((t, t ** 2), t)]
            else:
                nearest = [{"parameter": parameter, "point": ["t", "t^2"],
                            "distance2": {"polynomial": [str(x ** 2 + y ** 2), str(Q(-3, 2) * x), str((1 - 2 * y) / 2)], "variable": "t"}}]
    elif tag == "v":
        px, py = max(Q(0), x), max(Q(0), y)
        ps = sorted({(px, Q(0)), (Q(0), py)})
        distances = [norm2(p, u) for p in ps]
        nearest = [entry(p) for p, d in zip(ps, distances) if d == min(distances)]
    else:
        half = geometry["gap"] / 2
        candidates = [(x, -half), (x, half)]
        ds = [(y + half) ** 2, (y - half) ** 2]
        nearest = [entry(p) for p, d in zip(candidates, ds) if d == min(ds)]
    report["nearest"], report["multiplicity"] = nearest, len(nearest)
    return report


def exact_json(value):
    if type(value) is Q:
        return str(value)
    if type(value) in (list, tuple):
        return [exact_json(x) for x in value]
    if type(value) is dict:
        return {k: exact_json(v) for k, v in value.items()}
    return value


def continuous_report(inp, name, g):
    tag = g["type"]
    if tag == "circle":
        radius = g["radius"]
        medial = {"kind": "point", "point": [str(v) for v in g["center"]]}
    elif tag == "parabola":
        radius = Q(1, 2)
        medial = {"kind": "ray", "origin": ["0", "1/2"], "direction": ["0", "1"], "endpoint_included": False}
    elif tag == "v":
        radius = Q(0)
        medial = {"kind": "ray", "origin": ["0", "0"], "direction": ["1", "1"], "endpoint_included": False}
    elif tag == "parallel_lines":
        radius = g["gap"] / 2
        medial = {"kind": "line", "normal": ["0", "1"], "offset": "0"}
    else:
        radius = None
        medial = {"kind": "empty"}
    closure = {k: (True if k == "endpoint_included" else v) for k, v in medial.items()}
    reach = str(radius) if radius is not None else INFINITY
    return {"id": name, "geometry": exact_json(g), "reach": reach,
            "reach2": str(radius ** 2) if radius is not None else INFINITY, "medial": medial,
            "cut_locus_closure": closure, "parameter_fibre": g.get("cover", 1), "tube_inequality": "distance < reach",
            "queries": [continuous_project(name, g, u) for u in inp.queries],
            "objectives": {"reach": reach, "cover": g.get("cover", 1)}}


def frontier(records, kind):
    max_keys = ["separated_contexts", "delta2"] if kind == "finite" else ["reach"]
    min_keys = ["worst_repaint_area", "worst_changed_records", "parallel_depth"] if kind == "finite" else ["cover"]
    def order(x, y):
        if x is None or y is None:
            return 0 if x is None and y is None else None
        if x == INFINITY:
            return 0 if y == INFINITY else 1
        if y == INFINITY:
            return -1
        a, b = number(x), number(y)
        return (a > b) - (a < b)
    result = []
    for candidate in records:
        dominated = False
        for challenger in records:
            differences = []
            for k in max_keys:
                differences.append(order(challenger["objectives"][k], candidate["objectives"][k]))
            for k in min_keys:
                differences.append(order(candidate["objectives"][k], challenger["objectives"][k]))
            nonworse = all(x is not None and x >= 0 for x in differences)
            strict = any(x is not None and x > 0 for x in differences)
            if kind == "finite":
                for key in ("observed_laws", "ambient_law_ids"):
                    have = set(challenger["objectives"][key])
                    need = set(candidate["objectives"][key])
                    if need - have:
                        nonworse = False
                    if have - need:
                        strict = True
            if nonworse and strict:
                dominated = True
                break
        if not dominated:
            result.append(candidate["id"])
    return result


def reconstruct(inp):
    records = ([finite_report(inp, n, r) for n, r in inp.layouts] if inp.kind == "finite" else
               [continuous_report(inp, n, g) for n, g in inp.curves])
    return {"schema": "q69-certificate-v1", "input_sha256": sha256(canonical(inp.raw).encode("utf-8")).hexdigest(),
            "kind": inp.kind, "system": inp.raw["id"], "candidates": records, "pareto": frontier(records, inp.kind)}


def mismatch(expected, actual, path="report"):
    if type(expected) is not type(actual):
        return path + ": type differs"
    if type(expected) is dict:
        if set(expected) != set(actual):
            return path + ": fields differ"
        for key in expected:
            found = mismatch(expected[key], actual[key], path + "." + key)
            if found:
                return found
    elif type(expected) is list:
        if len(expected) != len(actual):
            return path + ": length differs"
        for i in range(len(expected)):
            found = mismatch(expected[i], actual[i], path + "[" + str(i) + "]")
            if found:
                return found
    elif expected != actual:
        return path + ": value differs"
    return None


def no_duplicate_keys(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, "duplicate JSON key")
        result[k] = v
    return result


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=no_duplicate_keys)


def main(argv):
    try:
        if argv and argv[0] == "--validate":
            require(len(argv) == 2, "usage: --validate INPUT")
            inp = Input(load(argv[1]))
            result = {"validated": True, "system": inp.raw["id"], "kind": inp.kind,
                      "input_sha256": sha256(canonical(inp.raw).encode("utf-8")).hexdigest(),
                      "candidates": len(inp.layouts if inp.kind == "finite" else inp.curves)}
        elif argv and argv[0] == "--pointer":
            require(len(argv) == 7, "usage: --pointer INPUT LAYOUT SOURCE HANDLE X Y")
            inp = Input(load(argv[1]))
            result = pointer_result(inp, argv[2], argv[3], argv[4], (number(argv[5]), number(argv[6])))
        elif argv and argv[0] == "--project":
            require(len(argv) == 5, "usage: --project INPUT CANDIDATE X Y")
            inp = Input(load(argv[1]))
            require(inp.kind == "continuous", "project needs continuous input")
            curves = dict(inp.curves)
            require(argv[2] in curves, "candidate unknown")
            result = continuous_project(argv[2], curves[argv[2]], (number(argv[3]), number(argv[4])))
        else:
            require(len(argv) == 2, "usage: checker.py INPUT REPORT")
            inp = Input(load(argv[0]))
            expected, supplied = reconstruct(inp), load(argv[1])
            error = mismatch(expected, supplied)
            require(error is None, error)
            result = {"verified": True, "system": expected["system"], "candidates": len(expected["candidates"]), "pareto": expected["pareto"]}
        print(json.dumps(result, sort_keys=True, ensure_ascii=False, allow_nan=False))
        return 0
    except (ValueError, TypeError, KeyError, OSError, ZeroDivisionError) as exc:
        print("checker rejected: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
