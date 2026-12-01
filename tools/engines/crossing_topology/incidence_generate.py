#!/usr/bin/env python3
"""Construct exact incidence controls and complete finite certificates.

stdlib only; independent of incidence_verify_fragment.py.
Run: python3 incidence_generate.py --output incidence_data.json
"""
import argparse
import copy
import itertools
import json
from fractions import Fraction as Q
from pathlib import Path


def group(permutations):
    permutations = sorted(set(tuple(p) for p in permutations))
    return {"order": len(permutations), "permutations": [list(p) for p in permutations]}


def automorphisms(point_count, blocks):
    """Search using point, pair, and triple incidence before a full-family check."""
    family = set(map(frozenset, blocks))
    signatures = [tuple(sorted(len(b) for b in family if i in b)) for i in range(point_count)]
    pair = {(i, j): tuple(sorted(len(b) for b in family if {i, j} <= b))
            for i in range(point_count) for j in range(point_count) if i != j}
    triple = {frozenset(t): tuple(sorted(len(b) for b in family if set(t) <= b))
              for t in itertools.combinations(range(point_count), 3)}
    result, current, used = [], [], set()

    def search():
        i = len(current)
        if i == point_count:
            if {frozenset(current[k] for k in b) for b in family} == family:
                result.append(tuple(current))
            return
        for j in range(point_count):
            if j in used or signatures[i] != signatures[j]:
                continue
            if any(pair[i, a] != pair[j, current[a]] for a in range(i)):
                continue
            if any(triple[frozenset((a, b, i))] != triple[frozenset((current[a], current[b], j))]
                   for a, b in itertools.combinations(range(i), 2)):
                continue
            current.append(j)
            used.add(j)
            search()
            used.remove(j)
            current.pop()

    search()
    return result


def determinant(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def distance2(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def intersection(a, b, c, d):
    a, b, c, d = (tuple(map(Q, v)) for v in (a, b, c, d))
    r, s = (b[0] - a[0], b[1] - a[1]), (d[0] - c[0], d[1] - c[1])
    den = r[0] * s[1] - r[1] * s[0]
    if not den:
        raise ValueError("construction produced parallel lines")
    t = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / den
    return a[0] + t * r[0], a[1] + t * r[1]


def make_structure(identifier, points, named_blocks):
    index = {p: i for i, p in enumerate(points)}
    blocks = [frozenset(index[p] for p in b) for _, b in named_blocks]
    return {"schema": "q63.incidence.v1", "kind": "incidence", "id": identifier,
            "points": points,
            "blocks": [{"id": name, "points": list(members)} for name, members in named_blocks],
            "automorphisms": group(automorphisms(len(points), blocks)), "realizations": []}


def sg_obstruction(c):
    cover = []
    for a, b in itertools.combinations(c["points"], 2):
        line = next(block for block in c["blocks"] if a in block["points"] and b in block["points"]
                    and len(block["points"]) >= 3)
        cover.append([a, b, line["id"]])
    line = next(block for block in c["blocks"] if len(block["points"]) < len(c["points"]))
    off = next(p for p in c["points"] if p not in line["points"])
    return {"pair_cover": cover,
            "noncollinear": {"block": line["id"], "on": line["points"][:2], "off": off}}



def rational_intersection_counts(c, coords, primitives):
    """Independent rational root counts by monotone-interval sign changes."""
    out = {"segment_segment_crossings": 0, "segment_circle_crossings": 0,
           "segment_circle_tangencies": 0, "circle_circle_crossings": 0,
           "circle_circle_tangencies": 0, "marked_pair_intersections": 0}
    for first, second in itertools.combinations(c["blocks"], 2):
        pa, pb = primitives[first["id"]], primitives[second["id"]]
        marked = len(set(first["points"]) & set(second["points"]))
        out["marked_pair_intersections"] += marked
        if pa["kind"] == pb["kind"] == "segment":
            a, b = (coords[p] for p in pa["endpoints"])
            u, v = (coords[p] for p in pb["endpoints"])
            da, db = (b[0] - a[0], b[1] - a[1]), (v[0] - u[0], v[1] - u[1])
            den = da[0] * db[1] - da[1] * db[0]
            total = 0
            if den:
                t = ((u[0] - a[0]) * db[1] - (u[1] - a[1]) * db[0]) / den
                z = ((u[0] - a[0]) * da[1] - (u[1] - a[1]) * da[0]) / den
                total = int(0 <= t <= 1 and 0 <= z <= 1)
            out["segment_segment_crossings"] += total - marked
            continue
        if pa["kind"] == pb["kind"] == "circle":
            u1, v1, w1 = map(Q, pa["equation"])
            u2, v2, w2 = map(Q, pb["equation"])
            nx, ny, rhs = u1 - u2, v1 - v2, w2 - w1
            if nx == ny == 0:
                total, tangent = 0, False
            else:
                x, y = (rhs / nx, Q(0)) if nx else (Q(0), rhs / ny)
                dx, dy = -ny, nx
                a = dx * dx + dy * dy
                b = (2 * x + u1) * dx + (2 * y + v1) * dy
                z = x * x + y * y + u1 * x + v1 * y + w1
                disc = b * b - 4 * a * z
                total, tangent = (2 if disc > 0 else (1 if disc == 0 else 0)), disc == 0
            kind = "circle_circle_tangencies" if tangent else "circle_circle_crossings"
            out[kind] += total - marked
            continue
        seg, circle = (pa, pb) if pa["kind"] == "segment" else (pb, pa)
        start, finish = (coords[p] for p in seg["endpoints"])
        dx, dy = finish[0] - start[0], finish[1] - start[1]
        x, y = start
        u, v, w = map(Q, circle["equation"])
        a = dx * dx + dy * dy
        b = (2 * x + u) * dx + (2 * y + v) * dy
        z = x * x + y * y + u * x + v * y + w
        partition = [Q(0), Q(1)]
        vertex = -b / (2 * a)
        if 0 < vertex < 1:
            partition.append(vertex)
        partition.sort()
        values = [a * t * t + b * t + z for t in partition]
        total = sum(value == 0 for value in values) + sum(left * right < 0 for left, right in zip(values, values[1:]))
        tangent = b * b == 4 * a * z
        kind = "segment_circle_tangencies" if tangent else "segment_circle_crossings"
        out[kind] += total - marked
    out["unmarked_pair_crossings"] = sum(out[k] for k in ("segment_segment_crossings", "segment_circle_crossings", "circle_circle_crossings"))
    out["unmarked_pair_tangencies"] = out["segment_circle_tangencies"] + out["circle_circle_tangencies"]
    return out


def equilateral_realization(c):
    """Synthesize Fano in Q(sqrt(3)); checker derives every geometric claim."""
    r = copy.deepcopy(c["realizations"][0])
    r["id"] = "equilateral_six_segments_one_circle"
    r["quadratic_field"] = 3
    scaled = {"A": (Q(0), Q(2)), "B": (Q(-1), Q(-1)), "C": (Q(1), Q(-1)),
              "D": (Q(0), Q(-1)), "E": (Q(1, 2), Q(1, 2)),
              "F": (Q(-1, 2), Q(1, 2)), "O": (Q(0), Q(0))}
    r["points"] = {p: [["0", str(x)], [str(y), "0"]] for p, (x, y) in scaled.items()}
    r["primitives"]["DEF"] = {"kind": "circle", "equation": ["0", "0", "-1"]}
    metric = []
    for perm in c["automorphisms"]["permutations"]:
        pointmap = {p: c["points"][perm[i]] for i, p in enumerate(c["points"])}
        def ds(a, b):
            return 3 * (scaled[a][0] - scaled[b][0]) ** 2 + (scaled[a][1] - scaled[b][1]) ** 2
        if all(ds(a, b) == ds(pointmap[a], pointmap[b]) for a, b in itertools.combinations(c["points"], 2)):
            metric.append(perm)
    r["symmetry"]["euclidean"] = group(metric)
    r["symmetry"]["topological"] = {**group(metric), "proof": "local_invariants_equal_isometries"}
    r["intersection_counts"] = {"segment_segment_crossings": 0, "segment_circle_crossings": 3,
                                "segment_circle_tangencies": 0, "circle_circle_crossings": 0,
                                "circle_circle_tangencies": 0, "marked_pair_intersections": 21,
                                "unmarked_pair_crossings": 3, "unmarked_pair_tangencies": 0}
    return r


def make_realization(c, identifier, raw_coords, circles=None):
    circles = circles or {}
    coords = {p: tuple(map(Q, raw_coords[p])) for p in c["points"]}
    points, blocks = c["points"], c["blocks"]
    pindex = {p: i for i, p in enumerate(points)}
    primitives = {}
    for block in blocks:
        name, members = block["id"], block["points"]
        if name in circles:
            primitives[name] = {"kind": "circle", "equation": list(map(str, map(Q, circles[name])))}
        else:
            a, b = max(itertools.combinations(members, 2), key=lambda ab: distance2(coords[ab[0]], coords[ab[1]]))
            primitives[name] = {"kind": "segment", "endpoints": [a, b]}
    noncollinear = next(t for t in itertools.combinations(points, 3)
                        if determinant(*(coords[p] for p in t)) != 0)
    r = {"id": identifier, "decoder": "marked_point_on_support",
         "points": {p: list(map(str, coords[p])) for p in points},
         "primitives": primitives, "curved_count": len(circles),
         "noncollinear": list(noncollinear),
         "intersection_counts": rational_intersection_counts(c, coords, primitives)}
    family = {frozenset(block["points"]): block["id"] for block in blocks}
    endpoints = {(block, p) for block, prim in primitives.items() if prim["kind"] == "segment"
                 for p in prim["endpoints"]}
    flags = set()
    for first, second in itertools.combinations(blocks, 2):
        a, b = first["id"], second["id"]
        pa, pb = primitives[a], primitives[b]
        if pa["kind"] == pb["kind"] == "segment":
            continue
        for p in set(first["points"]) & set(second["points"]):
            x, y = coords[p]
            if pa["kind"] == pb["kind"] == "circle":
                u1, v1, _ = map(Q, pa["equation"])
                u2, v2, _ = map(Q, pb["equation"])
                transverse = (2 * x + u1) * (2 * y + v2) - (2 * y + v1) * (2 * x + u2)
            else:
                line, circle = (pa, pb) if pa["kind"] == "segment" else (pb, pa)
                if p in line["endpoints"]:
                    continue
                s, t = (coords[q] for q in line["endpoints"])
                u, v, _ = map(Q, circle["equation"])
                transverse = (2 * x + u) * (t[0] - s[0]) + (2 * y + v) * (t[1] - s[1])
            flags.add((frozenset((a, b)), p, "cross" if transverse else "touch"))
    colored, metric, top_upper = [], [], []
    for perm in c["automorphisms"]["permutations"]:
        pmap = {p: points[perm[i]] for i, p in enumerate(points)}
        bmap = {block["id"]: family[frozenset(pmap[p] for p in block["points"])] for block in blocks}
        if any(primitives[b]["kind"] != primitives[bmap[b]]["kind"] for b in primitives):
            continue
        colored.append(perm)
        endpoint_image = {(bmap[b], pmap[p]) for b, p in endpoints}
        if endpoint_image != endpoints:
            continue
        flags_image = {(frozenset(bmap[b] for b in pair), pmap[p], flag) for pair, p, flag in flags}
        if flags_image == flags:
            top_upper.append(perm)
        if all(distance2(coords[a], coords[b]) == distance2(coords[pmap[a]], coords[pmap[b]])
               for a, b in itertools.combinations(points, 2)):
            metric.append(perm)
    symmetry = {"primitive_colored": group(colored), "euclidean": group(metric)}
    if top_upper == metric:
        symmetry["topological"] = {**group(metric), "proof": "local_invariants_equal_isometries"}
    r["symmetry"] = symmetry
    if len(circles) == 0:
        r["curve_minimum"] = {"method": "nonnegative_plus_upper", "value": 0}
    elif len(circles) == 1 and "sg_obstruction" in c:
        r["curve_minimum"] = {"method": "sg_plus_upper", "value": 1}
    return r


def fano():
    points = ["A", "B", "C", "D", "E", "F", "O"]
    vectors = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 1, 1), (1, 0, 1), (1, 1, 0), (1, 1, 1)]
    blocks = []
    for normal in itertools.product(range(2), repeat=3):
        if any(normal):
            members = [p for p, vector in zip(points, vectors)
                       if sum(a * b for a, b in zip(normal, vector)) % 2 == 0]
            blocks.append(("".join(members), members))
    c = make_structure("fano_pg_2_2", points, blocks)
    c["finite_model"] = {"geometry": "projective_plane", "modulus": 2,
                         "point_coordinates": [list(v) for v in vectors]}
    c["sg_obstruction"] = sg_obstruction(c)
    c["pseudoline_obstruction"] = {"point_count": len(points), "edge_count": sum(len(b) for _, b in blocks),
                                  "euler_characteristic": 1, "simple_edge_bound": 3 * len(points) - 3}
    coords = {"A": (0, 4), "B": (-3, 0), "C": (3, 0), "D": (0, 0),
              "E": (Q(3, 2), 2), "F": (Q(-3, 2), 2), "O": (0, Q(4, 3))}
    c["realizations"].append(make_realization(c, "six_segments_one_circle", coords,
                                              {"DEF": (0, Q(-25, 8), 0)}))
    incircle_coords = {"A": (0, 4), "B": (-3, 0), "C": (3, 0), "D": (0, 0),
                       "E": (Q(6, 5), Q(12, 5)), "F": (Q(-6, 5), Q(12, 5)), "O": (0, Q(12, 7))}
    c["realizations"].append(make_realization(c, "rational_incircle_three_crossings", incircle_coords,
                                              {"DEF": (0, -3, 0)}))
    c["realizations"].append(equilateral_realization(c))
    two_crossings = {"A": (0, 4), "B": (-3, 0), "C": (3, 0), "D": (0, 0),
                     "E": (Q(5, 2), Q(2, 3)), "F": (Q(-5, 2), Q(2, 3)), "O": (0, Q(4, 11))}
    c["realizations"].append(make_realization(c, "rational_apex_inside_two_crossings", two_crossings,
                                              {"DEF": (0, Q(-241, 24), 0)}))
    return c


def affine():
    vectors = list(itertools.product(range(3), repeat=2))
    points = [f"p{x}{y}" for x, y in vectors]
    blocks = []
    for nx, ny in [(0, 1)] + [(1, a) for a in range(3)]:
        for rhs in range(3):
            blocks.append((f"l{nx}{ny}_{rhs}", [p for p, (x, y) in zip(points, vectors)
                                              if (nx * x + ny * y) % 3 == rhs]))
    c = make_structure("affine_ag_2_3", points, blocks)
    c["finite_model"] = {"geometry": "affine_plane", "modulus": 3,
                         "point_coordinates": [list(v) for v in vectors]}
    c["sg_obstruction"] = sg_obstruction(c)
    return c


def pappus():
    points = ["A", "B", "C", "a", "b", "c", "X", "Y", "Z"]
    blocks = [("ABC", ["A", "B", "C"]), ("abc", ["a", "b", "c"]),
              ("AbX", ["A", "b", "X"]), ("aBX", ["a", "B", "X"]),
              ("AcY", ["A", "c", "Y"]), ("aCY", ["a", "C", "Y"]),
              ("BcZ", ["B", "c", "Z"]), ("bCZ", ["b", "C", "Z"]),
              ("XYZ", ["X", "Y", "Z"])]
    coords = {"A": (0, 0), "B": (1, 0), "C": (3, 0),
              "a": (0, 1), "b": (2, 1), "c": (5, 1)}
    for p, names in [("X", ("A", "b", "a", "B")), ("Y", ("A", "c", "a", "C")),
                     ("Z", ("B", "c", "b", "C"))]:
        coords[p] = intersection(*(coords[q] for q in names))
    c = make_structure("pappus_9_3", points, blocks)
    c["realizations"].append(make_realization(c, "rational_straight", coords))
    return c


def desargues():
    points = ["O", "A", "B", "C", "Ap", "Bp", "Cp", "X", "Y", "Z"]
    blocks = [("OAAp", ["O", "A", "Ap"]), ("OBBp", ["O", "B", "Bp"]),
              ("OCCp", ["O", "C", "Cp"]), ("ABX", ["A", "B", "X"]),
              ("ApBpX", ["Ap", "Bp", "X"]), ("ACY", ["A", "C", "Y"]),
              ("ApCpY", ["Ap", "Cp", "Y"]), ("BCZ", ["B", "C", "Z"]),
              ("BpCpZ", ["Bp", "Cp", "Z"]), ("XYZ", ["X", "Y", "Z"])]
    coords = {"O": (0, 0), "A": (2, 1), "B": (1, 4), "C": (5, 3),
              "Ap": (4, 2), "Bp": (3, 12), "Cp": (20, 12)}
    for p, names in [("X", ("A", "B", "Ap", "Bp")), ("Y", ("A", "C", "Ap", "Cp")),
                     ("Z", ("B", "C", "Bp", "Cp"))]:
        coords[p] = intersection(*(coords[q] for q in names))
    c = make_structure("desargues_10_3", points, blocks)
    c["realizations"].append(make_realization(c, "rational_straight", coords))
    return c


def generate_all():
    return [fano(), affine(), pappus(), desargues()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("incidence_data.json"))
    args = parser.parse_args()
    data = generate_all()
    args.output.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"written": str(args.output),
                      "structures": [{"id": c["id"], "points": len(c["points"]),
                                      "blocks": len(c["blocks"]), "automorphisms": c["automorphisms"]["order"]}
                                     for c in data]}, sort_keys=True))


if __name__ == "__main__":
    main()
