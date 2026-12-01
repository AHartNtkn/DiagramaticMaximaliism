"""Finite mathematical specifications for the unforked Q73 table compiler.

Every visual mark has a mathematical observation.  No cross-pane dependency
table is supplied.  The graph procedures are finite exhaustive algorithms, not
calls to a graph library or precomputed planarity labels.
"""

from itertools import combinations, permutations, product
from fractions import Fraction
from math import atan2, gcd
import json


def _key(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _unique(values):
    result, seen = [], set()
    for value in values:
        key = _key(value)
        if key not in seen:
            seen.add(key)
            result.append(value)
    return result


def subsets(values):
    values = sorted(values)
    for size in range(len(values) + 1):
        yield from combinations(values, size)


def _finish(world):
    for i, pane in enumerate(world["panes"]):
        pane["targets"] = _unique([s["views"][i] for s in world["states"]] + pane.get("targets", []))
    if "group" not in world:
        world["group"] = [{
            "id": "identity",
            "stateAction": {s["id"]: s["id"] for s in world["states"]},
            "viewAction": [[[v, v] for v in p["targets"]] for p in world["panes"]],
            "markAction": [{m: m for m in p["marks"]} for p in world["panes"]],
        }]
    world["distance"] = {"kind": "discrete"}
    return world


def permutation_cycles(p):
    """Full disjoint cycles, including fixed points; each starts at its least label."""
    unseen, result = set(range(len(p))), []
    while unseen:
        start = min(unseen)
        cycle, current = [], start
        while current in unseen:
            cycle.append(current)
            unseen.remove(current)
            current = p[current]
        if current != start:
            raise ValueError("argument is not a permutation")
        result.append(cycle)
    return result


def cycles_to_permutation(cycles, n):
    result, seen = [None] * n, set()
    for cycle in cycles:
        if not cycle:
            raise ValueError("empty cycle")
        for a, b in zip(cycle, cycle[1:] + cycle[:1]):
            if a not in range(n) or b not in range(n) or a in seen:
                raise ValueError("cycles must partition all permutation labels")
            seen.add(a)
            result[a] = b
    if seen != set(range(n)):
        raise ValueError("fixed points must be explicit")
    return tuple(result)


def matrix_to_permutation(matrix):
    n = len(matrix)
    if any(len(row) != n or any(x not in (0, 1) for x in row) or sum(row) != 1 for row in matrix):
        raise ValueError("matrix is not a permutation matrix")
    if any(sum(matrix[i][j] for i in range(n)) != 1 for j in range(n)):
        raise ValueError("matrix columns do not sum to one")
    return tuple(row.index(1) for row in matrix)


def _permutation_views(p):
    n = len(p)
    return [
        {"matrix": [[int(p[i] == j) for j in range(n)] for i in range(n)]},
        {"permutation": list(p)},
        {"cycles": permutation_cycles(p)},
    ]


def _permutation_id(p):
    return "p" + "_".join(map(str, p))


def _conjugate(p, g):
    result = [0] * len(p)
    for i in range(len(p)):
        result[g[i]] = g[p[i]]
    return tuple(result)


def build_permutation_world(n):
    if n not in (3, 4):
        raise ValueError("the certified permutation fixtures are S3 and S4")
    ps = list(permutations(range(n)))
    panes = [
        {"id": "matrix", "label": "Permutation matrix", "kind": "matrix",
         "marks": [f"cell:{i}:{j}" for i in range(n) for j in range(n)]},
        {"id": "wiring", "label": "Endpoint wiring", "kind": "wiring",
         "marks": [f"wire:{i}" for i in range(n)]},
        {"id": "cycles", "label": "Full cycles", "kind": "cycles",
         "marks": [f"arc:{i}" for i in range(n)]},
    ]
    states = [{
        "id": _permutation_id(p), "label": " ".join(str(x + 1) for x in p),
        "views": _permutation_views(p),
        "features": [
            {f"cell:{i}:{j}": int(p[i] == j) for i in range(n) for j in range(n)},
            {f"wire:{i}": p[i] for i in range(n)},
            {f"arc:{i}": p[i] for i in range(n)},
        ],
    } for p in ps]
    interventions = []
    for p in ps:
        for i, j in combinations(range(n), 2):
            q = list(p)
            q[i], q[j] = q[j], q[i]
            for pane in range(3):
                interventions.append({"pane": pane, "from": _permutation_id(p), "to": _permutation_id(q)})
    world = _finish({
        "id": f"permutation_s{n}", "title": f"S{n}: matrix / wiring / full cycles",
        "panes": panes, "states": states, "interventions": interventions,
        "mathematics": {"kind": "permutation", "n": n},
        "laws": [
            {"id": "bijective_matching", "kind": "pane_grammar", "pane": 0,
             "description": "Declared matrix grammar: one 1 in every row and column."},
            {"id": "endpoint_bijection", "kind": "pane_grammar", "pane": 1,
             "description": "Declared wiring grammar: a bijection of all labels."},
            {"id": "full_labeled_cycles", "kind": "pane_grammar", "pane": 2,
             "description": "Declared cycle grammar: disjoint full labeled cycles, including fixed points."},
            {"id": "matrix_wire_consistency", "kind": "projection_membership", "panes": [0, 1],
             "description": "Matrix row endpoints equal the wiring permutation."},
            {"id": "wire_cycle_consistency", "kind": "projection_membership", "panes": [1, 2],
             "description": "Wiring endpoints equal the successors in full cycles."},
        ],
        "domain": f"All {len(ps)} labeled permutations; all pair transpositions are legal interventions.",
    })
    world["group"] = [{
        "id": "relabel_" + "_".join(map(str, g)),
        "stateAction": {_permutation_id(p): _permutation_id(_conjugate(p, g)) for p in ps},
        "viewAction": [[[_permutation_views(p)[i], _permutation_views(_conjugate(p, g))[i]] for p in ps]
                       for i in range(3)],
        "markAction": [
            {f"cell:{i}:{j}": f"cell:{g[i]}:{g[j]}" for i in range(n) for j in range(n)},
            {f"wire:{i}": f"wire:{g[i]}" for i in range(n)},
            {f"arc:{i}": f"arc:{g[i]}" for i in range(n)},
        ],
    } for g in ps]
    return world


def evaluate_word(word, n):
    p = list(range(n))
    for generator in word:
        if generator not in range(1, n):
            raise ValueError("adjacent transposition index out of range")
        p[generator - 1], p[generator] = p[generator], p[generator - 1]
    return tuple(p)


def reduced_words(n):
    result = []

    def visit(word, p):
        result.append((word, p))
        for i in range(n - 1):
            if p[i] < p[i + 1]:
                q = list(p)
                q[i], q[i + 1] = q[i + 1], q[i]
                visit(word + (i + 1,), tuple(q))

    visit((), tuple(range(n)))
    return result


def _word_id(word):
    return "empty" if not word else "w" + "_".join(map(str, word))


def build_history_world(n):
    if n not in (3, 4):
        raise ValueError("the certified history fixtures are S3 and S4")
    histories = reduced_words(n)
    max_length = n * (n - 1) // 2
    panes = [
        {"id": "history", "label": "Reduced adjacent-swap history", "kind": "history",
         "marks": [f"step:{i}" for i in range(max_length)]},
        {"id": "endpoint", "label": "Evaluated permutation", "kind": "wiring",
         "marks": [f"wire:{i}" for i in range(n)]},
    ]
    states = [{
        "id": _word_id(word), "label": "empty" if not word else " ".join(map(str, word)),
        "views": [{"word": list(word), "n": n}, {"permutation": list(p)}],
        "features": [
            {f"step:{i}": word[i] if i < len(word) else None for i in range(max_length)},
            {f"wire:{i}": p[i] for i in range(n)},
        ],
    } for word, p in histories]
    world = _finish({
        "id": f"history_s{n}", "title": f"S{n}: reduced history / endpoint",
        "panes": panes, "states": states,
        "domain": f"All {len(histories)} reduced adjacent-transposition words in S{n}; complete pane edit relation.",
        "mathematics": {"kind": "reduced_words", "n": n},
        "laws": [
            {"id": "reduced_word_grammar", "kind": "pane_grammar", "pane": 0,
             "description": "Declared word grammar: adjacent swaps with length equal to endpoint inversion count."},
            {"id": "endpoint_bijection", "kind": "pane_grammar", "pane": 1,
             "description": "Declared endpoint grammar: a labeled permutation."},
            {"id": "word_evaluation_consistency", "kind": "projection_membership", "panes": [0, 1],
             "description": "Evaluating the reduced word gives the displayed endpoint."},
        ],
    })
    reversal = tuple(reversed(range(n)))
    world["group"].append({
        "id": "diagram_reversal",
        "stateAction": {_word_id(word): _word_id(tuple(n - letter for letter in word)) for word, _ in histories},
        "viewAction": [
            [[{"word": list(word), "n": n}, {"word": [n - x for x in word], "n": n}] for word, _ in histories],
            [[{"permutation": list(p)}, {"permutation": list(_conjugate(p, reversal))}]
             for p in permutations(range(n))],
        ],
        "markAction": [
            {f"step:{i}": f"step:{i}" for i in range(max_length)},
            {f"wire:{i}": f"wire:{n - 1 - i}" for i in range(n)},
        ],
    })
    return world


def _normal_graph(graph):
    vertices = list(graph["vertices"])
    edges = [list(e) for e in graph["edges"]]
    if len(set(vertices)) != len(vertices) or any(not isinstance(v, str) for v in vertices):
        raise ValueError("vertex labels must be distinct strings")
    if any(len(e) != 3 or not isinstance(e[0], str) or e[1] not in vertices or e[2] not in vertices for e in edges):
        raise ValueError("edge records must be [distinct-id, source-vertex, target-vertex]")
    if len({e[0] for e in edges}) != len(edges):
        raise ValueError("edge IDs must be distinct")
    return {"vertices": sorted(vertices), "edges": sorted(edges)}


class _UnionFind:
    def __init__(self, values):
        self.parent = {v: v for v in values}

    def find(self, value):
        while self.parent[value] != value:
            self.parent[value] = self.parent[self.parent[value]]
            value = self.parent[value]
        return value

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.parent[b] = a
            return True
        return False


def _components(graph):
    uf = _UnionFind(graph["vertices"])
    for _, u, v in graph["edges"]:
        uf.union(u, v)
    groups = {}
    for v in graph["vertices"]:
        groups.setdefault(uf.find(v), []).append(v)
    return sorted([sorted(vs) for vs in groups.values()])


def graph_rank(graph, edge_ids=None):
    graph = _normal_graph(graph)
    selected = {e[0] for e in graph["edges"]} if edge_ids is None else set(edge_ids)
    if not selected <= {e[0] for e in graph["edges"]}:
        raise ValueError("rank subset has an unknown edge")
    uf, rank = _UnionFind(graph["vertices"]), 0
    for edge, u, v in graph["edges"]:
        if edge in selected and uf.union(u, v):
            rank += 1
    return rank


def graph_minor(graph, deleted=(), contracted=()):
    """Ordinary multigraph minor, retaining isolated vertices; loop contraction deletes it."""
    graph = _normal_graph(graph)
    deleted, contracted = set(deleted), set(contracted)
    ground = {e[0] for e in graph["edges"]}
    if deleted & contracted or not (deleted | contracted) <= ground:
        raise ValueError("deleted and contracted edge sets must be disjoint subsets")
    uf = _UnionFind(graph["vertices"])
    for edge, u, v in graph["edges"]:
        if edge in contracted:
            uf.union(u, v)
    parts = {}
    for vertex in graph["vertices"]:
        parts.setdefault(uf.find(vertex), []).append(vertex)
    blocks = sorted(sorted(vs) for vs in parts.values())
    quotient = {v: f"q{i}" for i, block in enumerate(blocks) for v in block}
    return {
        "vertices": [f"q{i}" for i in range(len(blocks))],
        "edges": [[edge, quotient[u], quotient[v]] for edge, u, v in graph["edges"] if edge not in deleted | contracted],
        "vertexParts": {f"q{i}": block for i, block in enumerate(blocks)},
    }


def _dart_data(graph):
    tail, alpha = {}, {}
    by_vertex = {v: [] for v in graph["vertices"]}
    for edge, u, v in graph["edges"]:
        a, b = edge + ":0", edge + ":1"
        tail[a], tail[b] = u, v
        alpha[a], alpha[b] = b, a
        by_vertex[u].append(a)
        by_vertex[v].append(b)
    return tail, alpha, {v: sorted(ds) for v, ds in by_vertex.items()}


def _rotation_faces(graph, rotation):
    tail, alpha, by_vertex = _dart_data(graph)
    sigma = {}
    for vertex, ds in rotation.items():
        for a, b in zip(ds, ds[1:] + ds[:1]):
            sigma[a] = b
    unseen, faces = set(alpha), []
    while unseen:
        start, cycle = min(unseen), []
        current = start
        while current in unseen:
            unseen.remove(current)
            cycle.append(current)
            current = sigma[alpha[current]]
        if current != start:
            raise ValueError("rotation does not induce a face permutation")
        faces.append(cycle)
    components = _components(graph)
    vertex_component = {v: i for i, block in enumerate(components) for v in block}
    faces.sort()
    face_components = [vertex_component[tail[f[0]]] for f in faces]
    isolated = sorted(v for v in by_vertex if not by_vertex[v])
    faces.extend([[] for _ in isolated])
    face_components.extend(vertex_component[v] for v in isolated)
    if not graph["vertices"]:
        faces = [[]]
        face_components = [-1]
    return faces, face_components, components


def find_planar_embedding(graph):
    """Exhaust all cyclic vertex rotations.  Finite and exact, with exponential cost."""
    graph = _normal_graph(graph)
    _, _, by_vertex = _dart_data(graph)
    vertices, choices = graph["vertices"], []
    for vertex in vertices:
        ds = by_vertex[vertex]
        choices.append([[]] if not ds else [[ds[0], *rest] for rest in permutations(ds[1:])])
    for cyclic_orders in product(*choices):
        rotation = dict(zip(vertices, cyclic_orders))
        faces, face_components, components = _rotation_faces(graph, rotation)
        if not vertices or len(vertices) - len(graph["edges"]) + len(faces) == 2 * len(components):
            return {"rotation": rotation, "faces": faces, "faceComponents": face_components,
                    "components": components, "globalFaceCount": len(faces) - len(components) + 1 if vertices else 1}
    return None


def check_embedding(graph, embedding):
    try:
        graph = _normal_graph(graph)
        if not isinstance(embedding, dict):
            return False
        _, _, by_vertex = _dart_data(graph)
        rotation = embedding["rotation"]
        if set(rotation) != set(by_vertex):
            return False
        if any(sorted(rotation[v]) != by_vertex[v] for v in by_vertex):
            return False
        faces, face_components, components = _rotation_faces(graph, rotation)
        if embedding["faces"] != faces or embedding["faceComponents"] != face_components or embedding["components"] != components:
            return False
        expected = len(faces) - len(components) + 1 if graph["vertices"] else 1
        return embedding["globalFaceCount"] == expected and (
            not graph["vertices"] or len(graph["vertices"]) - len(graph["edges"]) + len(faces) == 2 * len(components))
    except (KeyError, TypeError, ValueError, IndexError):
        return False


def geometric_dual(graph, embedding):
    """Dual for disjoint planar placements: each connected part's first face is exterior."""
    graph = _normal_graph(graph)
    if not check_embedding(graph, embedding):
        raise ValueError("invalid planar rotation certificate")
    first = {}
    for index, component in enumerate(embedding["faceComponents"]):
        first.setdefault(component, index)
    outer = set(first.values())
    face_vertex, next_vertex = {}, 1
    for index in range(len(embedding["faces"])):
        if index in outer:
            face_vertex[index] = "f0"
        else:
            face_vertex[index] = f"f{next_vertex}"
            next_vertex += 1
    dart_vertex = {dart: face_vertex[i] for i, face in enumerate(embedding["faces"]) for dart in face}
    return {"vertices": [f"f{i}" for i in range(next_vertex)],
            "edges": [[edge, dart_vertex[edge + ":0"], dart_vertex[edge + ":1"]] for edge, _, _ in graph["edges"]]}


def _forest_path(adjacency, source, target):
    queue, paths = [source], {source: []}
    for vertex in queue:
        if vertex == target:
            return paths[vertex]
        for neighbor, edge in adjacency[vertex]:
            if neighbor not in paths:
                paths[neighbor] = paths[vertex] + [edge]
                queue.append(neighbor)
    raise ValueError("forest does not connect endpoints")


def fundamental_data(graph, forest=None):
    graph = _normal_graph(graph)
    if forest is None:
        uf, forest = _UnionFind(graph["vertices"]), []
        for edge, u, v in graph["edges"]:
            if uf.union(u, v):
                forest.append(edge)
    forest = sorted(forest)
    if len(set(forest)) != len(forest) or graph_rank(graph, forest) != len(forest) or len(forest) != graph_rank(graph):
        raise ValueError("specified forest must be a cycle-matroid basis")
    adjacency = {v: [] for v in graph["vertices"]}
    for edge, u, v in graph["edges"]:
        if edge in forest:
            adjacency[u].append((v, edge))
            adjacency[v].append((u, edge))
    cycles = {edge: sorted([edge] + _forest_path(adjacency, u, v))
              for edge, u, v in graph["edges"] if edge not in forest}
    cuts = {}
    edge_map = {edge: (u, v) for edge, u, v in graph["edges"]}
    for removed in forest:
        uf = _UnionFind(graph["vertices"])
        for edge in forest:
            if edge != removed:
                uf.union(*edge_map[edge])
        source = edge_map[removed][0]
        side = {v for v in graph["vertices"] if uf.find(v) == uf.find(source)}
        cuts[removed] = sorted(edge for edge, u, v in graph["edges"] if (u in side) != (v in side))
    return {"forest": forest, "cycles": cycles, "cuts": cuts}


def example_plane_graph():
    return {"vertices": ["0", "1", "2", "3", "4"], "edges": [
        ["a", "0", "1"], ["b", "1", "2"], ["c", "2", "3"], ["d", "3", "0"],
        ["diagonal", "0", "2"], ["bridge", "2", "4"], ["loop", "0", "0"],
    ]}


def forbidden_graph(kind):
    if kind == "K5":
        vertices = [str(i) for i in range(5)]
        pairs = combinations(vertices, 2)
    elif kind == "K33":
        vertices = [f"l{i}" for i in range(3)] + [f"r{i}" for i in range(3)]
        pairs = product(vertices[:3], vertices[3:])
    else:
        raise ValueError("forbidden graph must be K5 or K33")
    return {"vertices": vertices, "edges": [[f"e{i}", u, v] for i, (u, v) in enumerate(pairs)]}


def _partitions(values, count):
    blocks = []

    def visit(index):
        if len(blocks) + len(values) - index < count:
            return
        if index == len(values):
            if len(blocks) == count:
                yield [list(block) for block in blocks]
            return
        for block in blocks:
            block.append(values[index])
            yield from visit(index + 1)
            block.pop()
        if len(blocks) < count:
            blocks.append([values[index]])
            yield from visit(index + 1)
            blocks.pop()

    yield from visit(0)


def _branch_tree(graph, block):
    allowed = set(block)
    uf, tree = _UnionFind(block), []
    for edge, u, v in graph["edges"]:
        if u in allowed and v in allowed and uf.union(u, v):
            tree.append(edge)
    return tree if len(tree) == len(block) - 1 else None


def _required_pairs(kind):
    return list(combinations(range(5), 2)) if kind == "K5" else list(product(range(3), range(3, 6)))


def kuratowski_minor(graph):
    """Exhaust connected disjoint branch sets for a K5 or K3,3 minor."""
    graph = _normal_graph(graph)
    for kind, count, edge_bound in (("K5", 5, 10), ("K33", 6, 9)):
        if len(graph["vertices"]) < count or len(graph["edges"]) < edge_bound:
            continue
        for size in range(count, len(graph["vertices"]) + 1):
            for chosen in combinations(graph["vertices"], size):
                for unordered in _partitions(chosen, count):
                    if any(_branch_tree(graph, block) is None for block in unordered):
                        continue
                    orders = [list(range(count))] if kind == "K5" else [
                        [0, *left] + [i for i in range(1, 6) if i not in left]
                        for left in combinations(range(1, 6), 2)]
                    for order in orders:
                        branches = [unordered[i] for i in order]
                        membership = {v: i for i, block in enumerate(branches) for v in block}
                        links = {}
                        for edge, u, v in graph["edges"]:
                            if u in membership and v in membership and membership[u] != membership[v]:
                                links.setdefault(tuple(sorted((membership[u], membership[v]))), edge)
                        pairs = _required_pairs(kind)
                        if all(pair in links for pair in pairs):
                            return {"kind": kind, "branchSets": branches,
                                    "branchTrees": [_branch_tree(graph, block) for block in branches],
                                    "connectingEdges": [[a, b, links[(a, b)]] for a, b in pairs]}
    return None


def check_nonplanarity_witness(graph, witness):
    try:
        graph = _normal_graph(graph)
        kind = witness["kind"]
        if kind not in ("K5", "K33"):
            return False
        branches = witness["branchSets"]
        if len(branches) != (5 if kind == "K5" else 6) or any(not b for b in branches):
            return False
        flattened = [v for branch in branches for v in branch]
        if len(set(flattened)) != len(flattened) or not set(flattened) <= set(graph["vertices"]):
            return False
        edges = {edge: (u, v) for edge, u, v in graph["edges"]}
        trees = witness["branchTrees"]
        if len(trees) != len(branches):
            return False
        for branch, tree in zip(branches, trees):
            if len(tree) != len(branch) - 1 or len(set(tree)) != len(tree):
                return False
            uf = _UnionFind(branch)
            for edge in tree:
                if edge not in edges or any(v not in branch for v in edges[edge]):
                    return False
                uf.union(*edges[edge])
            if len({uf.find(v) for v in branch}) != 1:
                return False
        connections = witness["connectingEdges"]
        required = set(_required_pairs(kind))
        if len(connections) != len(required) or {(a, b) for a, b, _ in connections} != required:
            return False
        if len({e for _, _, e in connections}) != len(connections):
            return False
        for a, b, edge in connections:
            if edge not in edges:
                return False
            u, v = edges[edge]
            if not ((u in branches[a] and v in branches[b]) or (v in branches[a] and u in branches[b])):
                return False
        return True
    except (KeyError, TypeError, ValueError, IndexError):
        return False


def validate_planarity(graph):
    graph = _normal_graph(graph)
    witness = kuratowski_minor(graph)
    if witness is not None:
        if not check_nonplanarity_witness(graph, witness):
            raise AssertionError("internal minor certificate failure")
        return {"status": "nonplanar", "witness": witness}
    embedding = find_planar_embedding(graph)
    if embedding is None:
        raise AssertionError("finite exhaustive searches contradict planarity/minor dual characterization")
    return {"status": "planar", "embedding": embedding}


def _graph_marks(ground):
    return [f"edge:{edge}" for edge in ground]


def _graph_features(graph, ground, deleted=(), contracted=()):
    parts = graph.get("vertexParts", {vertex: [vertex] for vertex in graph["vertices"]})
    edge_map = {edge: sorted([parts[u], parts[v]]) for edge, u, v in graph["edges"]}
    return {f"edge:{edge}": {"endpoints": edge_map.get(edge),
                              "status": "deleted" if edge in deleted else "contracted" if edge in contracted else "present"}
            for edge in ground}


def _witness_features(data, ground):
    return {**{f"cycle:{edge}": data["cycles"].get(edge) for edge in ground},
            **{f"cut:{edge}": data["cuts"].get(edge) for edge in ground}}


def _graph_panes(ground):
    return [
        {"id": "primal", "label": "Primal labeled graph minor", "kind": "graph", "marks": _graph_marks(ground)},
        {"id": "dual", "label": "Dual cycle-matroid graph", "kind": "graph", "marks": _graph_marks(ground)},
        {"id": "witnesses", "label": "Spanning forest / fundamental cycles and cuts", "kind": "tree",
         "marks": [f"cycle:{e}" for e in ground] + [f"cut:{e}" for e in ground]},
    ]


def _graph_laws(boundary=False):
    laws = [
        {"id": "abstract_graph_grammar", "kind": "pane_grammar", "pane": 0,
         "description": "Declared native graph targets have well-formed labeled vertices and edges; this grammar permits nonplanar graphs."},
        {"id": "dual_graph_grammar", "kind": "pane_grammar", "pane": 1,
         "description": "Declared dual graph targets have well-formed labeled vertices and edges."},
        {"id": "forest_witness_grammar", "kind": "pane_grammar", "pane": 2,
         "description": "Declared witness targets are checked spanning forests with fundamental cycle/cut sets."},
        {"id": "dual_cycle_matroid_consistency", "kind": "projection_membership", "panes": [0, 1],
         "description": "Primal and dual panes form one declared pair with complementary cycle-matroid ranks."},
        {"id": "fundamental_witness_consistency", "kind": "projection_membership", "panes": [0, 2],
         "description": "The witness pane is computed from the chosen spanning forest of this primal graph."},
    ]
    if boundary:
        laws.append({"id": "planarity_for_geometric_dual", "kind": "projection_membership", "panes": [0],
                     "description": "On this two-target domain, only the edge-deleted planar graph admits a geometric dual; the completion has a checked forbidden minor."})
    else:
        laws.extend([
            {"id": "declared_finite_minor_family_primal", "kind": "projection_membership", "panes": [0],
             "description": "The primal graph is in the declared base-plus-one-edge-minor family."},
            {"id": "declared_finite_minor_family_dual", "kind": "projection_membership", "panes": [1],
             "description": "The dual graph is in the complementary declared finite minor family."},
        ])
    return laws


def _turn(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _on_segment(p, a, b):
    return _turn(a, b, p) == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def _bad_intersection(a, b, c, d, allowed=()):
    ab_c, ab_d, cd_a, cd_b = _turn(a, b, c), _turn(a, b, d), _turn(c, d, a), _turn(c, d, b)
    if ab_c * ab_d > 0 or cd_a * cd_b > 0:
        return False
    common = {p for p in (a, b, c, d) if _on_segment(p, a, b) and _on_segment(p, c, d)}
    if ab_c == ab_d == cd_a == cd_b == 0:
        return len(common) > 1 or bool(common - set(allowed))
    if common:
        return bool(common - set(allowed))
    return ab_c * ab_d < 0 and cd_a * cd_b < 0


def _routes_valid(graph, positions, paths):
    if len(set(positions.values())) != len(positions) or set(positions) != set(graph["vertices"]):
        return False
    edge_ends = {e: (u, v) for e, u, v in graph["edges"]}
    if set(paths) != set(edge_ends):
        return False
    for edge, (u, v) in edge_ends.items():
        route = paths[edge]
        if len(route) < (4 if u == v else 2) or route[0] != positions[u] or route[-1] != positions[v]:
            return False
        segments = list(zip(route, route[1:]))
        if any(a == b for a, b in segments):
            return False
        for vertex, point in positions.items():
            if vertex not in (u, v) and any(_on_segment(point, a, b) for a, b in segments):
                return False
        for i, (a, b) in enumerate(segments):
            for j in range(i + 1, len(segments)):
                c, d = segments[j]
                allowed = {b} if j == i + 1 else {positions[u]} if u == v and i == 0 and j == len(segments) - 1 else set()
                if _bad_intersection(a, b, c, d, allowed):
                    return False
    for e, f in combinations(sorted(paths), 2):
        allowed = {positions[v] for v in set(edge_ends[e]) & set(edge_ends[f])}
        if any(_bad_intersection(a, b, c, d, allowed)
               for a, b in zip(paths[e], paths[e][1:]) for c, d in zip(paths[f], paths[f][1:])):
            return False
    return True


def check_drawing_geometry(graph, geometry):
    """Check rational polyline embeddings, including loops and parallel edges."""
    try:
        graph = _normal_graph(graph)
        positions = {v: tuple(Fraction(x) for x in point) for v, point in geometry["vertices"].items()}
        paths = {e: [tuple(Fraction(x) for x in point) for point in path] for e, path in geometry["edges"].items()}
        if any(len(p) != 2 for p in positions.values()) or any(len(p) != 2 for path in paths.values() for p in path):
            return False
        return _routes_valid(graph, positions, paths)
    except (KeyError, TypeError, ValueError, ZeroDivisionError, IndexError):
        return False


def _straight_positions(graph):
    vertices = graph["vertices"]
    simple = sorted({tuple(sorted((u, v))) for _, u, v in graph["edges"] if u != v})
    if not simple:
        return {v: (Fraction(i % 3), Fraction(i // 3)) for i, v in enumerate(vertices)}
    degree = {v: sum(v in edge for edge in simple) for v in vertices}
    u, v = max(simple, key=lambda edge: (degree[edge[0]] + degree[edge[1]], edge))
    order = sorted(set(vertices) - {u, v}, key=lambda x: (-degree[x], x))

    def valid(positions):
        complete = [e for e in simple if all(v in positions for v in e)]
        for a, b in complete:
            if any(_on_segment(point, positions[a], positions[b]) for label, point in positions.items() if label not in (a, b)):
                return False
        for (a, b), (c, d) in combinations(complete, 2):
            allowed = {positions[x] for x in {a, b} & {c, d}}
            if _bad_intersection(positions[a], positions[b], positions[c], positions[d], allowed):
                return False
        return True

    for size in range(3, 7):
        positions = {u: (Fraction(0), Fraction(0)), v: (Fraction(size), Fraction(0))}
        candidates = [(Fraction(x), Fraction(y)) for y in range(1, size + 1) for x in range(size + 1)]

        def place(index):
            if index == len(order):
                return dict(positions)
            vertex = order[index]
            for point in candidates:
                if point not in positions.values():
                    positions[vertex] = point
                    if valid(positions):
                        answer = place(index + 1)
                        if answer is not None:
                            return answer
                    del positions[vertex]
            return None

        result = place(0)
        if result is not None:
            return result
    raise ValueError("No exact small-grid drawing found in the declared layout search")


_DRAWING_CACHE = {}


def _drawing_geometry(graph):
    graph = _normal_graph(graph)
    key = _key(graph)
    if key in _DRAWING_CACHE:
        return _DRAWING_CACHE[key]
    positions = _straight_positions(graph)
    families = {}
    loops = []
    for edge, u, v in graph["edges"]:
        if u == v:
            loops.append((edge, u))
        else:
            families.setdefault(tuple(sorted((u, v))), []).append(edge)
    nonloops = {"vertices": graph["vertices"], "edges": [e for e in graph["edges"] if e[1] != e[2]]}
    paths = {}
    for exponent in range(5, 15):
        paths = {}
        for (u, v), edges in sorted(families.items()):
            a, b = positions[u], positions[v]
            dx, dy = b[0] - a[0], b[1] - a[1]
            for i, edge in enumerate(sorted(edges)):
                if len(edges) == 1:
                    path = [a, b]
                else:
                    offset = Fraction(2 * i - len(edges) + 1, 2 ** exponent)
                    path = [a, (a[0] + dx / 3 - dy * offset, a[1] + dy / 3 + dx * offset),
                            (a[0] + 2 * dx / 3 - dy * offset, a[1] + 2 * dy / 3 + dx * offset), b]
                original = next(e for e in graph["edges"] if e[0] == edge)
                paths[edge] = path if original[1] == u else list(reversed(path))
        if _routes_valid(nonloops, positions, paths):
            break
    else:
        raise ValueError("Could not separate parallel edge routes")
    directions = sorted({(Fraction(x, max(abs(x), abs(y))), Fraction(y, max(abs(x), abs(y))))
                         for x in range(-3, 4) for y in range(-3, 4) if (x or y) and gcd(abs(x), abs(y)) == 1},
                        key=lambda p: atan2(float(p[1]), float(p[0])))
    for edge, vertex in loops:
        found = None
        for exponent in range(2, 10):
            scale = Fraction(1, 2 ** exponent)
            for width in (3, 2, 1, 4, 5, 6):
                for i, r in enumerate(directions):
                    q = directions[(i + width) % len(directions)]
                    if _turn((0, 0), r, q) <= 0:
                        continue
                    p = positions[vertex]
                    route = [p, (p[0] + scale * r[0], p[1] + scale * r[1]),
                             (p[0] + scale * (r[0] + q[0]), p[1] + scale * (r[1] + q[1])),
                             (p[0] + scale * q[0], p[1] + scale * q[1]), p]
                    trial = dict(paths)
                    trial[edge] = route
                    partial = {"vertices": graph["vertices"], "edges": [e for e in graph["edges"] if e[0] in trial]}
                    if _routes_valid(partial, positions, trial):
                        found = route
                        break
                if found is not None:
                    break
            if found is not None:
                break
        if found is None:
            raise ValueError("Could not place a nonintersecting loop route")
        paths[edge] = found
    geometry = {"vertices": {v: [str(x) for x in point] for v, point in positions.items()},
                "edges": {e: [[str(x) for x in point] for point in path] for e, path in paths.items()}}
    if not check_drawing_geometry(graph, geometry):
        raise AssertionError("plane drawing certificate failed")
    _DRAWING_CACHE[key] = geometry
    return geometry


def planar_scene(graph, ground):
    geometry = _drawing_geometry(graph)
    points = [tuple(map(Fraction, point)) for point in geometry["vertices"].values()]
    points.extend(tuple(map(Fraction, point)) for path in geometry["edges"].values() for point in path)
    min_x, max_x = min(p[0] for p in points), max(p[0] for p in points)
    min_y, max_y = min(p[1] for p in points), max(p[1] for p in points)
    scale = min(Fraction(290) / max(Fraction(1), max_x - min_x), Fraction(155) / max(Fraction(1), max_y - min_y))

    def pixel(point):
        x, y = map(Fraction, point)
        return [round(float(35 + scale * (x - min_x)), 5), round(float(35 + scale * (y - min_y)), 5)]

    nodes = []
    for edge in sorted(geometry["edges"]):
        path = [pixel(point) for point in geometry["edges"][edge]]
        nodes.append({"tag": "polyline", "mark": "edge:" + edge,
                      "attrs": {"points": " ".join(f"{x},{y}" for x, y in path), "fill": "none", "stroke": "#385a73", "stroke-width": "2.4", "stroke-linejoin": "round"}})
        if len(edge) <= 2:
            left, right = path[(len(path) - 1) // 2], path[len(path) // 2]
            nodes.append({"tag": "text", "mark": "edge:" + edge, "text": edge,
                          "attrs": {"x": (left[0] + right[0]) / 2 + 4, "y": (left[1] + right[1]) / 2 - 5,
                                    "fill": "#334155", "font-size": "10", "stroke": "white", "stroke-width": "2.4", "paint-order": "stroke"}})
    for vertex, point in geometry["vertices"].items():
        x, y = pixel(point)
        nodes.extend([
            {"tag": "circle", "vertex": vertex, "attrs": {"cx": x, "cy": y, "r": 4, "fill": "#f8fafc", "stroke": "#1e293b", "stroke-width": "1.5"}},
            {"tag": "text", "vertex": vertex, "text": vertex, "attrs": {"x": x + 6, "y": y + 14, "font-size": "11", "fill": "#0f172a"}},
        ])
    active = set(geometry["edges"])
    for i, edge in enumerate(ground):
        suffix = "" if edge in active else " /" if edge in graph.get("minor", {}).get("contracted", []) else " ×"
        x, y = 12 + (i % 4) * 86, 220 + (i // 4) * 17
        nodes.extend([
            {"tag": "rect", "mark": "edge:" + edge, "attrs": {"x": x, "y": y - 11, "width": 81, "height": 15, "rx": 3, "fill": "#f1f5f9", "stroke": "none"}},
            {"tag": "text", "mark": "edge:" + edge, "text": edge + suffix,
             "attrs": {"x": x + 4, "y": y, "font-size": "10", "fill": "#334155" if edge in active else "#94a3b8"}},
        ])
    nodes.append({"tag": "text", "text": "Checked plane drawing · × absent · / contracted",
                  "attrs": {"x": 12, "y": 280, "font-size": "10", "fill": "#64748b"}})
    return {"width": 360, "height": 290, "nodes": nodes, "geometry": geometry,
            "projection": {"scale": str(scale), "offset": [str(35 - scale * min_x), str(35 - scale * min_y)]}}


def _tree_scene(data, ground):
    rows = [("cycle:" + e, "C(" + e + ")", values) for e, values in sorted(data["cycles"].items())]
    rows += [("cut:" + e, "D(" + e + ")", values) for e, values in sorted(data["cuts"].items())]
    nodes = [{"tag": "text", "text": "Forest: " + ", ".join(data["forest"]),
              "attrs": {"x": 12, "y": 20, "font-size": "11", "fill": "#334155"}}]
    x0, dx = 114, 31 if len(ground) <= 7 else 23
    for j, edge in enumerate(ground):
        x = x0 + j * dx
        nodes.append({"tag": "text", "text": edge[:4], "attrs": {"x": x, "y": 48, "text-anchor": "middle", "font-size": "9", "fill": "#64748b"}})
    for i, (mark, label, values) in enumerate(rows):
        y = 67 + i * 24
        nodes.extend([
            {"tag": "rect", "mark": mark, "attrs": {"x": 9, "y": y - 12, "width": 340, "height": 22, "rx": 3, "fill": "#f1f5f9", "stroke": "none"}},
            {"tag": "text", "mark": mark, "text": label, "attrs": {"x": 14, "y": y + 3, "font-size": "10", "fill": "#334155"}},
        ])
        for j, edge in enumerate(ground):
            nodes.append({"tag": "circle", "mark": mark, "edge": edge,
                          "attrs": {"cx": x0 + j * dx, "cy": y, "r": 3.5 if edge in values else 1.5,
                                    "fill": "#1d4ed8" if edge in values else "#cbd5e1"}})
    return {"width": 360, "height": max(260, 90 + len(rows) * 24), "nodes": nodes}


def _attach_graph_scenes(world, ground):
    for i in (0, 1):
        forbidden = {_key(d["target"]) for d in world.get("diagnostics", []) if d["pane"] == i}
        world["panes"][i]["scenes"] = [None if _key(target) in forbidden else planar_scene(target, ground)
                                        for target in world["panes"][i]["targets"]]
    world["panes"][2]["scenes"] = [_tree_scene(target, ground) for target in world["panes"][2]["targets"]]
    return world


def build_graph_world():
    base = example_plane_graph()
    embedding = find_planar_embedding(base)
    base_dual = geometric_dual(base, embedding)
    ground = sorted(e[0] for e in base["edges"])
    operations = [("base", [], [])] + [
        (f"{operation}_{edge}", [edge] if operation == "delete" else [], [edge] if operation == "contract" else [])
        for edge in ground for operation in ("delete", "contract")]
    states, evidence = [], {}
    for sid, deleted, contracted in operations:
        primal = graph_minor(base, deleted, contracted)
        dual = graph_minor(base_dual, contracted, deleted)
        primal["minor"] = {"deleted": deleted, "contracted": contracted}
        dual["minor"] = {"deleted": contracted, "contracted": deleted}
        data = fundamental_data(primal)
        data["minor"] = {"deleted": deleted, "contracted": contracted}
        active = {e[0] for e in primal["edges"]}
        dual_data = fundamental_data(dual, sorted(active - set(data["forest"])))
        if data["cycles"] != dual_data["cuts"] or data["cuts"] != dual_data["cycles"]:
            raise AssertionError("fundamental cycle/cut duality failed")
        evidence[sid] = {"deleted": deleted, "contracted": contracted,
                         "primalEmbedding": find_planar_embedding(primal),
                         "primalRanks": [[list(subset), graph_rank(primal, subset)] for subset in subsets(active)],
                         "dualRanks": [[list(subset), graph_rank(dual, subset)] for subset in subsets(active)],
                         "dualForest": dual_data}
        states.append({"id": sid, "label": sid.replace("_", " "), "views": [primal, dual, data],
                       "features": [_graph_features(primal, ground, deleted, contracted),
                                    _graph_features(dual, ground, contracted, deleted),
                                    _witness_features(data, ground)]})
    interventions = [{"pane": pane, "from": a, "to": b} for pane in range(3)
                     for sid, _, _ in operations if sid != "base" for a, b in (("base", sid), (sid, "base"))]
    return _attach_graph_scenes(_finish({
        "id": "plane_graph_minors", "title": "Plane graph / dual minors / cycle–cut witnesses",
        "panes": _graph_panes(ground), "states": states, "interventions": interventions,
        "laws": _graph_laws(),
        "domain": "The labeled base multigraph and each of its fourteen one-edge deletion/contraction minors. Edge status and isolated vertices are retained. The dual pane certifies cycle-matroid duality for every state; geometric graph deletion/contraction is asserted only where its nonloop/nonbridge hypotheses apply.",
        "mathematics": {"kind": "plane_graph_minors", "baseGraph": base, "embedding": embedding,
                        "baseDual": base_dual, "minorOperations": evidence},
    }), ground)


def build_nonplanar_boundary_world(kind):
    forbidden = forbidden_graph(kind)
    missing = forbidden["edges"][-1][0]
    planar = {"vertices": list(forbidden["vertices"]), "edges": [list(e) for e in forbidden["edges"] if e[0] != missing]}
    embedding = find_planar_embedding(planar)
    if embedding is None:
        raise AssertionError("edge-deleted forbidden fixture must be planar")
    dual = geometric_dual(planar, embedding)
    data = fundamental_data(planar)
    ground = sorted(e[0] for e in forbidden["edges"])
    panes = _graph_panes(ground)
    panes[0]["targets"] = [forbidden]
    witness = kuratowski_minor(forbidden)
    if not check_nonplanarity_witness(forbidden, witness):
        raise AssertionError("invalid forbidden-graph witness")
    state = {"id": "edge_missing", "label": f"{kind} minus {missing}", "views": [planar, dual, data],
             "features": [_graph_features(planar, ground, [missing]), _graph_features(dual, ground, [missing]),
                          _witness_features(data, ground)]}
    return _attach_graph_scenes(_finish({
        "id": f"planarity_{kind.lower()}_boundary", "title": f"{kind}−edge / forbidden-edge completion",
        "panes": panes, "states": [state],
        "laws": _graph_laws(boundary=True),
        "domain": f"One coupled planar graph {kind} minus {missing}; adding {missing} is a legal standalone graph edit with no planar-dual lift.",
        "diagnostics": [{"pane": 0, "target": forbidden, "law": "planarity_for_geometric_dual", "witness": witness}],
        "mathematics": {"kind": "planarity_boundary", "baseGraph": planar, "embedding": embedding,
                        "ambientGraph": forbidden, "witness": witness},
    }), ground)


def build_worlds():
    """Pre-freeze finite worlds only.  No holdout is selected or encoded here."""
    return [build_permutation_world(3), build_permutation_world(4),
            build_history_world(3), build_history_world(4), build_graph_world(),
            build_nonplanar_boundary_world("K5"), build_nonplanar_boundary_world("K33")]


if __name__ == "__main__":
    print(json.dumps(build_worlds(), sort_keys=True, indent=2))
