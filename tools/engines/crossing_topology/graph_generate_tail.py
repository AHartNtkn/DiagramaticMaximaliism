"""Producer-only routines, appended to the verifier kernel for a standalone executable."""
import argparse as graph_argparse
import json as graph_json
import pathlib as graph_pathlib
import sys as graph_sys


def graph_solve_linear(matrix, right):
    size = len(matrix)
    a = [[GraphFraction(x) for x in row] + [GraphFraction(right[i])] for i, row in enumerate(matrix)]
    for column in range(size):
        pivot = next((i for i in range(column, size) if a[i][column]), None)
        graph_require(pivot is not None, "Dirichlet system is singular")
        a[column], a[pivot] = a[pivot], a[column]
        factor = a[column][column]
        a[column] = [x / factor for x in a[column]]
        for row in range(size):
            if row != column and a[row][column]:
                factor = a[row][column]
                a[row] = [x - factor * y for x, y in zip(a[row], a[column])]
    return [a[i][-1] for i in range(size)]


def graph_convex_polygon(count):
    """Rational points on x²+y²=1; no trigonometry or floating point."""
    candidates = set()
    for denominator in range(1, max(4, count)):
        for numerator in range(-denominator * 2, denominator * 2 + 1):
            t = GraphFraction(numerator, denominator)
            candidates.add(((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)))
    candidates.add((GraphFraction(-1), GraphFraction(0)))
    ordered = sorted(candidates, key=graph_functools.cmp_to_key(graph_polar_compare))
    return [ordered[i * len(ordered) // count] for i in range(count)]


def graph_tutte_positions(rotation):
    n = len(rotation)
    edges = [[u, v] for u, row in enumerate(rotation) for v in row if u < v]
    faces = sorted(graph_face_walks(rotation), key=lambda f: (-len(f), f))
    for face in faces:
        boundary = [u for u, v in face]
        if len(boundary) < 3 or len(set(boundary)) != len(boundary):
            continue
        outer = dict(zip(boundary, graph_convex_polygon(len(boundary))))
        interior = [u for u in range(n) if u not in outer]
        index = {u: i for i, u in enumerate(interior)}
        matrix = [[0] * len(interior) for _ in interior]
        right = [[GraphFraction(0)] * len(interior) for _ in range(2)]
        for u in interior:
            i = index[u]
            matrix[i][i] = len(rotation[u])
            for v in rotation[u]:
                if v in index:
                    matrix[i][index[v]] -= 1
                else:
                    for axis in range(2):
                        right[axis][i] += outer[v][axis]
        solutions = [graph_solve_linear(matrix, right[axis]) for axis in range(2)]
        positions = [outer[u] if u in outer else tuple(solutions[axis][index[u]] for axis in range(2))
                     for u in range(n)]
        encoded = [[str(x), str(y)] for x, y in positions]
        try:
            graph_check_positions(edges, rotation, encoded, boundary)
        except ValueError:
            continue
        return encoded, boundary
    raise ValueError("UNKNOWN: no certified rational barycentric drawing found for this rotation")


def graph_build_planar_witness(n, edges, result):
    rotation, crossings = result
    orders = [[i for i, pair in enumerate(crossings) if e in pair] for e in range(len(edges))]
    positions, outer_face = graph_tutte_positions(rotation)
    witness = {"crossings": crossings, "edge_crossing_orders": orders,
               "rotation": rotation, "claimed_crossings": len(crossings),
               "positions": positions, "outer_face": outer_face}
    graph_planarization(n, edges, witness)
    return witness


def graph_best_surface_rotation(n, edges, genus, automorphisms):
    best = None
    best_order = -1
    for rotation in graph_rotation_candidates(n, edges, genus):
        order = sum(graph_preserves_rotation(p, rotation) for p in automorphisms)
        if order > best_order:
            best, best_order = rotation, order
    return best


def synthesize_graph(n, edges, colors=None, graph_id="anonymous", crossing_budget=4):
    """Exact bounded producer for any connected finite simple input graph.

    A success proves minimum crossing number and orientable genus.  This
    implementation searches drawings whose crossed edge pairs form a matching;
    those witnesses give unconditional upper bounds.  Exhaustive lower proofs
    using that search are permitted only after the girth bound proves skewness
    at least the number of crossings under consideration.  Uncovered inputs
    return an explicit UNKNOWN record rather than an unproved minimum.
    """
    edges = sorted([sorted(list(e)) for e in edges])
    graph_validate(n, edges)
    if colors is not None:
        graph_require(type(colors) is list and len(colors) == n and all(type(x) is int for x in colors),
                      "colors must be a list of integer vertex types")
    graph_require(type(crossing_budget) is int and 0 <= crossing_budget <= 4, "crossing budget must lie in [0,4]")
    if any(len(row) > 4 for row in graph_adjacency(n, edges)) or n > 16:
        return {"status": "UNKNOWN", "reason": "finite search budget: n<=16 and maximum degree<=4", "n": n, "edges": edges}
    automorphisms = graph_automorphisms(n, edges)
    genus_lower = graph_genus_lower_bound(n, edges)
    surface_rotation = graph_best_surface_rotation(n, edges, genus_lower, automorphisms)
    if surface_rotation is None:
        return {"status": "UNKNOWN", "reason": "girth genus lower bound is not attained by the enumerated rotations",
                "genus_lower_bound": genus_lower, "n": n, "edges": edges}
    lower_value = graph_girth_lower_bound(n, edges)
    girth = graph_girth(n, edges)
    lower = {"method": "girth-deletion", "girth": girth, "value": lower_value}
    selected = None
    if lower_value == 0:
        plane = next(graph_rotation_candidates(n, edges), None)
        if plane is not None:
            selected = (plane, [])
    else:
        for crossings in range(lower_value, min(crossing_budget, lower_value + 1) + 1):
            result, audit = graph_matching_search(n, edges, crossings, automorphisms)
            if result is not None:
                selected = result
                break
            if crossings != lower_value or crossings > 3:
                break
            try:
                exhaustive_audit = dict(graph_matching_absence_cached(n, tuple(map(tuple, edges)), crossings))
            except ValueError as error:
                return {"status": "UNKNOWN", "reason": str(error), "n": n, "edges": edges}
            lower = {"method": "exhaustive-matching-extension", "girth": girth,
                     "value": crossings + 1, "audit": exhaustive_audit}
    if selected is None:
        return {"status": "UNKNOWN", "reason": "no matching-crossing witness within the declared budget",
                "crossing_lower_bound": lower["value"], "n": n, "edges": edges}
    try:
        planar = graph_build_planar_witness(n, edges, selected)
    except ValueError as error:
        return {"status": "UNKNOWN", "reason": str(error), "n": n, "edges": edges}
    planar_edges, paths = graph_planarization(n, edges, planar)
    positions = graph_check_positions(planar_edges, planar["rotation"], planar["positions"], planar["outer_face"])
    plane_group, surface_group, isometries = graph_visual_symmetries(n, edges, planar, surface_rotation, automorphisms, positions)
    certificate = {"kind": "graph", "id": graph_id, "n": n, "edges": edges,
                   "planar": planar, "surface": {"rotation": surface_rotation, "genus": genus_lower},
                   "lower_bound": lower,
                   "symmetry": {"ambient_group": "cellular-map homeomorphisms, allowing global orientation reversal; plane maps fix the outer face",
                                "automorphisms": automorphisms,
                                "plane_automorphisms": plane_group,
                                "surface_automorphisms": surface_group,
                                "plane_euclidean_isometries": isometries}}
    if colors is not None:
        certificate["vertex_colors"] = colors
        typed = graph_automorphisms(n, edges, colors)
        typed_set = set(map(tuple, typed))
        certificate["symmetry"]["color_preserving_automorphisms"] = typed
        certificate["symmetry"]["color_preserving_plane_automorphisms"] = [p for p in plane_group if tuple(p) in typed_set]
        certificate["symmetry"]["color_preserving_surface_automorphisms"] = [p for p in surface_group if tuple(p) in typed_set]
    verify_graph(certificate)
    return certificate


def graph_control_inputs():
    complete4 = [[u, v] for u in range(4) for v in range(u + 1, 4)]
    complete5 = [[u, v] for u in range(5) for v in range(u + 1, 5)]
    bipartite33 = [[u, v] for u in range(3) for v in range(3, 6)]
    fano_lines = sorted({tuple(sorted((a, b, a ^ b))) for a in range(1, 8) for b in range(1, 8) if a != b})
    heawood = sorted([[p - 1, 7 + j] for j, line in enumerate(fano_lines) for p in line])
    mobius_kantor = sorted({tuple(sorted(e)) for i in range(8)
                           for e in ((i, (i + 1) % 8), (i, i + 8), (i + 8, 8 + (i + 3) % 8))})
    return [("K4", 4, complete4, None), ("K5", 5, complete5, None),
            ("K33", 6, bipartite33, [0] * 3 + [1] * 3),
            ("Heawood", 14, heawood, [0] * 7 + [1] * 7),
            ("MobiusKantor", 16, [list(e) for e in mobius_kantor],
             [i % 2 for i in range(8)] + [1 - i % 2 for i in range(8)])]


def graph_generate_controls():
    certificates = []
    for name, n, edges, colors in graph_control_inputs():
        certificate = synthesize_graph(n, edges, colors, graph_id=name)
        graph_require(certificate.get("status") != "UNKNOWN", "mandatory control synthesis failed: " + name)
        if name == "K4":
            result, audit = graph_matching_search(n, edges, 1, graph_automorphisms(n, edges))
            graph_require(result is not None, "one-crossing eliminable K4 witness missing")
            certificate["incidental_example"] = graph_build_planar_witness(n, edges, result)
        verify_graph(certificate)
        certificates.append(certificate)
    return {"schema": "Q63.graph.v1", "certificates": certificates}


def graph_main(argv=None):
    parser = graph_argparse.ArgumentParser(description="Exact graph drawing and surface certificate producer")
    parser.add_argument("--input", type=graph_pathlib.Path, help="JSON containing n, edges, optional vertex_colors and id")
    parser.add_argument("--output", type=graph_pathlib.Path, required=True)
    parser.add_argument("--crossing-budget", type=int, default=4)
    args = parser.parse_args(argv)
    if args.input is None:
        result = graph_generate_controls()
    else:
        source = graph_json.loads(args.input.read_text())
        result = synthesize_graph(source["n"], source["edges"], source.get("vertex_colors"),
                                  source.get("id", "anonymous"), args.crossing_budget)
    args.output.write_text(graph_json.dumps(result, indent=2, sort_keys=True) + "\n")
    if result.get("status") == "UNKNOWN":
        print(graph_json.dumps(result, sort_keys=True))
        return 2
    certificates = result.get("certificates", [result])
    print(graph_json.dumps([verify_graph(c) for c in certificates], indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(graph_main())
