"""Independent mathematical validation for known pre-freeze declarations.

This module imports no encoder or compiler. Its source may be embedded verbatim
in the isolated checker. Graph ranks use graph traversal; fundamental witnesses
use basis exchange rather than the encoder's forest paths and cuts.
"""

from itertools import combinations as _dc_combinations
from itertools import permutations as _dc_permutations
from itertools import product as _dc_product
from fractions import Fraction as _dc_Fraction
import json as _dc_json


def _dc_key(value):
    return _dc_json.dumps(value, sort_keys=True, separators=(",", ":"))


def _dc_require(condition, message):
    if not condition:
        raise ValueError("Mathematical input invalid: " + message)


def _dc_equal(actual, expected, message):
    _dc_require(_dc_key(actual) == _dc_key(expected), message)


def _dc_graph(graph):
    vertices = sorted(graph["vertices"])
    edges = sorted([list(e) for e in graph["edges"]])
    _dc_require(all(isinstance(v, str) for v in vertices) and len(set(vertices)) == len(vertices), "vertex labels")
    _dc_require(all(len(e) == 3 and isinstance(e[0], str) and e[1] in vertices and e[2] in vertices for e in edges), "edge records")
    _dc_require(len({e[0] for e in edges}) == len(edges), "edge IDs")
    return {"vertices": vertices, "edges": edges}


def _dc_parts(graph, selected=None):
    vertices = sorted(graph["vertices"])
    chosen = {e[0] for e in graph["edges"]} if selected is None else set(selected)
    _dc_require(chosen <= {e[0] for e in graph["edges"]}, "unknown rank edge")
    adjacency = {v: set() for v in vertices}
    for edge, u, v in graph["edges"]:
        if edge in chosen:
            adjacency[u].add(v)
            adjacency[v].add(u)
    unseen, result = set(vertices), []
    while unseen:
        todo, reached = [min(unseen)], set()
        while todo:
            vertex = todo.pop()
            if vertex not in reached:
                reached.add(vertex)
                todo.extend(adjacency[vertex] - reached)
        unseen -= reached
        result.append(sorted(reached))
    return sorted(result)


def _dc_rank(graph, selected=None):
    return len(graph["vertices"]) - len(_dc_parts(graph, selected))


def _dc_subsets(ground):
    ground = sorted(ground)
    return [list(xs) for k in range(len(ground) + 1) for xs in _dc_combinations(ground, k)]


def _dc_minor(base, deleted, contracted):
    base = _dc_graph(base)
    ground = {e[0] for e in base["edges"]}
    _dc_require(not set(deleted) & set(contracted) and set(deleted) | set(contracted) <= ground, "minor edge statuses")
    blocks = _dc_parts(base, contracted)
    quotient = {v: f"q{i}" for i, block in enumerate(blocks) for v in block}
    return {"vertices": [f"q{i}" for i in range(len(blocks))],
            "edges": [[e, quotient[u], quotient[v]] for e, u, v in base["edges"] if e not in set(deleted) | set(contracted)],
            "vertexParts": {f"q{i}": block for i, block in enumerate(blocks)}}


def _dc_embedding(graph, certificate):
    graph = _dc_graph(graph)
    incident = {v: [] for v in graph["vertices"]}
    mate, tail = {}, {}
    for edge, u, v in graph["edges"]:
        a, b = edge + ":0", edge + ":1"
        mate[a], mate[b] = b, a
        tail[a], tail[b] = u, v
        incident[u].append(a)
        incident[v].append(b)
    rotations = certificate["rotation"]
    _dc_require(set(rotations) == set(incident), "rotation vertices")
    successor = {}
    for vertex in incident:
        ds = rotations[vertex]
        _dc_equal(sorted(ds), sorted(incident[vertex]), "rotation dart incidence")
        for index, dart in enumerate(ds):
            successor[dart] = ds[(index + 1) % len(ds)]
    unseen, faces = set(mate), []
    while unseen:
        dart = min(unseen)
        face = []
        while dart not in face:
            _dc_require(dart in unseen, "face permutation traversal")
            unseen.remove(dart)
            face.append(dart)
            dart = successor[mate[dart]]
        _dc_require(dart == face[0], "face cycle closes")
        faces.append(face)
    faces.sort()
    parts = _dc_parts(graph)
    membership = {v: i for i, part in enumerate(parts) for v in part}
    face_parts = [membership[tail[face[0]]] for face in faces]
    for vertex in sorted(incident):
        if not incident[vertex]:
            faces.append([])
            face_parts.append(membership[vertex])
    if not graph["vertices"]:
        faces, face_parts = [[]], [-1]
    _dc_equal(certificate["faces"], faces, "face cycles")
    _dc_equal(certificate["faceComponents"], face_parts, "face connected part")
    _dc_equal(certificate["components"], parts, "graph connected parts")
    _dc_require(not graph["vertices"] or len(graph["vertices"]) - len(graph["edges"]) + len(faces) == 2 * len(parts), "nonzero rotation genus")
    _dc_require(certificate["globalFaceCount"] == (len(faces) - len(parts) + 1 if graph["vertices"] else 1), "global face count")
    return faces, face_parts


def _dc_dual(graph, certificate):
    graph = _dc_graph(graph)
    faces, face_parts = _dc_embedding(graph, certificate)
    first = {part: face_parts.index(part) for part in set(face_parts)}
    outer = set(first.values())
    face_vertex, count = {}, 1
    for i in range(len(faces)):
        if i in outer:
            face_vertex[i] = "f0"
        else:
            face_vertex[i] = f"f{count}"
            count += 1
    dart_vertex = {dart: face_vertex[i] for i, face in enumerate(faces) for dart in face}
    return {"vertices": [f"f{i}" for i in range(count)],
            "edges": [[e, dart_vertex[e + ":0"], dart_vertex[e + ":1"]] for e, _, _ in graph["edges"]]}


def _dc_fundamental(graph, forest=None):
    graph = _dc_graph(graph)
    ground = sorted(e[0] for e in graph["edges"])
    rank = _dc_rank(graph)
    if forest is None:
        forest = list(next(xs for xs in _dc_combinations(ground, rank) if _dc_rank(graph, xs) == rank))
    else:
        forest = sorted(forest)
    _dc_require(len(forest) == rank and _dc_rank(graph, forest) == rank, "spanning forest basis")
    outside = sorted(set(ground) - set(forest))
    exchange = {(t, e) for t in forest for e in outside
                if _dc_rank(graph, (set(forest) - {t}) | {e}) == rank}
    return {"forest": forest,
            "cycles": {e: sorted([e] + [t for t in forest if (t, e) in exchange]) for e in outside},
            "cuts": {t: sorted([t] + [e for e in outside if (t, e) in exchange]) for t in forest}}


def _dc_graph_features(graph, ground, deleted=(), contracted=()):
    parts = graph.get("vertexParts", {vertex: [vertex] for vertex in graph["vertices"]})
    endpoints = {e: sorted([parts[u], parts[v]]) for e, u, v in graph["edges"]}
    return {f"edge:{e}": {"endpoints": endpoints.get(e),
                            "status": "deleted" if e in deleted else "contracted" if e in contracted else "present"}
            for e in ground}


def _dc_witness_features(data, ground):
    return {**{f"cycle:{e}": data["cycles"].get(e) for e in ground},
            **{f"cut:{e}": data["cuts"].get(e) for e in ground}}


def _dc_vsub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _dc_cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _dc_segment_intersections(a, b, c, d, permitted):
    """Use exact line-intersection parameters, independently of encoder tests."""
    u, v, w = _dc_vsub(b, a), _dc_vsub(d, c), _dc_vsub(c, a)
    denominator = _dc_cross(u, v)
    if denominator:
        t, s = _dc_cross(w, v) / denominator, _dc_cross(w, u) / denominator
        if 0 <= t <= 1 and 0 <= s <= 1:
            point = (a[0] + t * u[0], a[1] + t * u[1])
            _dc_require(point in permitted, "unintended polyline intersection")
        return
    if _dc_cross(w, u):
        return
    axis = 0 if u[0] else 1
    lower = max(min(a[axis], b[axis]), min(c[axis], d[axis]))
    upper = min(max(a[axis], b[axis]), max(c[axis], d[axis]))
    if lower > upper:
        return
    _dc_require(lower == upper, "overlapping polyline segments")
    t = (lower - a[axis]) / u[axis]
    point = (a[0] + t * u[0], a[1] + t * u[1])
    _dc_require(point in permitted, "undeclared polyline contact")


def _dc_check_route_geometry(graph, vertices, routes):
    _dc_require(set(vertices) == set(graph["vertices"]) and all(len(p) == 2 for p in vertices.values()), "drawing vertex coordinates")
    _dc_require(len(set(vertices.values())) == len(vertices), "distinct drawn vertices")
    endpoints = {e: (u, v) for e, u, v in graph["edges"]}
    _dc_require(set(routes) == set(endpoints), "drawing edge set")
    for e, (u, v) in endpoints.items():
        path = routes[e]
        _dc_require(len(path) >= (4 if u == v else 2) and all(len(p) == 2 for p in path), "polyline arity")
        _dc_require(path[0] == vertices[u] and path[-1] == vertices[v], "polyline graph endpoints")
        segments = list(zip(path, path[1:]))
        _dc_require(all(a != b for a, b in segments), "zero-length route segment")
        for a, b in segments:
            direction = _dc_vsub(b, a)
            for vertex, point in vertices.items():
                if vertex in (u, v):
                    continue
                delta = _dc_vsub(point, a)
                if _dc_cross(direction, delta) == 0:
                    axis = 0 if direction[0] else 1
                    parameter = delta[axis] / direction[axis]
                    _dc_require(not 0 <= parameter <= 1, "edge passes through an unrelated vertex")
        for i, (a, b) in enumerate(segments):
            for j in range(i + 1, len(segments)):
                allowed = {b} if j == i + 1 else {vertices[u]} if u == v and i == 0 and j == len(segments) - 1 else set()
                _dc_segment_intersections(a, b, *segments[j], allowed)
    for e, f in _dc_combinations(sorted(routes), 2):
        allowed = {vertices[v] for v in set(endpoints[e]) & set(endpoints[f])}
        for a, b in zip(routes[e], routes[e][1:]):
            for c, d in zip(routes[f], routes[f][1:]):
                _dc_segment_intersections(a, b, c, d, allowed)


def _dc_plane_scene(graph, scene, marks):
    graph = _dc_graph(graph)
    geometry = scene["geometry"]
    vertices = {v: tuple(_dc_Fraction(x) for x in p) for v, p in geometry["vertices"].items()}
    routes = {e: [tuple(_dc_Fraction(x) for x in p) for p in path] for e, path in geometry["edges"].items()}
    _dc_check_route_geometry(graph, vertices, routes)
    scale = _dc_Fraction(scene["projection"]["scale"])
    offset = tuple(_dc_Fraction(x) for x in scene["projection"]["offset"])
    _dc_require(scale > 0 and len(offset) == 2, "positive rational scene projection")

    def projected(point):
        return tuple(_dc_Fraction(str(round(float(scale * x + d), 5))) for x, d in zip(point, offset))

    nodes = scene["nodes"]
    _dc_require(all(node["tag"] in ("polyline", "circle", "text", "rect") for node in nodes), "graph scene primitive whitelist")
    _dc_require(all("mark" not in node or node["mark"] in marks for node in nodes), "scene uses local declared marks")
    polylines = [node for node in nodes if node["tag"] == "polyline"]
    _dc_require(len(polylines) == len(routes) and {node.get("mark") for node in polylines} == {"edge:" + e for e in routes}, "one marked SVG polyline per graph edge")
    rendered_routes = {}
    for node in polylines:
        edge = node["mark"][5:]
        actual = [tuple(_dc_Fraction(x) for x in point.split(",")) for point in node["attrs"]["points"].split()]
        _dc_require(actual == [projected(p) for p in routes[edge]], "SVG polyline agrees with checked rational route")
        _dc_require(all(0 <= p[0] <= scene["width"] and 0 <= p[1] <= scene["height"] for p in actual), "SVG route bounds")
        rendered_routes[edge] = actual
    circles = [node for node in nodes if node["tag"] == "circle"]
    _dc_require(len(circles) == len(vertices) and {node.get("vertex") for node in circles} == set(vertices), "one SVG circle per vertex")
    rendered_vertices = {}
    for node in circles:
        attrs = node["attrs"]
        point = (_dc_Fraction(str(attrs["cx"])), _dc_Fraction(str(attrs["cy"])))
        _dc_require(point == projected(vertices[node["vertex"]]) and _dc_Fraction(str(attrs["r"])) > 0, "SVG vertex circle agrees with geometry")
        rendered_vertices[node["vertex"]] = point
    _dc_check_route_geometry(graph, rendered_vertices, rendered_routes)
    labels = [node for node in nodes if node["tag"] == "text" and "vertex" in node]
    _dc_require(len(labels) == len(vertices) and {node["vertex"] for node in labels} == set(vertices), "one SVG vertex label")
    _dc_require(all(node["text"] == node["vertex"] for node in labels), "SVG vertex label identity")


def _dc_cycle_cut_scene(data, scene, marks):
    rows = [("cycle:" + e, "C(" + e + ")", values) for e, values in sorted(data["cycles"].items())]
    rows += [("cut:" + e, "D(" + e + ")", values) for e, values in sorted(data["cuts"].items())]
    ground = sorted(m[6:] for m in marks if m.startswith("cycle:"))
    observations = {mark: set(values) for mark, _, values in rows}
    nodes = scene["nodes"]
    _dc_require(all(node["tag"] in ("rect", "text", "circle") for node in nodes), "cycle/cut scene primitives")
    _dc_require(all("mark" not in node or node["mark"] in marks for node in nodes), "cycle/cut local marks")
    circles = [node for node in nodes if node["tag"] == "circle"]
    required = {(mark, edge) for mark in observations for edge in ground}
    _dc_require(len(circles) == len(required) and {(node.get("mark"), node.get("edge")) for node in circles} == required, "complete SVG cycle/cut incidence matrix")
    for node in circles:
        member = node["edge"] in observations[node["mark"]]
        _dc_require(node["attrs"]["fill"] == ("#1d4ed8" if member else "#cbd5e1"), "SVG witness incidence color")
        _dc_require(_dc_Fraction(str(node["attrs"]["r"])) == (_dc_Fraction(7, 2) if member else _dc_Fraction(3, 2)), "SVG witness incidence radius")
    texts = [node for node in nodes if node["tag"] == "text" and "mark" in node]
    _dc_require({(node["mark"], node["text"]) for node in texts} == {(mark, label) for mark, label, _ in rows}, "SVG cycle/cut row labels")


def _dc_graph_scenes(world, missing=()):
    missing = set(missing)
    for pane_index, pane in enumerate(world["panes"]):
        _dc_require(len(pane["scenes"]) == len(pane["targets"]), "one scene slot per declared target")
        for target, scene in zip(pane["targets"], pane["scenes"]):
            if (pane_index, _dc_key(target)) in missing:
                _dc_require(scene is None, "nonplanar target has no plane scene")
            elif pane_index < 2:
                _dc_require(isinstance(scene, dict), "feasible graph target has a scene")
                _dc_plane_scene(target, scene, pane["marks"])
            else:
                _dc_cycle_cut_scene(target, scene, pane["marks"])


def _dc_nonplanarity(graph, witness):
    graph = _dc_graph(graph)
    kind = witness["kind"]
    _dc_require(kind in ("K5", "K33"), "forbidden minor kind")
    branches, trees = witness["branchSets"], witness["branchTrees"]
    _dc_require(len(branches) == (5 if kind == "K5" else 6) and len(trees) == len(branches), "minor branch count")
    flattened = [v for branch in branches for v in branch]
    _dc_require(all(branches) and len(set(flattened)) == len(flattened) and set(flattened) <= set(graph["vertices"]), "disjoint nonempty branches")
    edges = {e: (u, v) for e, u, v in graph["edges"]}
    for branch, tree in zip(branches, trees):
        _dc_require(len(set(tree)) == len(tree) == len(branch) - 1 and all(e in edges for e in tree), "branch tree edge count")
        _dc_require(all(set(edges[e]) <= set(branch) for e in tree), "branch tree incidence")
        branch_graph = {"vertices": branch, "edges": [[e, *edges[e]] for e in tree]}
        _dc_require(len(_dc_parts(branch_graph)) == 1, "connected minor branch")
    required = set(_dc_combinations(range(5), 2)) if kind == "K5" else set(_dc_product(range(3), range(3, 6)))
    connections = witness["connectingEdges"]
    _dc_require(len(connections) == len(required) and {(a, b) for a, b, e in connections} == required, "forbidden minor adjacency")
    _dc_require(len({e for a, b, e in connections}) == len(connections), "distinct connecting edges")
    for a, b, e in connections:
        _dc_require(e in edges, "connecting edge exists")
        u, v = edges[e]
        _dc_require((u in branches[a] and v in branches[b]) or (v in branches[a] and u in branches[b]), "connecting edge incidence")


def _dc_permutation(world, n):
    _dc_require(n in (3, 4), "permutation order")
    expected = set(_dc_permutations(range(n)))
    seen = set()
    for state in world["states"]:
        matrix, wiring, cycle_view = state["views"]
        p = tuple(wiring["permutation"])
        _dc_require(p in expected and p not in seen, "permutation enumeration")
        seen.add(p)
        _dc_equal(matrix, {"matrix": [[int(p[i] == j) for j in range(n)] for i in range(n)]}, "permutation matrix")
        cycles, used = [], set()
        for start in range(n):
            if start in used:
                continue
            cycle, current = [start], p[start]
            while current != start:
                _dc_require(current not in used and current not in cycle, "cycle traversal")
                cycle.append(current)
                current = p[current]
            used.update(cycle)
            cycles.append(cycle)
        _dc_equal(cycle_view, {"cycles": cycles}, "full cycles include fixed points")
        observations = [{f"cell:{i}:{j}": int(p[i] == j) for i in range(n) for j in range(n)},
                        {f"wire:{i}": p[i] for i in range(n)}, {f"arc:{i}": p[i] for i in range(n)}]
        _dc_equal(state["features"], observations, "permutation mark observations")
    _dc_require(seen == expected, "complete symmetric group")


def _dc_evaluate(word, n):
    values = list(range(n))
    for j in word:
        _dc_require(type(j) is int and 1 <= j < n, "swap generator")
        values[j - 1:j + 1] = values[j - 1:j + 1][::-1]
    return tuple(values)


def _dc_histories(world, n):
    _dc_require(n in (3, 4), "history order")
    length_bound = n * (n - 1) // 2
    expected = set()
    for length in range(length_bound + 1):
        for word in _dc_product(range(1, n), repeat=length):
            p = _dc_evaluate(word, n)
            inversions = sum(p[i] > p[j] for i in range(n) for j in range(i + 1, n))
            if inversions == length:
                expected.add(word)
    seen = set()
    for state in world["states"]:
        history, endpoint = state["views"]
        word = tuple(history["word"])
        _dc_require(word in expected and word not in seen and history["n"] == n, "reduced history enumeration")
        seen.add(word)
        p = _dc_evaluate(word, n)
        _dc_equal(endpoint, {"permutation": list(p)}, "evaluated reduced word")
        observations = [{f"step:{i}": word[i] if i < len(word) else None for i in range(length_bound)},
                        {f"wire:{i}": p[i] for i in range(n)}]
        _dc_equal(state["features"], observations, "history/endpoint mark observations")
    _dc_require(seen == expected, "complete reduced-word domain")
    by_word = {tuple(s["views"][0]["word"]): s["id"] for s in world["states"]}
    reversal = next((g for g in world["group"] if g["id"] == "diagram_reversal"), None)
    _dc_require(reversal is not None, "diagram automorphism is declared")
    _dc_equal(reversal["stateAction"], {sid: by_word[tuple(n - j for j in word)] for word, sid in by_word.items()}, "diagram automorphism on words")


def _dc_graph_minors(world, math):
    base = _dc_graph(math["baseGraph"])
    dual_base = _dc_dual(base, math["embedding"])
    _dc_equal(math["baseDual"], dual_base, "base geometric dual")
    ground = sorted(e[0] for e in base["edges"])
    expected_statuses = {((), ())} | {((e,), ()) for e in ground} | {((), (e,)) for e in ground}
    seen_statuses = set()
    state_ids = {s["id"] for s in world["states"]}
    _dc_require(state_ids == set(math["minorOperations"]), "minor evidence states")
    for state in world["states"]:
        evidence = math["minorOperations"][state["id"]]
        deleted, contracted = evidence["deleted"], evidence["contracted"]
        status = (tuple(sorted(deleted)), tuple(sorted(contracted)))
        _dc_require(status in expected_statuses and status not in seen_statuses, "one-edge minor enumeration")
        seen_statuses.add(status)
        primal = _dc_minor(base, deleted, contracted)
        dual = _dc_minor(dual_base, contracted, deleted)
        primal["minor"] = {"deleted": deleted, "contracted": contracted}
        dual["minor"] = {"deleted": contracted, "contracted": deleted}
        _dc_equal(state["views"][0], primal, "primal deletion/contraction")
        _dc_equal(state["views"][1], dual, "dual contraction/deletion")
        _dc_embedding(primal, evidence["primalEmbedding"])
        active = {e[0] for e in primal["edges"]}
        rank_primal, rank_dual = [], []
        for subset in _dc_subsets(active):
            rp, rd = _dc_rank(primal, subset), _dc_rank(dual, subset)
            rank_primal.append([subset, rp])
            rank_dual.append([subset, rd])
            _dc_require(rd == len(subset) + _dc_rank(primal, active - set(subset)) - _dc_rank(primal), "cycle-matroid dual rank identity")
        _dc_equal(evidence["primalRanks"], rank_primal, "primal rank table")
        _dc_equal(evidence["dualRanks"], rank_dual, "dual rank table")
        data = _dc_fundamental(primal)
        data["minor"] = {"deleted": deleted, "contracted": contracted}
        dual_data = _dc_fundamental(dual, active - set(data["forest"]))
        _dc_equal(state["views"][2], data, "fundamental primal cycle/cut pane")
        _dc_equal(evidence["dualForest"], dual_data, "complementary dual forest")
        _dc_equal(data["cycles"], dual_data["cuts"], "primal cycles equal dual cuts")
        _dc_equal(data["cuts"], dual_data["cycles"], "primal cuts equal dual cycles")
        _dc_equal(state["features"], [_dc_graph_features(primal, ground, deleted, contracted),
                                      _dc_graph_features(dual, ground, contracted, deleted),
                                      _dc_witness_features(data, ground)], "graph/witness mark observations")
    _dc_require(seen_statuses == expected_statuses, "complete one-edge minor domain")
    _dc_graph_scenes(world)


def _dc_boundary(world, math):
    base, ambient = _dc_graph(math["baseGraph"]), _dc_graph(math["ambientGraph"])
    dual = _dc_dual(base, math["embedding"])
    _dc_nonplanarity(ambient, math["witness"])
    _dc_equal(base["vertices"], ambient["vertices"], "boundary vertex set")
    base_edges, ambient_edges = {tuple(e) for e in base["edges"]}, {tuple(e) for e in ambient["edges"]}
    _dc_require(base_edges < ambient_edges and len(ambient_edges - base_edges) == 1, "one forbidden edge added")
    _dc_require(len(world["states"]) == 1, "boundary coupled domain")
    state = world["states"][0]
    data = _dc_fundamental(base)
    _dc_equal(_dc_graph(state["views"][0]), base, "boundary primal graph")
    _dc_equal(state["views"][1], dual, "boundary geometric dual")
    _dc_equal(state["views"][2], data, "boundary fundamental witnesses")
    missing = next(iter(ambient_edges - base_edges))[0]
    ground = sorted(e[0] for e in ambient["edges"])
    _dc_equal(state["features"], [_dc_graph_features(base, ground, [missing]),
                                  _dc_graph_features(dual, ground, [missing]),
                                  _dc_witness_features(data, ground)], "boundary mark observations")
    _dc_require(len(world["panes"][0]["targets"]) == 2, "boundary ambient targets")
    _dc_require({_dc_key(_dc_graph(v)) for v in world["panes"][0]["targets"]} == {_dc_key(base), _dc_key(ambient)}, "boundary target graphs")
    diagnostics = [d for d in world.get("diagnostics", []) if d["pane"] == 0 and _dc_graph(d["target"]) == ambient]
    _dc_require(len(diagnostics) == 1 and diagnostics[0]["law"] == "planarity_for_geometric_dual", "named planarity diagnostic")
    _dc_nonplanarity(ambient, diagnostics[0]["witness"])
    _dc_graph_scenes(world, [(0, _dc_key(diagnostics[0]["target"]))])


def _dc_law_bindings(world, kind):
    """Bind reserved law names to predicates, independently of encoder metadata."""
    if kind == "permutation":
        expected = {
            "bijective_matching": {"kind": "pane_grammar", "pane": 0},
            "endpoint_bijection": {"kind": "pane_grammar", "pane": 1},
            "full_labeled_cycles": {"kind": "pane_grammar", "pane": 2},
            "matrix_wire_consistency": {"kind": "projection_membership", "panes": [0, 1]},
            "wire_cycle_consistency": {"kind": "projection_membership", "panes": [1, 2]},
        }
    elif kind == "reduced_words":
        expected = {
            "reduced_word_grammar": {"kind": "pane_grammar", "pane": 0},
            "endpoint_bijection": {"kind": "pane_grammar", "pane": 1},
            "word_evaluation_consistency": {"kind": "projection_membership", "panes": [0, 1]},
        }
    else:
        expected = {
            "abstract_graph_grammar": {"kind": "pane_grammar", "pane": 0},
            "dual_graph_grammar": {"kind": "pane_grammar", "pane": 1},
            "forest_witness_grammar": {"kind": "pane_grammar", "pane": 2},
            "dual_cycle_matroid_consistency": {"kind": "projection_membership", "panes": [0, 1]},
            "fundamental_witness_consistency": {"kind": "projection_membership", "panes": [0, 2]},
        }
        if kind == "plane_graph_minors":
            expected.update({
                "declared_finite_minor_family_primal": {"kind": "projection_membership", "panes": [0]},
                "declared_finite_minor_family_dual": {"kind": "projection_membership", "panes": [1]},
            })
        elif kind == "planarity_boundary":
            expected["planarity_for_geometric_dual"] = {"kind": "projection_membership", "panes": [0]}
        else:
            raise ValueError("No reserved law bindings for unknown mathematical domain")
    declarations = world["laws"]
    _dc_require(len(declarations) == len(expected) and {law["id"] for law in declarations} == set(expected),
                "complete distinct reserved law IDs for known domain")
    for law in declarations:
        binding = {field: law[field] for field in ("kind", "pane", "panes") if field in law}
        _dc_equal(binding, expected[law["id"]], "reserved law predicate binding: " + law["id"])


def validate_mathematics(world):
    """Reject false known-domain evidence; do not claim proofs for unseen domains."""
    math = world.get("mathematics", {})
    kind = math.get("kind")
    if kind not in ("permutation", "reduced_words", "plane_graph_minors", "planarity_boundary"):
        return {"kind": kind, "verified": False, "scope": "declared-relation-only"}
    try:
        _dc_law_bindings(world, kind)
        if kind == "permutation":
            _dc_permutation(world, math["n"])
        elif kind == "reduced_words":
            _dc_histories(world, math["n"])
        elif kind == "plane_graph_minors":
            _dc_graph_minors(world, math)
        else:
            _dc_boundary(world, math)
        for index, pane in enumerate(world["panes"]):
            expected = {_dc_key(s["views"][index]) for s in world["states"]}
            if kind == "planarity_boundary" and index == 0:
                expected.add(_dc_key(math["ambientGraph"]))
            actual = {_dc_key(v) for v in pane["targets"]}
            _dc_require(actual == expected, "exact known-domain native target grammar")
        return {"kind": kind, "verified": True, "scope": "independently-recomputed-mathematics"}
    except (KeyError, TypeError, IndexError, StopIteration, ZeroDivisionError) as error:
        raise ValueError("Malformed mathematical input: " + str(error)) from error
