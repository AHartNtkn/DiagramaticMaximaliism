"""Exact finite graph certificates; safe to concatenate into an isolated checker.

Every mathematical decision uses integers, finite permutations, or Fraction.
No graph-name lookup participates in verification.  All helpers are prefixed.
"""
import collections as graph_collections
import functools as graph_functools
import itertools as graph_itertools
import re as graph_re
from fractions import Fraction as GraphFraction


def graph_require(condition, message):
    if not condition:
        raise ValueError("graph certificate: " + message)


def graph_json_equal(actual, expected):
    """JSON equality that never identifies bool, int and float values."""
    if type(actual) is not type(expected):
        return False
    if type(expected) is list:
        return len(actual) == len(expected) and all(graph_json_equal(a, b) for a, b in zip(actual, expected))
    if type(expected) is dict:
        return (actual.keys() == expected.keys()
                and all(graph_json_equal(actual[key], expected[key]) for key in expected))
    return actual == expected


def graph_adjacency(n, edges):
    adjacency = [[] for _ in range(n)]
    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    return [sorted(row) for row in adjacency]


def graph_components(n, edges):
    adjacency = graph_adjacency(n, edges)
    unseen = set(range(n))
    components = []
    while unseen:
        start = min(unseen)
        unseen.remove(start)
        reached = {start}
        todo = [start]
        while todo:
            for v in adjacency[todo.pop()]:
                if v in unseen:
                    unseen.remove(v)
                    reached.add(v)
                    todo.append(v)
        components.append(reached)
    return components


def graph_validate(n, edges):
    graph_require(type(n) is int and 3 <= n <= 40, "vertex count must be an integer in [3,40]")
    graph_require(type(edges) is list and 1 <= len(edges) <= 100, "invalid edge list")
    for edge in edges:
        graph_require(type(edge) is list and len(edge) == 2, "edges must be pairs")
        u, v = edge
        graph_require(type(u) is int and type(v) is int and 0 <= u < v < n,
                      "edge endpoints must be distinct canonical vertex indices")
    graph_require(edges == sorted(edges) and len({tuple(e) for e in edges}) == len(edges),
                  "edge list must be sorted and simple")
    graph_require(len(graph_components(n, edges)) == 1, "graph must be connected")


def graph_face_walks(rotation):
    """Cycles of (u,v) -> (v,next_v(u)); rotations have already been validated."""
    successor = {}
    for u, neighbors in enumerate(rotation):
        for i, v in enumerate(neighbors):
            successor[v, u] = (u, neighbors[(i + 1) % len(neighbors)])
    unseen = set(successor)
    faces = []
    while unseen:
        dart = min(unseen)
        face = []
        while dart in unseen:
            unseen.remove(dart)
            face.append(dart)
            dart = successor[dart]
        graph_require(dart == face[0], "face permutation did not close")
        faces.append(face)
    return faces


def graph_rotation_characteristic(n, edges, rotation):
    graph_require(type(rotation) is list and len(rotation) == n, "rotation has wrong vertex count")
    adjacency = graph_adjacency(n, edges)
    for neighbors, expected in zip(rotation, adjacency):
        graph_require(type(neighbors) is list and all(type(v) is int for v in neighbors),
                      "rotation rows must be lists of integer vertices")
        graph_require(sorted(neighbors) == expected, "rotation row is not the full neighbor set")
    graph_require(len(graph_components(n, edges)) == 1, "cellular rotation must be connected")
    return n - len(edges) + len(graph_face_walks(rotation))


def graph_girth(n, edges):
    adjacency = graph_adjacency(n, edges)
    girth = n + 1
    for start in range(n):
        distance = [-1] * n
        parent = [-1] * n
        distance[start] = 0
        todo = graph_collections.deque([start])
        while todo:
            u = todo.popleft()
            for v in adjacency[u]:
                if distance[v] < 0:
                    distance[v] = distance[u] + 1
                    parent[v] = u
                    todo.append(v)
                elif parent[u] != v:
                    girth = min(girth, distance[u] + distance[v] + 1)
    return None if girth == n + 1 else girth


def graph_girth_lower_bound(n, edges):
    girth = graph_girth(n, edges)
    if girth is None:
        return 0
    numerator = len(edges) * (girth - 2) - girth * (n - 2)
    return max(0, -((-numerator) // (girth - 2)))


def graph_genus_lower_bound(n, edges):
    girth = graph_girth(n, edges)
    if girth is None:
        return 0
    numerator = len(edges) * (girth - 2) - girth * (n - 2)
    return max(0, -((-numerator) // (2 * girth)))


@graph_functools.lru_cache(maxsize=32)
def graph_automorphisms_cached(n, edges, colors):
    adjacency = [set(row) for row in graph_adjacency(n, edges)]
    distances = []
    for start in range(n):
        ds = [-1] * n
        ds[start] = 0
        todo = graph_collections.deque([start])
        while todo:
            u = todo.popleft()
            for v in adjacency[u]:
                if ds[v] < 0:
                    ds[v] = ds[u] + 1
                    todo.append(v)
        distances.append(ds)
    signatures = [(colors[u], len(adjacency[u]), tuple(sorted(distances[u]))) for u in range(n)]
    candidate_base = [[v for v in range(n) if signatures[u] == signatures[v]] for u in range(n)]
    mapping = [-1] * n
    used = set()
    result = []

    def visit():
        if len(used) == n:
            result.append(tuple(mapping))
            return
        assigned = [u for u in range(n) if mapping[u] >= 0]
        selected = None
        candidates = None
        for u in range(n):
            if mapping[u] >= 0:
                continue
            options = [v for v in candidate_base[u] if v not in used
                       and all(distances[u][a] == distances[v][mapping[a]] for a in assigned)]
            if not options:
                return
            if candidates is None or len(options) < len(candidates):
                selected, candidates = u, options
                if len(options) == 1:
                    break
        for v in candidates:
            mapping[selected] = v
            used.add(v)
            visit()
            used.remove(v)
            mapping[selected] = -1

    visit()
    return tuple(sorted(result))


def graph_automorphisms(n, edges, colors=None):
    if colors is None:
        colors = [0] * n
    graph_require(len(colors) == n, "color list has wrong length")
    return [list(p) for p in graph_automorphisms_cached(n, tuple(map(tuple, edges)), tuple(colors))]


def graph_cyclic_equal(a, b):
    if len(a) != len(b):
        return False
    return not a or any(a == b[i:] + b[:i] for i in range(len(b)))


def graph_preserves_rotation(permutation, rotation):
    forward = True
    backward = True
    for u, neighbors in enumerate(rotation):
        images = [permutation[v] for v in neighbors]
        target = rotation[permutation[u]]
        forward = forward and graph_cyclic_equal(images, target)
        backward = backward and graph_cyclic_equal(images, list(reversed(target)))
    return forward or backward


def graph_planarization(n, edges, planar):
    crossings = planar["crossings"]
    orders = planar["edge_crossing_orders"]
    graph_require(type(crossings) is list and len(crossings) <= 16, "invalid crossing list")
    graph_require(type(planar["claimed_crossings"]) is int
                  and planar["claimed_crossings"] == len(crossings), "crossing count mismatch")
    graph_require(type(orders) is list and len(orders) == len(edges), "crossing orders have wrong length")
    expected = [set() for _ in edges]
    seen_pairs = set()
    for i, pair in enumerate(crossings):
        graph_require(type(pair) is list and len(pair) == 2
                      and all(type(e) is int for e in pair), "invalid crossing edge pair")
        a, b = pair
        graph_require(0 <= a < b < len(edges), "crossing edge indices must be canonical")
        graph_require(not (set(edges[a]) & set(edges[b])), "crossing edges must be independent")
        graph_require(tuple(pair) not in seen_pairs, "an edge pair may cross only once")
        seen_pairs.add(tuple(pair))
        expected[a].add(i)
        expected[b].add(i)
    paths = []
    planar_edges = []
    strand_pairs = [[] for _ in crossings]
    for i, ((u, v), order) in enumerate(zip(edges, orders)):
        graph_require(type(order) is list and all(type(k) is int for k in order), "invalid crossing order")
        graph_require(len(order) == len(set(order)) and set(order) == expected[i],
                      "crossing order does not match declared incident crossings")
        path = [u] + [n + k for k in order] + [v]
        paths.append(path)
        for a, b in zip(path, path[1:]):
            planar_edges.append(sorted([a, b]))
        for j, k in enumerate(order, start=1):
            strand_pairs[k].append([path[j - 1], path[j + 1]])
    graph_require(len(set(map(tuple, planar_edges))) == len(planar_edges),
                  "planarization would have duplicate segments")
    planar_edges.sort()
    rotation = planar["rotation"]
    graph_require(graph_rotation_characteristic(n + len(crossings), planar_edges, rotation) == 2,
                  "planarization rotation is not cellular on the sphere")
    outer_face = planar.get("outer_face")
    graph_require(type(outer_face) is list and all(type(u) is int for u in outer_face)
                  and any(graph_cyclic_equal(outer_face, [u for u, v in face])
                          for face in graph_face_walks(rotation)),
                  "plane witness must designate one face as the outer face")
    for i, pairs in enumerate(strand_pairs):
        row = rotation[n + i]
        graph_require(len(row) == 4 and len(pairs) == 2, "crossing vertex must have valence four")
        for a, b in pairs:
            graph_require((row.index(a) - row.index(b)) % 4 == 2,
                          "strands do not alternate at a declared crossing")
    return planar_edges, paths


def graph_rational(value):
    graph_require(type(value) is str and graph_re.fullmatch(r"-?\d+(?:/[1-9]\d*)?", value) is not None,
                  "coordinates must be rational strings")
    result = GraphFraction(value)
    graph_require(str(result) == value, "rational coordinate is not in reduced canonical form")
    return result


def graph_orientation(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def graph_point_on_segment(p, a, b):
    return (graph_orientation(a, b, p) == 0
            and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
            and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))


def graph_segments_intersect(a, b, c, d):
    x, y = graph_orientation(a, b, c), graph_orientation(a, b, d)
    z, w = graph_orientation(c, d, a), graph_orientation(c, d, b)
    if x * y < 0 and z * w < 0:
        return True
    return ((x == 0 and graph_point_on_segment(c, a, b))
            or (y == 0 and graph_point_on_segment(d, a, b))
            or (z == 0 and graph_point_on_segment(a, c, d))
            or (w == 0 and graph_point_on_segment(b, c, d)))


def graph_polar_compare(a, b):
    ha = int(a[1] < 0 or (a[1] == 0 and a[0] < 0))
    hb = int(b[1] < 0 or (b[1] == 0 and b[0] < 0))
    if ha != hb:
        return -1 if ha < hb else 1
    cross = a[0] * b[1] - a[1] * b[0]
    return -1 if cross > 0 else (1 if cross < 0 else 0)


def graph_check_positions(edges, rotation, encoded_positions, outer_face=None):
    graph_require(type(encoded_positions) is list and len(encoded_positions) == len(rotation),
                  "coordinate count differs from planarization vertex count")
    graph_require(all(type(p) is list and len(p) == 2 for p in encoded_positions), "invalid coordinate pair")
    positions = [tuple(map(graph_rational, p)) for p in encoded_positions]
    graph_require(len(set(positions)) == len(positions), "distinct vertices have equal coordinates")
    for a, b in edges:
        for v in range(len(positions)):
            if v not in (a, b):
                graph_require(not graph_point_on_segment(positions[v], positions[a], positions[b]),
                              "segment passes through a nonincident vertex")
    for i, (a, b) in enumerate(edges):
        for c, d in edges[i + 1:]:
            if not ({a, b} & {c, d}):
                graph_require(not graph_segments_intersect(positions[a], positions[b], positions[c], positions[d]),
                              "undeclared segment intersection")
    geometric_rotation = []
    for u, neighbors in enumerate(rotation):
        vectors = {v: (positions[v][0] - positions[u][0], positions[v][1] - positions[u][1]) for v in neighbors}
        ordered = sorted(neighbors, key=graph_functools.cmp_to_key(lambda a, b: graph_polar_compare(vectors[a], vectors[b])))
        geometric_rotation.append(ordered)
    forward = all(graph_cyclic_equal(a, b) for a, b in zip(rotation, geometric_rotation))
    backward = all(graph_cyclic_equal(a, list(reversed(b))) for a, b in zip(rotation, geometric_rotation))
    graph_require(forward or backward, "coordinates do not realize the certified global rotation")
    if outer_face is not None:
        sign = 1 if forward else -1
        geometric_outer_faces = []
        for face in graph_face_walks(rotation):
            area = sum(positions[u][0] * positions[v][1] - positions[v][0] * positions[u][1]
                       for u, v in face)
            if sign * area > 0:
                geometric_outer_faces.append([u for u, v in face])
        graph_require(len(geometric_outer_faces) == 1
                      and graph_cyclic_equal(outer_face, geometric_outer_faces[0]),
                      "declared outer face is not the unbounded geometric face")
    return positions


def graph_rotation_candidates(n, edges, genus=0, audit=None, required_face_length=None):
    """Enumerate every oriented cyclic rotation, modulo simultaneous reversal.

    At the first vertex of degree >=3, second < last chooses exactly one
    representative of each reversal pair.  Other local orders are exhaustive.
    """
    adjacency = graph_adjacency(n, edges)
    graph_require(all(adjacency), "rotation enumeration requires no isolated vertices")
    choices = []
    fixed_reflection = False
    for neighbors in adjacency:
        rows = [[neighbors[0]] + list(p) for p in graph_itertools.permutations(neighbors[1:])]
        if len(neighbors) >= 3 and not fixed_reflection:
            rows = [row for row in rows if row[1] < row[-1]]
            fixed_reflection = True
        choices.append(rows)
    darts = [(u, v) for u, neighbors in enumerate(adjacency) for v in neighbors]
    dart_id = {dart: i for i, dart in enumerate(darts)}
    changes = []
    for u, rows in enumerate(choices):
        changes.append([[(dart_id[v, u], dart_id[u, row[(j + 1) % len(row)]])
                         for j, v in enumerate(row)] for row in rows])
    successor = [0] * len(darts)
    target_faces = 2 - 2 * genus - n + len(edges)
    if target_faces < 1:
        return
    for indices in graph_itertools.product(*(range(len(rows)) for rows in choices)):
        if audit is not None:
            audit["rotation_assignments"] += 1
        for u, choice in enumerate(indices):
            for a, b in changes[u][choice]:
                successor[a] = b
        seen = [False] * len(darts)
        face_count = 0
        possible = True
        for dart in range(len(darts)):
            if seen[dart]:
                continue
            face_count += 1
            if face_count > target_faces:
                possible = False
                break
            at = dart
            length = 0
            while not seen[at]:
                seen[at] = True
                length += 1
                at = successor[at]
                if required_face_length is not None and length > required_face_length:
                    possible = False
                    break
            if not possible or (required_face_length is not None and length != required_face_length):
                possible = False
                break
        if possible and face_count == target_faces:
            yield [list(choices[u][choice]) for u, choice in enumerate(indices)]


def graph_edge_orbits(n, edges, k, automorphisms):
    edge_id = {tuple(e): i for i, e in enumerate(edges)}
    maps = [[edge_id[tuple(sorted((p[u], p[v])))] for u, v in edges] for p in automorphisms]
    pending = set(graph_itertools.combinations(range(len(edges)), k))
    while pending:
        representative = min(pending)
        orbit = {tuple(sorted(em[i] for i in representative)) for em in maps}
        graph_require(orbit <= pending, "edge-deletion orbit partition is inconsistent")
        pending.difference_update(orbit)
        yield representative, len(orbit)


def graph_one_crossing_insertions(rotation, missing_edge, crossed_edge, audit=None):
    """All planar placements of one new edge crossing the specified edge once."""
    u, v = missing_edge
    a, b = crossed_edge
    if {u, v} & {a, b} or b not in rotation[a]:
        return
    faces = graph_face_walks(rotation)
    face_id = {dart: i for i, face in enumerate(faces) for dart in face}
    for left, right in ((u, v), (v, u)):
        left_slots = [i for i, previous in enumerate(rotation[left]) if face_id[previous, left] == face_id[a, b]]
        right_slots = [i for i, previous in enumerate(rotation[right]) if face_id[previous, right] == face_id[b, a]]
        for li in left_slots:
            for ri in right_slots:
                if audit is not None:
                    audit["insertion_candidates"] += 1
                x = len(rotation)
                result = [list(row) for row in rotation] + [[a, left, b, right]]
                result[a][result[a].index(b)] = x
                result[b][result[b].index(a)] = x
                result[left].insert(li + 1, x)
                result[right].insert(ri + 1, x)
                edges_count = sum(map(len, result)) // 2
                if len(result) - edges_count + len(graph_face_walks(result)) == 2:
                    if audit is not None:
                        audit["planar_insertions"] += 1
                    yield result


def graph_reinsert_matching(rotation, edges, missing, audit=None):
    available = [i for i in range(len(edges)) if i not in missing]

    def visit(current, remaining, used, crossing_pairs):
        if not remaining:
            return current, crossing_pairs
        edge = remaining[0]
        for target in available:
            if target in used:
                continue
            for inserted in graph_one_crossing_insertions(current, edges[edge], edges[target], audit):
                result = visit(inserted, remaining[1:], used | {target}, crossing_pairs + [sorted([edge, target])])
                if result is not None:
                    return result
        return None

    return visit(rotation, list(missing), set(), [])


def graph_dense_component_obstruction(n, edges):
    """A disconnected candidate is safely rejected only by an explicit girth bound."""
    for vertices in graph_components(n, edges):
        relabel = {u: i for i, u in enumerate(sorted(vertices))}
        component_edges = [[relabel[u], relabel[v]] for u, v in edges if u in vertices]
        if len(vertices) >= 3 and graph_girth_lower_bound(len(vertices), component_edges) > 0:
            return True
    return False


def graph_matching_search(n, edges, k, automorphisms, prove_absence=False):
    audit = {"deleted_edges": k, "deletion_sets": 0, "deletion_orbits": 0,
             "disconnected_obstructions": 0, "rotation_assignments": 0,
             "planar_rotation_systems": 0, "insertion_candidates": 0,
             "planar_insertions": 0, "successful_reinsertions": 0}
    girth = graph_girth(n, edges)
    for removed, orbit_size in graph_edge_orbits(n, edges, k, automorphisms):
        audit["deletion_sets"] += orbit_size
        audit["deletion_orbits"] += 1
        remaining = [e for i, e in enumerate(edges) if i not in removed]
        if len(graph_components(n, remaining)) != 1:
            if graph_dense_component_obstruction(n, remaining):
                audit["disconnected_obstructions"] += 1
                continue
            graph_require(not prove_absence, "disconnected deletion base is outside this finite proof method")
            continue
        face_length = None
        if girth is not None and 2 * len(remaining) == girth * (2 - n + len(remaining)):
            face_length = girth
        for rotation in graph_rotation_candidates(n, remaining, audit=audit, required_face_length=face_length):
            audit["planar_rotation_systems"] += 1
            result = graph_reinsert_matching(rotation, edges, removed, audit)
            if result is not None:
                audit["successful_reinsertions"] += 1
                return result, audit
    return None, audit


@graph_functools.lru_cache(maxsize=8)
def graph_matching_absence_cached(n, immutable_edges, k):
    edges = [list(e) for e in immutable_edges]
    graph_require(graph_girth_lower_bound(n, edges) >= k,
                  "matching reduction requires a proved skewness lower bound")
    automorphisms = graph_automorphisms(n, edges)
    result, audit = graph_matching_search(n, edges, k, automorphisms, prove_absence=True)
    graph_require(result is None, "a drawing contradicts the claimed crossing lower bound")
    return tuple(sorted(audit.items()))


def graph_visual_symmetries(n, edges, planar, surface_rotation, automorphisms, positions=None):
    edge_id = {tuple(e): i for i, e in enumerate(edges)}
    crossings = planar["crossings"]
    crossing_id = {tuple(pair): i for i, pair in enumerate(crossings)}
    plane_group = []
    isometries = []
    surface_group = []
    for p in automorphisms:
        if graph_preserves_rotation(p, surface_rotation):
            surface_group.append(p)
        edge_map = [edge_id[tuple(sorted((p[u], p[v])))] for u, v in edges]
        image_crossings = [tuple(sorted((edge_map[a], edge_map[b]))) for a, b in crossings]
        if any(pair not in crossing_id for pair in image_crossings):
            continue
        extension = list(p) + [n + crossing_id[pair] for pair in image_crossings]
        route_preserved = True
        for i, (u, v) in enumerate(edges):
            mapped_order = [crossing_id[image_crossings[k]] for k in planar["edge_crossing_orders"][i]]
            if p[u] > p[v]:
                mapped_order.reverse()
            if mapped_order != planar["edge_crossing_orders"][edge_map[i]]:
                route_preserved = False
                break
        if not route_preserved or not graph_preserves_rotation(extension, planar["rotation"]):
            continue
        if "outer_face" in planar:
            image_face = [extension[u] for u in planar["outer_face"]]
            if not (graph_cyclic_equal(image_face, planar["outer_face"])
                    or graph_cyclic_equal(image_face, list(reversed(planar["outer_face"])))):
                continue
        plane_group.append(p)
        if positions is not None:
            preserved = True
            for u in range(len(positions)):
                for v in range(u):
                    d = sum((positions[u][j] - positions[v][j]) ** 2 for j in range(2))
                    image_d = sum((positions[extension[u]][j] - positions[extension[v]][j]) ** 2 for j in range(2))
                    if d != image_d:
                        preserved = False
                        break
                if not preserved:
                    break
            if preserved:
                isometries.append(p)
    return plane_group, surface_group, isometries


def verify_graph(c):
    graph_require(type(c) is dict and c.get("kind") == "graph", "wrong certificate kind")
    n, edges = c["n"], c["edges"]
    graph_validate(n, edges)
    planar_edges, paths = graph_planarization(n, edges, c["planar"])
    positions = None
    if "positions" in c["planar"]:
        graph_require("outer_face" in c["planar"], "geometric plane witness must declare its outer face")
        positions = graph_check_positions(planar_edges, c["planar"]["rotation"],
                                         c["planar"]["positions"], c["planar"]["outer_face"])
    surface = c["surface"]
    genus = surface["genus"]
    graph_require(type(genus) is int and genus >= 0, "genus must be a nonnegative integer")
    graph_require(graph_rotation_characteristic(n, edges, surface["rotation"]) == 2 - 2 * genus,
                  "surface rotation and claimed genus disagree")
    genus_lower = graph_genus_lower_bound(n, edges)
    graph_require(genus == genus_lower, "claimed minimum genus has no matching lower bound")
    lower = c["lower_bound"]
    girth = graph_girth(n, edges)
    base_lower = graph_girth_lower_bound(n, edges)
    graph_require(graph_json_equal(lower["girth"], girth), "claimed girth differs from exact shortest-cycle search")
    graph_require(type(lower["value"]) is int, "crossing lower bound must be integral")
    if lower["method"] == "girth-deletion":
        graph_require(lower["value"] == base_lower, "girth-deletion bound is wrong")
    elif lower["method"] == "exhaustive-matching-extension":
        k = lower["value"] - 1
        graph_require(1 <= k <= 3 and base_lower >= k, "unsupported or unjustified exhaustive bound")
        audit = dict(graph_matching_absence_cached(n, tuple(map(tuple, edges)), k))
        graph_require(graph_json_equal(lower["audit"], audit), "exhaustive enumeration audit differs")
    else:
        raise ValueError("graph certificate: unknown lower-bound proof method")
    graph_require(lower["value"] == c["planar"]["claimed_crossings"],
                  "crossing minimum requires equal certified lower and upper bounds")
    automorphisms = graph_automorphisms(n, edges)
    symmetry = c["symmetry"]
    graph_require(symmetry["ambient_group"] == "cellular-map homeomorphisms, allowing global orientation reversal; plane maps fix the outer face",
                  "unsupported visual symmetry ambient group")
    graph_require(graph_json_equal(symmetry["automorphisms"], automorphisms), "graph automorphism list is not complete and exact")
    plane_group, surface_group, isometries = graph_visual_symmetries(
        n, edges, c["planar"], surface["rotation"], automorphisms, positions)
    graph_require(graph_json_equal(symmetry["plane_automorphisms"], plane_group), "plane map symmetry list differs")
    graph_require(graph_json_equal(symmetry["surface_automorphisms"], surface_group), "surface map symmetry list differs")
    graph_require(graph_json_equal(symmetry["plane_euclidean_isometries"], isometries), "Euclidean plane symmetry list differs")
    typed_order = None
    typed_plane_order = None
    typed_surface_order = None
    if "vertex_colors" in c:
        colors = c["vertex_colors"]
        graph_require(type(colors) is list and len(colors) == n and all(type(x) is int for x in colors),
                      "vertex colors must be integral and total")
        typed = graph_automorphisms(n, edges, colors)
        graph_require(graph_json_equal(symmetry["color_preserving_automorphisms"], typed), "typed graph automorphism list differs")
        typed_order = len(typed)
        typed_set = set(map(tuple, typed))
        typed_plane = [p for p in plane_group if tuple(p) in typed_set]
        typed_surface = [p for p in surface_group if tuple(p) in typed_set]
        graph_require(graph_json_equal(symmetry["color_preserving_plane_automorphisms"], typed_plane),
                      "typed plane symmetry list differs")
        graph_require(graph_json_equal(symmetry["color_preserving_surface_automorphisms"], typed_surface),
                      "typed surface symmetry list differs")
        typed_plane_order = len(typed_plane)
        typed_surface_order = len(typed_surface)
    if "incidental_example" in c:
        example = c["incidental_example"]
        example_edges, _ = graph_planarization(n, edges, example)
        if "positions" in example:
            graph_check_positions(example_edges, example["rotation"], example["positions"], example.get("outer_face"))
        graph_require(example["claimed_crossings"] > lower["value"],
                      "eliminable crossing example must exceed the proved minimum")
    return {"id": c.get("id"), "crossing_number": lower["value"], "genus": genus,
            "girth": girth, "vertices": n, "edges": len(edges),
            "planarization_faces": len(graph_face_walks(c["planar"]["rotation"])),
            "surface_faces": len(graph_face_walks(surface["rotation"])),
            "automorphism_order": len(automorphisms), "typed_automorphism_order": typed_order,
            "typed_plane_map_symmetry_order": typed_plane_order,
            "typed_surface_map_symmetry_order": typed_surface_order,
            "plane_map_symmetry_order": len(plane_group), "surface_map_symmetry_order": len(surface_group),
            "plane_euclidean_symmetry_order": len(isometries),
            "verified_rational_drawing": positions is not None}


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
