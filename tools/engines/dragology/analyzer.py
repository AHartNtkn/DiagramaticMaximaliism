"""Exact finite D2 analysis and analytic projections; Python standard library only.

All certification decisions use Fraction arithmetic, equality, and integer signs.
The executable checker deliberately has no dependency on this producer.
"""
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import isqrt
import json
import re


INF = "infinity"
RATIONAL = re.compile(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?\Z")


def portable_json(value):
    """The browser must receive exactly the same JSON distinctions as Python."""
    if value is None or type(value) in (bool, str):
        return
    if type(value) is int:
        if abs(value) > 9007199254740991:
            raise ValueError("JSON integers must be browser-safe; encode larger exact values as strings")
        return
    if type(value) is list:
        for item in value:
            portable_json(item)
        return
    if type(value) is dict and all(type(k) is str for k in value):
        for item in value.values():
            portable_json(item)
        return
    raise ValueError("JSON numeric tokens must be safe integers; floating values require exact strings")


def rational(value):
    if type(value) is int:
        return Fraction(value)
    if type(value) is not str or not RATIONAL.fullmatch(value):
        raise ValueError("a coordinate must be an integer or canonical rational string")
    result = Fraction(value)
    if str(result) != value:
        raise ValueError("noncanonical rational: " + value)
    return result


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _string(value, label):
    if type(value) is not str or not value:
        raise ValueError(label + " must be a nonempty string")
    return value


def _list(value, label):
    if type(value) is not list:
        raise ValueError(label + " must be an array")
    return value


def _dict(value, label):
    if type(value) is not dict:
        raise ValueError(label + " must be a map")
    return value


def _ids(values, label, nonempty=False):
    values = _list(values, label)
    for x in values:
        _string(x, label)
    if len(set(values)) != len(values) or (nonempty and not values):
        raise ValueError(label + " must have distinct IDs" + (" and be nonempty" if nonempty else ""))
    return values


def _point(value):
    if type(value) is not list or len(value) != 2:
        raise ValueError("a point must have exactly two coordinates")
    return tuple(rational(v) for v in value)


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _record(raw):
    _dict(raw, "visual record")
    if set(raw) - {"x", "y", "w", "h", "text", "kind", "x2", "y2", "region"}:
        raise ValueError("unknown visual-record attribute")
    if "x" not in raw or "y" not in raw:
        raise ValueError("visual record needs x and y")
    kind = raw.get("kind", "point")
    if kind not in ("rect", "point", "text", "line"):
        raise ValueError("unknown visual-record kind")
    result = {k: rational(raw.get(k, 0)) for k in ("x", "y", "w", "h")}
    if result["w"] < 0 or result["h"] < 0:
        raise ValueError("visual extents must be nonnegative")
    if type(raw.get("text", "")) is not str:
        raise ValueError("text must be a string")
    result.update(kind=kind, text=raw.get("text", ""))
    if kind == "line":
        if "x2" not in raw or "y2" not in raw:
            raise ValueError("a line needs both endpoints")
        result.update(x2=rational(raw["x2"]), y2=rational(raw["y2"]))
    elif "x2" in raw or "y2" in raw:
        raise ValueError("only a line has a second endpoint")
    if "region" in raw:
        result["region"] = _string(raw["region"], "region")
    return result


def _geometry(raw):
    _dict(raw, "geometry")
    kind = raw.get("type")
    fields = {"segment": {"type", "a", "b"}, "polygon": {"type", "vertices"},
              "circle": {"type", "center", "radius", "cover"}, "parabola": {"type"},
              "v": {"type"}, "parallel_lines": {"type", "gap"}}
    if kind not in fields or set(raw) - fields[kind]:
        raise ValueError("unknown geometry descriptor or attribute")
    g = {"type": kind}
    if kind == "segment":
        g.update(a=_point(raw.get("a")), b=_point(raw.get("b")))
        if g["a"] == g["b"]:
            raise ValueError("segment endpoints must differ")
    elif kind == "polygon":
        vertices = [_point(v) for v in _list(raw.get("vertices"), "vertices")]
        if len(vertices) < 3 or len(set(vertices)) != len(vertices):
            raise ValueError("polygon needs at least three distinct vertices")
        # Every nonincident vertex must lie in the closed left half-plane of
        # every oriented edge. This rejects clockwise, concave, and star orders.
        if any(_cross(a, b, c) < 0 for a, b in zip(vertices, vertices[1:] + vertices[:1]) for c in vertices):
            raise ValueError("polygon must be convex and counterclockwise")
        area2 = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(vertices, vertices[1:] + vertices[:1]))
        if area2 <= 0:
            raise ValueError("polygon must have positive area")
        g["vertices"] = vertices
    elif kind == "circle":
        radius = rational(raw.get("radius"))
        cover = raw.get("cover", 1)
        if radius <= 0 or type(cover) is not int or cover < 1:
            raise ValueError("circle needs positive radius and positive integer cover")
        g.update(center=_point(raw.get("center")), radius=radius, cover=cover)
    elif kind == "parallel_lines":
        gap = rational(raw.get("gap"))
        if gap <= 0:
            raise ValueError("parallel lines need positive gap")
        g["gap"] = gap
    return g


def _native_contract(raw):
    _dict(raw, "native contract")
    if set(raw) != {"type", "lines", "left", "right"} or raw.get("type") != "boundary_matching":
        raise ValueError("unsupported or malformed native contract")
    lines = _ids(raw["lines"], "native line IDs", True)
    boundaries = {}
    for side in ("left", "right"):
        coordinates = [_point(p) for p in _list(raw[side], "native boundary")]
        if len(coordinates) != len(lines) or len(set(coordinates)) != len(coordinates):
            raise ValueError("native boundary must have one distinct point per line")
        boundaries[side] = coordinates
    return {"type": "boundary_matching", "lines": lines, **boundaries}


def validate(data):
    """Validate input and produce exact normalized geometry, without model execution."""
    _dict(data, "input")
    portable_json(data)
    encoded(data)  # reject non-JSON/non-finite metadata
    if type(data.get("version")) is not int or data["version"] != 1:
        raise ValueError("version must be 1")
    for key in ("id", "world"):
        _string(data.get(key), key)
    kind = data.get("kind")
    if kind == "continuous":
        candidates = _list(data.get("candidates"), "candidates")
        _ids([c.get("id") for c in candidates if type(c) is dict], "candidate IDs", True)
        if any(type(c) is not dict for c in candidates):
            raise ValueError("invalid candidate")
        result = {"candidates": [(c["id"], _geometry(c.get("geometry"))) for c in candidates]}
        result["queries"] = [_point(q) for q in _list(data.get("queries", []), "queries")]
        return result
    if kind != "finite":
        raise ValueError("kind must be finite or continuous")
    states = _ids(data.get("states"), "states", True)
    handles = _ids(data.get("handles"), "handles", True)
    state_set, handle_set = set(states), set(handles)
    if data.get("initial") not in state_set:
        raise ValueError("initial is not a state")
    edges = set()
    for edge in _list(data.get("transitions"), "transitions"):
        _dict(edge, "transition")
        if set(edge) != {"source", "handle", "target"}:
            raise ValueError("transition needs exactly source, handle, target")
        s, h, t = edge["source"], edge["handle"], edge["target"]
        if s not in state_set or t not in state_set or h not in handle_set:
            raise ValueError("transition refers to an undeclared state or handle")
        edges.add((s, h, t))
    layouts = _list(data.get("layouts"), "layouts")
    _ids([c.get("id") for c in layouts if type(c) is dict], "layout IDs", True)
    normalized, native_contracts = [], {}
    for layout in layouts:
        _dict(layout, "layout")
        renders = _dict(layout.get("renders"), "renders")
        if set(renders) != state_set:
            raise ValueError("renders must give every state exactly once")
        nr = {}
        for s, records in renders.items():
            _dict(records, "state render")
            nr[s] = {_string(rid, "record ID"): _record(record) for rid, record in records.items()}
        for s, h, t in edges:
            if h not in nr[s] or h not in nr[t]:
                raise ValueError("transition handle missing from source or target render")
        normalized.append((layout["id"], nr))
        if "native_contract" in layout:
            native_contracts[layout["id"]] = _native_contract(layout["native_contract"])
    for law in _list(data.get("law_pairs", []), "law_pairs"):
        _dict(law, "law pair")
        _string(law.get("id"), "law ID")
        if law.get("left") not in state_set or law.get("right") not in state_set:
            raise ValueError("unknown law state")
    _ids([l["id"] for l in data.get("law_pairs", [])], "law IDs")
    view_ids = []
    for view in _list(data.get("views", []), "views"):
        _dict(view, "view")
        view_ids.append(_string(view.get("id"), "view ID"))
        if set(_dict(view.get("values"), "view values")) != state_set:
            raise ValueError("view values must give every state")
    _ids(view_ids, "view IDs")
    for q in _list(data.get("lift_queries", []), "lift_queries"):
        if type(q) is not dict or q.get("view") not in view_ids or "value" not in q:
            raise ValueError("invalid lift query")
    squares = []
    for sq in _list(data.get("squares", []), "squares"):
        _dict(sq, "square")
        _string(sq.get("id"), "square ID")
        for name in ("source", "left", "right", "join"):
            if sq.get(name) not in state_set:
                raise ValueError("square has undeclared state")
        for side in ("left", "right"):
            if sq.get(side + "_handle") not in handle_set:
                raise ValueError("square has undeclared handle")
            _ids(sq.get(side + "_support"), "square support")
            region = _list(sq.get(side + "_region"), "square region")
            if len(region) != 4:
                raise ValueError("region needs four coordinates")
            region = tuple(map(rational, region))
            if region[0] > region[2] or region[1] > region[3]:
                raise ValueError("reversed region bounds")
        squares.append(sq)
    _ids([s["id"] for s in squares], "square IDs")
    reader = data.get("reader")
    if reader is not None:
        _dict(reader, "reader")
        if set(_dict(reader.get("answers"), "reader answers")) != state_set:
            raise ValueError("reader answers must give every state")
        for family in ("sequential", "spatial"):
            for call in _list(reader.get(family, []), family + " calls"):
                _dict(call, "reader call")
                if family == "sequential":
                    if call.get("kind") not in ("text", "x", "y") or set(call) != {"kind", "record"}:
                        raise ValueError("invalid scalar reader call")
                    _string(call["record"], "reader record")
                else:
                    if call.get("kind") not in ("collinear", "equal_x", "equal_y", "any_crossing") or set(call) != {"kind", "records"}:
                        raise ValueError("invalid spatial reader call")
                    _ids(call["records"], "reader records", True)
    return {"states": sorted(states), "handles": sorted(handles), "edges": sorted(edges), "layouts": normalized,
            "native_contracts": native_contracts}


def _anchor(record):
    return record["x"], record["y"]


def _distance(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def _bounds(record):
    x, y, w, h = (record[k] for k in ("x", "y", "w", "h"))
    x2, y2 = record.get("x2", x), record.get("y2", y)
    return min(x, x2) - w / 2, min(y, y2) - h / 2, max(x, x2) + w / 2, max(y, y2) + h / 2


def rectangle_union_area(rectangles):
    """Exact vertical-slab sweep of a finite union of closed rectangles."""
    rs = [tuple(Fraction(x) for x in r) for r in rectangles if r[0] < r[2] and r[1] < r[3]]
    xs = sorted({r[i] for r in rs for i in (0, 2)})
    area = Fraction(0)
    for a, b in zip(xs, xs[1:]):
        intervals = sorted((r[1], r[3]) for r in rs if r[0] <= a and b <= r[2])
        length = Fraction(0)
        if intervals:
            lo, hi = intervals[0]
            for x, y in intervals[1:]:
                if x > hi:
                    length += hi - lo
                    lo, hi = x, y
                else:
                    hi = max(hi, y)
            length += hi - lo
        area += (b - a) * length
    return area


def _changes(left, right):
    return sorted(k for k in left.keys() | right.keys() if left.get(k) != right.get(k))


def _nearest(renders, targets, handle, point):
    distances = {t: _distance(_anchor(renders[t][handle]), point) for t in targets}
    best = min(distances.values())
    return sorted(t for t, d in distances.items() if d == best), best


def pointer(data, layout, source, handle, ux, uy):
    info = validate(data)
    if data["kind"] != "finite":
        raise ValueError("pointer requires a finite system")
    if source not in info["states"] or handle not in info["handles"]:
        raise ValueError("unknown source or handle")
    renders = dict(info["layouts"]).get(layout)
    if renders is None:
        raise ValueError("unknown layout")
    targets = sorted({t for s, h, t in info["edges"] if (s, h) == (source, handle)})
    if not targets:
        raise ValueError("source/handle has no legal targets")
    nearest, distance = _nearest(renders, targets, handle, (rational(ux), rational(uy)))
    return {"legal_targets": targets, "nearest": nearest, "winner": nearest[0], "distance2": str(distance),
            "anchors": {t: list(map(str, _anchor(renders[t][handle]))) for t in targets}}


def _reader(data, renders, states):
    raw = data.get("reader")
    if raw is None:
        return {"sequential_depth": None, "parallel_depth": None, "calls": []}
    calls, signatures, seq_count = [], [], 0
    for family in ("sequential", "spatial"):
        for call in raw.get(family, []):
            values, unavailable = [], None
            ids = [call["record"]] if family == "sequential" else call["records"]
            for state in states:
                rs = renders[state]
                if any(i not in rs for i in ids):
                    unavailable = "missing record"
                    break
                kind = call["kind"]
                if family == "sequential":
                    v = rs[ids[0]][kind]
                    v = str(v) if isinstance(v, Fraction) else v
                elif kind in ("equal_x", "equal_y"):
                    axis = kind[-1]
                    v = len({rs[i][axis] for i in ids}) <= 1
                elif kind == "collinear":
                    ps = [_anchor(rs[i]) for i in ids]
                    a = ps[0]
                    b = next((p for p in ps if p != a), a)
                    v = all(_cross(a, b, c) == 0 for c in ps)
                else:
                    if any(rs[i]["kind"] != "line" for i in ids):
                        unavailable = "non-line record"
                        break
                    v = False
                    for i, j in combinations(ids, 2):
                        a, b = _anchor(rs[i]), (rs[i]["x2"], rs[i]["y2"])
                        c, d = _anchor(rs[j]), (rs[j]["x2"], rs[j]["y2"])
                        if _cross(a, b, c) * _cross(a, b, d) < 0 and _cross(c, d, a) * _cross(c, d, b) < 0:
                            v = True
                            break
                values.append(v)
            entry = {"family": family, "call": call, "available": unavailable is None}
            if unavailable is None:
                entry["values"] = dict(zip(states, values))
                signatures.append(tuple(encoded(v) for v in values))
                if family == "sequential":
                    seq_count += 1
            else:
                entry["reason"] = unavailable
            calls.append(entry)
    answers = tuple(encoded(raw["answers"][s]) for s in states)

    def depth(queries):
        @lru_cache(None)
        def solve(subset):
            if len({answers[i] for i in subset}) <= 1:
                return 0
            best = None
            for q in queries:
                groups = {}
                for i in subset:
                    groups.setdefault(q[i], []).append(i)
                if len(groups) <= 1:
                    continue
                children = [solve(tuple(g)) for g in groups.values()]
                if all(c is not None for c in children):
                    cost = 1 + max(children)
                    best = cost if best is None else min(best, cost)
            return best
        result = solve(tuple(range(len(states))))
        return INF if result is None else result
    return {"sequential_depth": depth(signatures[:seq_count]), "parallel_depth": depth(signatures), "calls": calls}


def _views(data, states):
    result = []
    for view in data.get("views", []):
        groups = {}
        for s in states:
            groups.setdefault(encoded(view["values"][s]), []).append(s)
        fibres = [{"value": json.loads(k), "states": groups[k]} for k in sorted(groups)]
        queries = [{"value": q["value"], "lifts": groups.get(encoded(q["value"]), []),
                    "count": len(groups.get(encoded(q["value"]), []))}
                   for q in data.get("lift_queries", []) if q["view"] == view["id"]]
        result.append({"id": view["id"], "fibres": fibres, "queries": queries})
    return result


def _squares(data, renders, edges):
    result = []
    edges = set(edges)
    for sq in data.get("squares", []):
        s, l, r, j = (sq[k] for k in ("source", "left", "right", "join"))
        lh, rh = sq["left_handle"], sq["right_handle"]
        action_edges = {"left": [(s, lh, l), (r, lh, j)], "right": [(s, rh, r), (l, rh, j)]}
        regions = {side: tuple(map(rational, sq[side + "_region"])) for side in ("left", "right")}
        supports = {side: set(sq[side + "_support"]) for side in ("left", "right")}
        disjoint_support = not supports["left"] & supports["right"]
        a, b = regions["left"], regions["right"]
        disjoint_region = a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1]
        checks = []
        for side in ("left", "right"):
            region, support = regions[side], supports[side]
            for start, h, end in action_edges[side]:
                changed = _changes(renders[start], renders[end])
                swept = []
                for rid in sorted(support | {h}):
                    for state in (start, end):
                        if rid in renders[state]:
                            swept.append(_bounds(renders[state][rid]))
                contained = all(region[0] <= z[0] and region[1] <= z[1] and z[2] <= region[2] and z[3] <= region[3] for z in swept)
                checks.append({"side": side, "source": start, "handle": h, "target": end,
                               "edge_exists": (start, h, end) in edges, "changed": changed,
                               "complement_fixed": set(changed) <= support, "sweep_in_region": contained})
        certified = disjoint_support and disjoint_region and all(c["edge_exists"] and c["complement_fixed"] and c["sweep_in_region"] for c in checks)
        result.append({"id": sq["id"], "support_disjoint": disjoint_support, "regions_disjoint": disjoint_region,
                       "edges": checks, "certified": certified})
    return result


def _native(contract, renders, states):
    if contract is None:
        return {"contract": None, "status": "absent", "laws": [], "profile": None, "states": []}
    records = []
    for state in states:
        lines, reason, bijection = contract["lines"], None, None
        rs = renders[state]
        if any(rid not in rs for rid in lines):
            reason = "missing line record"
        elif any(rs[rid]["kind"] != "line" for rid in lines):
            reason = "non-line record"
        else:
            starts = [_anchor(rs[rid]) for rid in lines]
            ends = [(rs[rid]["x2"], rs[rid]["y2"]) for rid in lines]
            if set(starts) != set(contract["left"]) or len(set(starts)) != len(lines):
                reason = "left endpoints are not a bijection"
            elif set(ends) != set(contract["right"]) or len(set(ends)) != len(lines):
                reason = "right endpoints are not a bijection"
            else:
                pairing = dict(zip(starts, ends))
                bijection = [contract["right"].index(pairing[p]) for p in contract["left"]]
        records.append({"state": state, "applicable": reason is None, "bijection": bijection, "reason": reason})
    valid = all(s["applicable"] for s in records)
    return {"contract": _json_exact(contract), "status": "verified" if valid else "failed",
            "laws": ["associativity", "left_unit", "right_unit", "inverse"] if valid else [],
            "profile": {"substrate": "selected_line_records", "equivalence": "labelled_endpoint_bijection",
                        "composition": "boundary_gluing_and_path_tracing", "unit": "identity_matching",
                        "inverse": "boundary_reversal", "scope": "ambient_perfect_matchings"}, "states": records}


def _finite_candidate(data, info, name, renders):
    states, handles, edges = info["states"], info["handles"], info["edges"]
    contexts, aliases, separations = [], [], []
    contexts_by_key = {}
    for source in states:
        for handle in handles:
            targets = sorted({t for s, h, t in edges if (s, h) == (source, handle)})
            anchors = {t: _anchor(renders[t][handle]) for t in targets}
            boundaries, collision = [], []
            ds = []
            for left, right in combinations(targets, 2):
                a, b = anchors[left], anchors[right]
                d = _distance(a, b)
                ds.append(d)
                boundaries.append({"left": left, "right": right, "normal": [str(2 * (b[i] - a[i])) for i in (0, 1)],
                                   "offset": str(sum(v * v for v in b) - sum(v * v for v in a)), "distance2": str(d)})
                if d == 0:
                    pair = {"left": left, "right": right, "anchor": list(map(str, a))}
                    collision.append(pair)
                    aliases.append({"source": source, "handle": handle, **pair})
            delta = min(ds) if ds else INF
            if ds:
                separations.append(delta)
            reachable = [t for t in targets if not any(anchors[q] == anchors[t] for q in targets if q < t)]
            context = {"source": source, "handle": handle, "targets": targets,
                       "anchors": {t: list(map(str, a)) for t, a in anchors.items()},
                       "delta2": str(delta), "margin2": str(delta / 4) if delta != INF else INF,
                       "separated": not collision, "reachable_targets": reachable, "aliases": collision, "boundaries": boundaries}
            contexts.append(context)
            contexts_by_key[source, handle] = targets
    reverse, edits = [], []
    edge_set = set(edges)
    for s, h, t in edges:
        targets = contexts_by_key[t, h]
        nearest, _ = _nearest(renders, targets, h, _anchor(renders[s][h])) if targets else ([], None)
        reverse.append({"source": s, "handle": h, "target": t, "reverse_edge": (t, h, s) in edge_set,
                        "return_nearest": nearest, "winner": nearest[0] if nearest else None,
                        "strict_return": nearest == [s] and (t, h, s) in edge_set})
        changed = _changes(renders[s], renders[t])
        rs = [_bounds(renders[q][k]) for k in changed for q in (s, t) if k in renders[q]]
        edits.append({"source": s, "handle": h, "target": t, "changed": changed, "changed_count": len(changed),
                      "repaint_rectangles": [list(map(str, z)) for z in rs], "repaint_area": str(rectangle_union_area(rs))})
    delta = min(separations) if separations else INF
    reader = _reader(data, renders, states)
    laws = [{"id": p["id"], "left": p["left"], "right": p["right"],
             "equal_render": renders[p["left"]] == renders[p["right"]]} for p in data.get("law_pairs", [])]
    native = _native(info["native_contracts"].get(name), renders, states)
    objectives = {"separated_contexts": sum(bool(c["targets"]) and c["separated"] for c in contexts),
                  "delta2": str(delta), "worst_repaint_area": str(max((rational(e["repaint_area"]) for e in edits), default=Fraction(0))),
                  "worst_changed_records": max((e["changed_count"] for e in edits), default=0),
                  "absorbed_equations": sum(p["equal_render"] for p in laws),
                  "observed_laws": sorted(p["id"] for p in laws if p["equal_render"]),
                  "ambient_laws": len(native["laws"]),
                  "ambient_law_ids": sorted("boundary_matching:" + law for law in native["laws"]),
                  "parallel_depth": reader["parallel_depth"]}
    return {"id": name, "contexts": contexts, "delta2": str(delta), "margin2": str(delta / 4) if delta != INF else INF,
            "aliases": aliases, "reversal": reverse, "edits": edits, "squares": _squares(data, renders, edges),
            "views": _views(data, states), "reader": reader, "laws": laws, "native": native, "objectives": objectives}


def _exact_quadratic(a, b, c):
    """Canonical a+b*sqrt(c), simplifying rational square roots exactly."""
    a, b, c = Fraction(a), Fraction(b), Fraction(c)
    if c < 0:
        raise ValueError("negative radicand")
    sn, sd = isqrt(c.numerator), isqrt(c.denominator)
    if not b or sn * sn == c.numerator and sd * sd == c.denominator:
        return str(a + b * Fraction(sn, sd))
    return {"rational": str(a), "coefficient": str(b), "radicand": str(c)}


def _segment_project(point, a, b):
    d = (b[0] - a[0], b[1] - a[1])
    t = sum((point[i] - a[i]) * d[i] for i in (0, 1)) / sum(x * x for x in d)
    t = min(Fraction(1), max(Fraction(0), t))
    q = tuple(a[i] + t * d[i] for i in (0, 1))
    return q, t


def _cubic_parameter(x, y):
    # Exactly one root has sign x. Odd symmetry reduces isolation to a positive
    # root; 48 rational bisections are for display precision, not certification.
    sign = 1 if x > 0 else -1
    absolute = abs(x)
    def polynomial(t):
        return 2 * t ** 3 + (1 - 2 * y) * t - absolute
    lo, hi = Fraction(0), Fraction(1)
    while polynomial(hi) <= 0:
        if polynomial(hi) == 0:
            return str(sign * hi)
        hi *= 2
    for _ in range(48):
        mid = (lo + hi) / 2
        value = polynomial(mid)
        if value == 0:
            return str(sign * mid)
        if value < 0:
            lo = mid
        else:
            hi = mid
    interval = [lo, hi] if sign > 0 else [-hi, -lo]
    return {"polynomial": [str(-x), str(1 - 2 * y), "0", "2"], "interval": list(map(str, interval))}


def _project(name, g, point):
    x, y = point
    kind = g["type"]
    result = {"candidate": name, "type": kind, "pointer": list(map(str, point)), "parameter_fibre": g.get("cover", 1)}
    nearest = []
    def rational_point(q, parameter=None):
        entry = {"point": list(map(str, q)), "distance2": str(_distance(point, q))}
        if parameter is not None:
            entry["parameter"] = str(parameter)
        return entry
    if kind == "segment":
        q, t = _segment_project(point, g["a"], g["b"])
        nearest = [rational_point(q, t)]
    elif kind == "polygon":
        vs = g["vertices"]
        if all(_cross(a, b, point) >= 0 for a, b in zip(vs, vs[1:] + vs[:1])):
            q = point
        else:
            candidates = [_segment_project(point, a, b)[0] for a, b in zip(vs, vs[1:] + vs[:1])]
            q = min(candidates, key=lambda p: (_distance(point, p), p))
        nearest = [rational_point(q)]
    elif kind == "circle":
        c, r = g["center"], g["radius"]
        d2 = _distance(point, c)
        if d2 == 0:
            result.update(nearest="entire_circle", multiplicity=INF, distance2=str(r * r))
            return result
        nearest = [{"point": [_exact_quadratic(c[i], r * (point[i] - c[i]) / d2, d2) for i in (0, 1)],
                    "distance2": _exact_quadratic(d2 + r * r, -2 * r, d2)}]
    elif kind == "parabola":
        if x == 0:
            if y <= Fraction(1, 2):
                nearest = [rational_point((Fraction(0), Fraction(0)), 0)]
            else:
                t2 = y - Fraction(1, 2)
                nearest = [{"parameter": _exact_quadratic(0, sign, t2),
                            "point": [_exact_quadratic(0, sign, t2), str(t2)], "distance2": str(y - Fraction(1, 4))}
                           for sign in (-1, 1)]
        else:
            t = _cubic_parameter(x, y)
            if type(t) is str:
                qt = rational(t)
                nearest = [rational_point((qt, qt * qt), qt)]
            else:
                nearest = [{"parameter": t, "point": ["t", "t^2"],
                            "distance2": {"polynomial": [str(x * x + y * y), str(-3 * x / 2), str(Fraction(1, 2) - y)], "variable": "t"}}]
    elif kind == "v":
        candidates = {(max(x, Fraction(0)), Fraction(0)), (Fraction(0), max(y, Fraction(0)))}
        best = min(_distance(point, q) for q in candidates)
        nearest = [rational_point(q) for q in sorted(candidates) if _distance(point, q) == best]
    elif kind == "parallel_lines":
        half = g["gap"] / 2
        candidates = [(x, -half), (x, half)]
        best = min(_distance(point, q) for q in candidates)
        nearest = [rational_point(q) for q in candidates if _distance(point, q) == best]
    result.update(nearest=nearest, multiplicity=len(nearest))
    return result


def project(data, candidate, ux, uy):
    info = validate(data)
    if data["kind"] != "continuous":
        raise ValueError("project requires a continuous system")
    g = dict(info["candidates"]).get(candidate)
    if g is None:
        raise ValueError("unknown continuous candidate")
    return _project(candidate, g, (rational(ux), rational(uy)))


def _json_exact(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, (tuple, list)):
        return [_json_exact(x) for x in value]
    if isinstance(value, dict):
        return {k: _json_exact(v) for k, v in value.items()}
    return value


def _continuous_candidate(name, g, queries):
    kind = g["type"]
    if kind in ("segment", "polygon"):
        reach, medial = INF, {"kind": "empty"}
    elif kind == "circle":
        reach, medial = g["radius"], {"kind": "point", "point": list(map(str, g["center"]))}
    elif kind == "parabola":
        reach, medial = Fraction(1, 2), {"kind": "ray", "origin": ["0", "1/2"], "direction": ["0", "1"], "endpoint_included": False}
    elif kind == "v":
        reach, medial = Fraction(0), {"kind": "ray", "origin": ["0", "0"], "direction": ["1", "1"], "endpoint_included": False}
    else:
        reach, medial = g["gap"] / 2, {"kind": "line", "normal": ["0", "1"], "offset": "0"}
    closure = dict(medial)
    if closure["kind"] == "ray":
        closure["endpoint_included"] = True
    return {"id": name, "geometry": _json_exact(g), "reach": str(reach), "reach2": str(reach * reach) if reach != INF else INF,
            "medial": medial, "cut_locus_closure": closure, "parameter_fibre": g.get("cover", 1),
            "tube_inequality": "distance < reach", "queries": [_project(name, g, p) for p in queries],
            "objectives": {"reach": str(reach), "cover": g.get("cover", 1)}}


def pareto(candidates, kind):
    directions = {"separated_contexts": 1, "delta2": 1, "worst_repaint_area": -1,
                  "worst_changed_records": -1, "parallel_depth": -1} if kind == "finite" else {"reach": 1, "cover": -1}
    def compare(a, b):
        if a is None or b is None:
            return 0 if a is None and b is None else None
        if a == INF or b == INF:
            return 0 if a == b else (1 if a == INF else -1)
        qa, qb = rational(a), rational(b)
        return (qa > qb) - (qa < qb)
    def dominates(a, b):
        differences = [compare(a[k], b[k]) for k in directions]
        nonworse = all(d is not None and d * sign >= 0 for d, sign in zip(differences, directions.values()))
        strict = any(d is not None and d * sign > 0 for d, sign in zip(differences, directions.values()))
        if kind == "finite":
            for key in ("observed_laws", "ambient_law_ids"):
                left, right = set(a[key]), set(b[key])
                nonworse = nonworse and left >= right
                strict = strict or left > right
        return nonworse and strict
    return [a["id"] for a in candidates if not any(dominates(b["objectives"], a["objectives"]) for b in candidates if b is not a)]


def analyze(data):
    info = validate(data)
    if data["kind"] == "finite":
        candidates = [_finite_candidate(data, info, name, renders) for name, renders in info["layouts"]]
    else:
        candidates = [_continuous_candidate(name, g, info["queries"]) for name, g in info["candidates"]]
    return {"schema": "q69-certificate-v1", "input_sha256": sha256(encoded(data).encode("utf-8")).hexdigest(),
            "kind": data["kind"], "system": data["id"], "candidates": candidates, "pareto": pareto(candidates, data["kind"])}
