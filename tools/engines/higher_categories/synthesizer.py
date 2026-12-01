#!/usr/bin/env python3
"""Q79 deterministic exact synthesis. Python standard library only.

This program produces finite witnesses; checker.py is an independent program.
Dispatch depends only on the declared calculus kind, never on a world name.
"""
from collections import Counter, deque
from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys


LIMIT = 20000


def demand(condition, message):
    if not condition:
        raise ValueError(message)


def integer(x, lo, hi, name):
    demand(type(x) is int and lo <= x <= hi, name + " is outside its integer range")
    return x


def strings(xs, name, distinct=True, minimum=1, maximum=64):
    demand(isinstance(xs, list) and minimum <= len(xs) <= maximum, name + " has invalid length")
    demand(all(isinstance(x, str) and 0 < len(x) <= 128 for x in xs), name + " must be nonempty strings")
    demand(not distinct or len(set(xs)) == len(xs), name + " must be distinct")
    return xs


def rational(x):
    demand(isinstance(x, str) and len(x) <= 128, "rational must be a bounded string")
    demand(re.fullmatch(r'[+-]?\d+(?:/\d+|\.\d+)?',x) is not None, "unsupported rational literal")
    try:
        q = Fraction(x)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("invalid rational") from exc
    return q


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def result_for(job):
    return {"id": job["id"], "kind": job["kind"], "states": [], "moves": [], "faces": [], "claims": {}, "d2": []}


def state(r, label, data):
    sid = "s" + str(len(r["states"]))
    r["states"].append({"id": sid, "label": label, "data": data})
    return sid


def move(r, source, target, rule, witness):
    mid = "m" + str(len(r["moves"]))
    r["moves"].append({"id": mid, "source": source, "target": target, "rule": rule, "witness": witness})
    return mid


def targets(r):
    for s in r["states"]:
        outgoing = [m for m in r["moves"] if m["source"] == s["id"]]
        if outgoing:
            r["d2"].append({"source": s["id"], "targets": [
                {"move": m["id"], "target": m["target"], "anchor": [80 + 60 * k, 360]}
                for k, m in enumerate(outgoing)],
                "delta2": 3600 if len(outgoing) > 1 else None,
                "radius2": 900 if len(outgoing) > 1 else None})
    return r


def planar(job):
    types = strings(job["types"], "wire types")
    lanes = strings(job["lanes"], "lanes", distinct=False, maximum=8)
    demand(all(t in types for t in lanes), "unknown lane type")
    gens = job["generators"]
    demand(isinstance(gens, dict) and 0 < len(gens) <= 32, "invalid generators")
    for name, g in gens.items():
        demand(isinstance(name, str) and name and isinstance(g, dict), "invalid generator record")
        demand(isinstance(g.get("in"), list) and isinstance(g.get("out"), list) and len(g["in"]) == len(g["out"]) == 1,
               "planar kernel requires unary generators")
        demand(g["in"][0] in types and g["out"][0] in types, "unknown generator port type")
    events = job["events"]
    demand(isinstance(events, list) and 1 <= len(events) <= 8, "invalid event count")
    strings([e["id"] for e in events], "event identifiers")
    end = list(lanes)
    chains = [[] for _ in lanes]
    by_id = {}
    for e in events:
        k = integer(e["lane"], 0, len(lanes) - 1, "lane index")
        demand(e["gen"] in gens, "unknown event generator")
        g = gens[e["gen"]]
        demand(end[k] == g["in"][0], "broken wire type at event " + e["id"])
        end[k] = g["out"][0]
        chains[k].append(e["id"])
        by_id[e["id"]] = e
    orders = []

    def extend(prefix, positions):
        if len(prefix) == len(events):
            orders.append(prefix)
            demand(len(orders) <= LIMIT, "planar enumeration cap exceeded")
            return
        for k, chain in enumerate(chains):
            if positions[k] < len(chain):
                nxt = positions[:]
                nxt[k] += 1
                extend(prefix + [chain[positions[k]]], nxt)

    extend([], [0] * len(lanes))
    r = result_for(job)
    ids = {}
    for order in orders:
        height = 60 * (len(events) + 1)
        boxes = []
        ys = {eid: 60 * (k + 1) for k, eid in enumerate(order)}
        for eid in order:
            e, g = by_id[eid], gens[by_id[eid]["gen"]]
            x, y = 80 * (e["lane"] + 1), ys[eid]
            boxes.append({"event": eid, "gen": e["gen"], "lane": e["lane"],
                          "rect": [x - 15, y - 10, x + 15, y + 10], "in": g["in"][0], "out": g["out"][0]})
        wires = []
        for k, chain in enumerate(chains):
            x, y, source, typ = 80 * (k + 1), 0, "input:" + str(k), lanes[k]
            for eid in chain:
                wires.append({"lane": k, "type": typ, "source": source, "target": eid + ":in", "points": [[x, y], [x, ys[eid] - 10]]})
                y, source, typ = ys[eid] + 10, eid + ":out", gens[by_id[eid]["gen"]]["out"][0]
            wires.append({"lane": k, "type": typ, "source": source, "target": "output:" + str(k), "points": [[x, y], [x, height]]})
        ids[tuple(order)] = state(r, " · ".join(order), {"order": order, "boxes": boxes, "wires": wires,
            "height": height, "boundary_in": lanes, "boundary_out": end})
    for order in orders:
        for k in range(len(order) - 1):
            if by_id[order[k]]["lane"] != by_id[order[k + 1]]["lane"]:
                new = order[:]
                new[k:k + 2] = new[k:k + 2][::-1]
                move(r, ids[tuple(order)], ids[tuple(new)], "interchange", {"position": k, "events": order[k:k + 2]})
    r["claims"] = {"tier": "A2", "interleavings": len(orders), "end_types": end}
    return targets(r)


def closest_squared(a0, b0, a1, b1):
    u = [Fraction(a0[i] - b0[i]) for i in range(len(a0))]
    v = [Fraction(a1[i] - b1[i]) - u[i] for i in range(len(a0))]
    vv = sum(x * x for x in v)
    t = max(Fraction(0), min(Fraction(1), -sum(x * y for x, y in zip(u, v)) / vv)) if vv else Fraction(0)
    return sum((x + t * y) ** 2 for x, y in zip(u, v)), t


def scalars(job):
    labels = strings(job["labels"], "scalar labels", maximum=2)
    demand(len(labels) == 2, "exactly two scalar labels required")
    frames = [[[120, 80], [120, 200]], [[180, 140], [60, 140]], [[120, 200], [120, 80]]]
    r = result_for(job)
    for k, centers in enumerate(frames):
        state(r, "scalar frame " + str(k), {"disks": [
            {"label": label, "center": center, "radius": 10, "in": [], "out": []}
            for label, center in zip(labels, centers)]})
    for k in range(len(frames) - 1):
        distance, t = closest_squared(*frames[k], *frames[k + 1])
        demand(distance > 400, "scalar collision")
        move(r, "s" + str(k), "s" + str(k + 1), "scalar_isotopy", {"minimum_distance2": str(distance), "minimizer": str(t)})
    r["claims"] = {"tier": "A2", "commutes": True, "scope": "End(I)"}
    return targets(r)


def trees(leaves):
    if len(leaves) == 1:
        return [leaves[0]]
    return [[left, right] for k in range(1, len(leaves)) for left in trees(leaves[:k]) for right in trees(leaves[k:])]


def tree_label(t):
    return t if isinstance(t, str) else "(" + tree_label(t[0]) + " " + tree_label(t[1]) + ")"


def leaf_count(t):
    return 1 if isinstance(t, str) else leaf_count(t[0]) + leaf_count(t[1])


def loday(t):
    if isinstance(t, str):
        return []
    return loday(t[0]) + [leaf_count(t[0]) * leaf_count(t[1])] + loday(t[1])


def rotations(t, path=()):
    if isinstance(t, str):
        return []
    out = []
    if isinstance(t[0], list):
        a, b, c = t[0][0], t[0][1], t[1]
        out.append(([a, [b, c]], list(path), (a, b, c)))
    for side in [0, 1]:
        for child, subpath, triple in rotations(t[side], path + (side,)):
            pair = [t[0], t[1]]
            pair[side] = child
            out.append((pair, subpath, triple))
    return out


def polygon_cycle(vertices, edges):
    members = set(vertices)
    adjacency = {v: [] for v in vertices}
    for a, b in edges:
        if a in members and b in members:
            adjacency[a].append(b)
            adjacency[b].append(a)
    demand(all(len(ns) == 2 for ns in adjacency.values()), "nonpolygon two-face")
    key = lambda s: int(s[1:])
    start = min(vertices, key=key)
    cycle = [start, min(adjacency[start], key=key)]
    while True:
        ns = adjacency[cycle[-1]]
        nxt = ns[0] if ns[0] != cycle[-2] else ns[1]
        if nxt == start:
            break
        demand(nxt not in cycle, "broken polygon cycle")
        cycle.append(nxt)
    demand(len(cycle) == len(vertices), "disconnected polygon")
    return cycle


def paths_on_cycle(cycle, split, edge_moves):
    first = [edge_moves[(cycle[k], cycle[k + 1])] for k in range(split)]
    reverse_vertices = [cycle[0]] + list(reversed(cycle[split:]))
    second = [edge_moves[(a, b)] for a, b in zip(reverse_vertices, reverse_vertices[1:])]
    return [first, second]


def associahedron_data(job, leaves, weight=None):
    ts = trees(leaves)
    r = result_for(job)
    indices = {}
    for t in ts:
        indices[canonical(t)] = state(r, tree_label(t), {"tree": t, "coords": loday(t)})
    edge_moves, edges = {}, []
    for t in ts:
        source = indices[canonical(t)]
        for new, path, triple in rotations(t):
            target = indices[canonical(new)]
            q = Fraction(1) if weight is None else weight(*triple)
            edge_moves[(source, target)] = move(r, source, target, "associator", {"path": path, "direction": 1, "weight": str(q)})
            edge_moves[(target, source)] = move(r, target, source, "associator", {"path": path, "direction": -1, "weight": str(1 / q)})
            edges.append([source, target])
    n = len(leaves)
    facets = []
    for i in range(n - 1):
        for j in range(i, n - 1):
            if i == 0 and j == n - 2:
                continue
            k = j - i + 1
            bound = k * (k + 1) // 2
            vs = [s["id"] for s in r["states"] if sum(s["data"]["coords"][i:j + 1]) == bound]
            facets.append({"interval": [i, j], "bound": bound, "vertices": vs})
    face_sets = set()
    if n >= 4:
        for fs in combinations(facets, n - 4):
            vs = set(s["id"] for s in r["states"])
            for f in fs:
                vs.intersection_update(f["vertices"])
            if len(vs) in [4, 5]:
                face_sets.add(tuple(sorted(vs, key=lambda s: int(s[1:]))))
    by_move = {m["id"]: m for m in r["moves"]}
    for vs in sorted(face_sets, key=lambda v: tuple(int(s[1:]) for s in v)):
        cycle = polygon_cycle(list(vs), edges)
        paths = paths_on_cycle(cycle, len(cycle) // 2, edge_moves)
        products = []
        for p in paths:
            q = Fraction(1)
            for mid in p:
                q *= Fraction(by_move[mid]["witness"]["weight"])
            products.append(q)
        r["faces"].append({"id": "f" + str(len(r["faces"])), "paths": paths, "boundary": cycle,
                           "kind": "pentagon" if len(cycle) == 5 else "square", "products": [str(x) for x in products],
                           "defect": str(products[0] / products[1]), "coherent": products[0] == products[1]})
    sizes = Counter(str(len(f["boundary"])) for f in r["faces"])
    r["geometry"] = {"dimension": n - 2, "sum": n * (n - 1) // 2, "facets": facets, "edges": edges}
    r["claims"] = {"tier": "L", "vertices": len(ts), "edges": len(edges), "faces": len(r["faces"]), "face_sizes": dict(sorted(sizes.items()))}
    return r


def associahedron(job):
    leaves = strings(job["leaves"], "leaves", minimum=3, maximum=6)
    return targets(associahedron_data(job, leaves))


def free_reduce(word):
    out = []
    for x in word:
        if out and out[-1] == -x:
            out.pop()
        else:
            out.append(x)
    return out


def inverse_word(word):
    return [-x for x in reversed(word)]


def artin(n, word):
    images = [[k + 1] for k in range(n)]
    for letter in word:
        i = abs(letter)
        mapping = {k + 1: [k + 1] for k in range(n)}
        if letter > 0:
            mapping[i], mapping[i + 1] = [i, i + 1, -i], [i]
        else:
            mapping[i], mapping[i + 1] = [i + 1], [-(i + 1), i, i + 1]
        nxt = []
        for image in images:
            expanded = []
            for x in image:
                replacement = mapping[abs(x)]
                expanded.extend(replacement if x > 0 else inverse_word(replacement))
            nxt.append(free_reduce(expanded))
        images = nxt
        demand(sum(map(len, images)) <= 200000, "Artin action expansion cap exceeded")
    return images


def inversions(p):
    return sum(a > b for i, a in enumerate(p) for b in p[i + 1:])


def permutation_of(n, word):
    p = list(range(n))
    for x in word:
        i = abs(x) - 1
        p[i], p[i + 1] = p[i + 1], p[i]
    return p


def permutohedron(job):
    n = integer(job["n"], 3, 4, "permutation rank")
    higher = job.get("higher_coherence", "none")
    demand(higher in ["none", "adjoin_rank3_cell"], "unknown higher coherence policy")
    demand(higher == "none" or n == 4, "rank-three coherence requires four strands")
    ps = list(permutations(range(n)))
    r, ids = result_for(job), {}
    for p in ps:
        ids[p] = state(r, " ".join(str(i + 1) for i in p), {"permutation": list(p), "coords": [p.index(i) + 1 for i in range(n)], "inversions": inversions(p)})
    edges, edge_moves = [], {}
    for p in ps:
        for i in range(n - 1):
            q = list(p)
            q[i], q[i + 1] = q[i + 1], q[i]
            q = tuple(q)
            sign = 1 if p[i] < p[i + 1] else -1
            a, b = ids[p], ids[q]
            edge_moves[(a, b)] = move(r, a, b, "crossing", {"index": i + 1, "sign": sign})
            if sign == 1:
                edges.append([a, b])
    facets = []
    for k in range(1, n):
        for subset in combinations(range(n), k):
            vs = [ids[p] for p in ps if set(p[:k]) == set(subset)]
            facets.append({"subset": list(subset), "bound": k * (k + 1) // 2, "vertices": vs})
    sets = [list(ids.values())] if n == 3 else [f["vertices"] for f in facets]
    by_state = {s["id"]: s for s in r["states"]}
    by_move = {m["id"]: m for m in r["moves"]}
    for vs in sets:
        cycle = polygon_cycle(vs, edges)
        low = min(cycle, key=lambda s: by_state[s]["data"]["inversions"])
        j = cycle.index(low)
        cycle = cycle[j:] + cycle[:j]
        high = max(cycle, key=lambda s: by_state[s]["data"]["inversions"])
        paths = paths_on_cycle(cycle, cycle.index(high), edge_moves)
        words = [[by_move[mid]["witness"]["index"] * by_move[mid]["witness"]["sign"] for mid in path] for path in paths]
        demand(artin(n, words[0]) == artin(n, words[1]), "coherence polygon failed Artin equality")
        r["faces"].append({"id": "f" + str(len(r["faces"])), "paths": paths, "boundary": cycle,
                           "kind": "yang_baxter" if len(cycle) == 6 else "far_commutation", "words": words, "coherent": True})
    sizes = Counter(str(len(f["boundary"])) for f in r["faces"])
    r["geometry"] = {"dimension": n - 1, "sum": n * (n + 1) // 2, "facets": facets, "edges": edges}
    if higher == "adjoin_rank3_cell":
        direction = [6, -11, 4, 1]
        oriented = []
        disks = [[], []]
        oriented_cycles = {}
        for facet, face in zip(facets, r["faces"]):
            subset = set(facet["subset"])
            normal = [-int(i in subset) + int(3 in subset) for i in range(3)]
            cycle = face["boundary"]
            points = [by_state[s]["data"]["coords"][:3] for s in cycle]
            u = [points[1][i] - points[0][i] for i in range(3)]
            v = [points[2][i] - points[1][i] for i in range(3)]
            cross = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
            dot = sum(a * b for a, b in zip(cross, normal))
            demand(dot != 0, "degenerate rank-three facet orientation")
            orientation = 1 if dot > 0 else -1
            oriented.append({"face": face["id"], "orientation": orientation})
            oriented_cycles[face["id"]] = cycle if orientation == 1 else cycle[::-1]
            side = sum(direction[i] for i in subset)
            demand(side != 0, "non-generic rank-three cutting direction")
            disks[0 if side < 0 else 1].append(face["id"])
        directed = Counter()
        for fid in disks[0]:
            cycle = oriented_cycles[fid]
            directed.update(zip(cycle, cycle[1:] + cycle[:1]))
        rim = {(a, b) for (a, b), count in directed.items() if count > directed.get((b, a), 0)}
        next_vertex = {a: b for a, b in rim}
        demand(len(next_vertex) == len(rim) and rim, "rank-three disk boundary branches")
        start = min(next_vertex, key=lambda s: int(s[1:]))
        boundary = [start]
        while next_vertex[boundary[-1]] != start:
            nxt = next_vertex[boundary[-1]]
            demand(nxt not in boundary, "rank-three disk has multiple rim cycles")
            boundary.append(nxt)
        demand(len(boundary) == len(rim), "rank-three rim is disconnected")
        low = min(boundary, key=lambda s: by_state[s]["data"]["inversions"])
        start_index = boundary.index(low)
        boundary = boundary[start_index:] + boundary[:start_index]
        high = max(boundary, key=lambda s: by_state[s]["data"]["inversions"])
        rim_paths = paths_on_cycle(boundary, boundary.index(high), edge_moves)
        demand(all(len(path) == 6 and all(by_move[mid]["witness"]["sign"] == 1 for mid in path) for path in rim_paths),
               "rank-three rim is not a positive reduced-word bigon")
        face_by_id = {f["id"]: f for f in r["faces"]}
        movies = []
        for disk in disks:
            initial = (tuple(rim_paths[0]), 0)
            final = (tuple(rim_paths[1]), (1 << len(disk)) - 1)
            previous = {initial: None}
            queue = deque([initial])
            while queue and final not in previous:
                current_path, used = queue.popleft()
                for k, fid in enumerate(disk):
                    if used & (1 << k):
                        continue
                    alternatives = face_by_id[fid]["paths"]
                    for source_path, target_path in [alternatives, alternatives[::-1]]:
                        for pos in range(len(current_path) - len(source_path) + 1):
                            if current_path[pos:pos + len(source_path)] != tuple(source_path):
                                continue
                            new_path = current_path[:pos] + tuple(target_path) + current_path[pos + len(source_path):]
                            key = (new_path, used | (1 << k))
                            if key not in previous:
                                demand(len(previous) < LIMIT, "rank-three movie search cap exceeded")
                                previous[key] = ((current_path, used), fid)
                                queue.append(key)
            demand(final in previous, "rank-three disk has no positive face-by-face movie")
            current, paths, crossed_faces = final, [list(final[0])], []
            while current != initial:
                parent, fid = previous[current]
                crossed_faces.append(fid)
                paths.append(list(parent[0]))
                current = parent
            movies.append({"paths": list(reversed(paths)), "faces": list(reversed(crossed_faces))})
        r["geometry"]["rank3_cell"] = {"basis": "E3_generator", "vertex_dimension": 0, "direction": direction,
            "oriented_faces": oriented, "disks": disks, "boundary": boundary, "movies": movies}
    r["claims"] = {"tier": "A3", "vertices": len(ps), "edges": len(edges), "faces": len(sets), "face_sizes": dict(sorted(sizes.items()))}
    return targets(r)


def braid_geometry(types, word, mode):
    if mode == 2 and word:
        return []
    n = len(types)
    p = list(range(n))
    paths = [[[40 * (i + 1), 0, 0] + ([0] if mode == 4 else [])] for i in range(n)]
    if not word:
        for i in range(n):
            paths[i].append([40 * (i + 1), 40, 0] + ([0] if mode == 4 else []))
    for k, letter in enumerate(word):
        i, sign = abs(letter) - 1, 1 if letter > 0 else -1
        after = p[:]
        after[i], after[i + 1] = after[i + 1], after[i]
        for position, label in enumerate(p):
            end_pos = after.index(label)
            x0, x1 = 40 * (position + 1), 40 * (end_pos + 1)
            z = (10 * sign if position == i else -10 * sign) if position in [i, i + 1] else 0
            paths[label].append([(x0 + x1) // 2, 40 * k + 20, z] + ([0] if mode == 4 else []))
            paths[label].append([x1, 40 * k + 40, 0] + ([0] if mode == 4 else []))
        p = after
    return [{"label": i, "type": types[i], "points": paths[i]} for i in range(n)]


def braid_state(types, word, mode):
    p = permutation_of(len(types), word)
    return {"word": list(word), "permutation": p, "output_types": [types[i] for i in p], "artin": artin(len(types), word),
            "exponent": sum(1 if i > 0 else -1 for i in word), "strands": braid_geometry(types, word, mode), "ambient_dimension": mode}


def fan():
    return {"loop": [[1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0], [1, 0, 0]], "apex": [0, 0, 1],
            "triangles": [[0, 1], [1, 2], [2, 3], [3, 4]], "topology": "relative-vector"}


def braid_neighbors(w, n, mode, max_length):
    w = list(w)
    for pos in range(len(w) - 1):
        a, b = w[pos:pos + 2]
        if a == -b:
            yield tuple(w[:pos] + w[pos + 2:]), "R2", {"position": pos, "before": [a, b], "after": []}
        elif mode == 4 and a == b:
            yield tuple(w[:pos] + w[pos + 2:]), "symmetric", {"position": pos, "before": [a, b], "after": [], "fan": fan()}
        if abs(abs(a) - abs(b)) > 1:
            yield tuple(w[:pos] + [b, a] + w[pos + 2:]), "far", {"position": pos, "before": [a, b], "after": [b, a]}
    for pos in range(len(w) - 2):
        a, b, c = w[pos:pos + 3]
        if a == c and a * b > 0 and abs(abs(a) - abs(b)) == 1:
            yield tuple(w[:pos] + [b, a, b] + w[pos + 3:]), "R3", {"position": pos, "before": [a, b, c], "after": [b, a, b]}
    if len(w) + 2 <= max_length:
        for pos in range(len(w) + 1):
            for i in range(1, n):
                for sign in [1, -1]:
                    local = [sign * i, -sign * i]
                    yield tuple(w[:pos] + local + w[pos:]), "R2_inverse", {"position": pos, "before": [], "after": local}


def braid(job):
    types = strings(job["strands"], "strand types", distinct=False, maximum=8)
    mode = integer(job["mode"], 2, 4, "ambient dimension")
    maximum = integer(job["max_steps"], 0, 8, "movie depth")
    start, goal = job["start"], job["goal"]
    for w in [start, goal]:
        demand(isinstance(w, list) and len(w) <= 24, "invalid braid word")
        demand(all(type(i) is int and 1 <= abs(i) < len(types) for i in w), "invalid braid generator")
    r = result_for(job)
    a, b = braid_state(types, start, mode), braid_state(types, goal, mode)
    max_length = max(len(start), len(goal)) + 2
    search = {"max_steps": maximum, "visited": 0, "max_word_length": max_length}
    if mode == 2 and (start or goal):
        state(r, str(start), a)
        if start != goal:
            state(r, str(goal), b)
        r["claims"] = {"status": "no_planar_embedding", "equivalent": None, "tier": "U2", "search": search}
        return targets(r)
    invariant = "artin" if mode == 3 else "permutation"
    if a[invariant] != b[invariant]:
        state(r, str(start), a)
        state(r, str(goal), b)
        r["claims"] = {"status": "separated", "equivalent": False, "tier": "U" + str(mode), "search": search,
                       "obstruction": {"invariant": invariant, "left": a[invariant], "right": b[invariant]}}
        return targets(r)
    initial, target = tuple(start), tuple(goal)
    seen = {initial: None}
    depths = {initial: 0}
    queue = deque([initial])
    exhausted = False
    while queue and target not in seen:
        w = queue.popleft()
        if depths[w] >= maximum:
            continue
        for nxt, rule, witness in braid_neighbors(w, len(types), mode, max_length):
            if nxt in seen:
                continue
            seen[nxt] = (w, rule, witness)
            depths[nxt] = depths[w] + 1
            queue.append(nxt)
            if nxt == target:
                break
            if len(seen) >= LIMIT:
                exhausted = True
                queue.clear()
                break
    search["visited"] = len(seen)
    if target not in seen:
        state(r, str(start), a)
        state(r, str(goal), b)
        r["claims"] = {"status": "unknown", "equivalent": True, "tier": "A" + str(mode), "search": search}
        if exhausted:
            r["claims"]["search"]["state_cap_reached"] = True
        return targets(r)
    trace = []
    cur = target
    while cur != initial:
        parent, rule, witness = seen[cur]
        trace.append((cur, rule, witness))
        cur = parent
    trace.reverse()
    previous = state(r, str(start), a)
    for w, rule, witness in trace:
        nxt = state(r, str(list(w)), braid_state(types, list(w), mode))
        move(r, previous, nxt, rule, witness)
        previous = nxt
    r["claims"] = {"status": "movie", "equivalent": True, "tier": "A" + str(mode), "search": search}
    return targets(r)


def projected_crossings(points):
    crossings = []
    n = len(points)
    for i in range(n):
        a, b = points[i], points[(i + 1) % n]
        ux, uy = b[0] - a[0], b[1] - a[1]
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            c, d = points[j], points[(j + 1) % n]
            vx, vy = d[0] - c[0], d[1] - c[1]
            det = ux * vy - uy * vx
            if det == 0:
                continue
            dx, dy = c[0] - a[0], c[1] - a[1]
            s = Fraction(dx * vy - dy * vx, det)
            t = Fraction(dx * uy - dy * ux, det)
            if not (0 < s < 1 and 0 < t < 1):
                continue
            zi, zj = a[2] + s * (b[2] - a[2]), c[2] + t * (d[2] - c[2])
            demand(zi != zj, "spatial knot self intersection")
            over = i if zi > zj else j
            sign = (1 if det > 0 else -1) * (1 if over == i else -1)
            crossings.append({"edges": [i, j], "parameters": [str(s), str(t)], "over": over, "sign": sign,
                              "point": [str(a[0] + s * ux), str(a[1] + s * uy)]})
    return crossings


def ribbon(job):
    delta = integer(job["delta"], -1, 1, "curl sign")
    demand(delta != 0, "curl sign must be nonzero")
    twist = integer(job["twist"], -1000, 1000, "framing twist")
    base = [[40, 40, 0], [160, 40, 0], [200, 0, 0], [0, 0, 0]]
    # Edge 0 crosses edge 2; its height determines the oriented crossing sign.
    curled = [[40, 40, 0], [160, 160, -10 * delta], [40, 160, 0], [160, 40, 0], [200, 0, 0], [0, 0, 0]]
    r = result_for(job)
    for label, points, t in [("before", base, twist), ("uncompensated curl", curled, twist), ("compensated curl", curled, twist - delta)]:
        crossings = projected_crossings(points)
        writhe = sum(c["sign"] for c in crossings)
        state(r, label, {"points": points, "crossings": crossings, "writhe": writhe, "twist": t, "self_linking": writhe + t})
    demand(r["states"][1]["data"]["writhe"] == delta, "curl template sign mismatch")
    move(r, "s0", "s2", "framed_R1", {"kernel": "standard_R1", "delta": delta, "twist_change": -delta})
    r["claims"] = {"tier": "L", "uncompensated_obstructed": True, "framing_preserved": True, "delta": delta}
    return targets(r)


def word_diagram(word):
    boxes, wires = [], []
    y = 0
    for k, symbol in enumerate(word):
        center = 60 * (k + 1)
        wires.append({"type": "A", "points": [[100, y], [100, center - 10]]})
        boxes.append({"symbol": symbol, "rect": [85, center - 10, 115, center + 10], "in": "A", "out": "A"})
        y = center + 10
    height = 60 * (len(word) + 1)
    wires.append({"type": "A", "points": [[100, y], [100, height]]})
    return {"word": list(word), "boxes": boxes, "wires": wires, "height": height}


def rewrite(job):
    alphabet = strings(job["alphabet"], "alphabet", maximum=16)
    coherence = job.get("coherence", "none")
    demand(coherence in ["none", "adjoin_joining_faces"], "unknown rewrite coherence policy")
    start = job["start"]
    demand(isinstance(start, list) and len(start) <= 16 and all(x in alphabet for x in start), "invalid initial word")
    rules = job["rules"]
    demand(isinstance(rules, list) and 1 <= len(rules) <= 64, "invalid rule list")
    strings([rule["id"] for rule in rules], "rule identifiers")
    for rule in rules:
        a, b = rule["lhs"], rule["rhs"]
        demand(isinstance(a, list) and isinstance(b, list) and 0 <= len(b) < len(a) <= 16, "rules must strictly decrease word length")
        demand(all(x in alphabet for x in a + b), "unknown rule symbol")
    r = result_for(job)
    queue = deque([tuple(start)])
    ids = {tuple(start): state(r, " ".join(start) or "identity", word_diagram(start))}
    outgoing = {}
    while queue:
        w = queue.popleft()
        outgoing[ids[w]] = []
        for rule in rules:
            a, b = rule["lhs"], rule["rhs"]
            for pos in range(len(w) - len(a) + 1):
                if list(w[pos:pos + len(a)]) != a:
                    continue
                nxt = w[:pos] + tuple(b) + w[pos + len(a):]
                if nxt not in ids:
                    demand(len(ids) < LIMIT, "reachable rewrite graph cap exceeded")
                    ids[nxt] = state(r, " ".join(nxt) or "identity", word_diagram(nxt))
                    queue.append(nxt)
                mid = move(r, ids[w], ids[nxt], "rewrite", {"rule": rule["id"], "position": pos, "redex": a, "contractum": b})
                outgoing[ids[w]].append(mid)
    by_move = {m["id"]: m for m in r["moves"]}

    def descendants(source):
        paths = {source: []}
        q = deque([source])
        while q:
            s = q.popleft()
            for mid in outgoing[s]:
                target = by_move[mid]["target"]
                if target not in paths:
                    paths[target] = paths[s] + [mid]
                    q.append(target)
        return paths

    for source, mids in outgoing.items():
        for left, right in combinations(mids, 2):
            lp, rp = descendants(by_move[left]["target"]), descendants(by_move[right]["target"])
            common = set(lp).intersection(rp)
            if common and coherence == "adjoin_joining_faces":
                target = min(common, key=lambda s: (len(lp[s]) + len(rp[s]), int(s[1:])))
                r["faces"].append({"id": "f" + str(len(r["faces"])), "paths": [[left] + lp[target], [right] + rp[target]],
                                   "boundary": [], "kind": "confluence", "coherent": True, "basis": "E3_generator"})
    normals = [s["id"] for s in r["states"] if not outgoing[s["id"]]]
    r["claims"] = {"tier": "L", "terminating": True, "complete_reachable_graph": True, "normal_forms": normals,
                   "confluent_from_start": len(normals) == 1, "nonjoinable_normal_forms": normals if len(normals) > 1 else [],
                   "coherence_basis": coherence}
    return targets(r)


def cochain(job):
    table = job["table"]
    demand(isinstance(table, list) and 1 <= len(table) <= 8, "invalid group size")
    n = len(table)
    demand(all(isinstance(row, list) and len(row) == n and all(type(x) is int and 0 <= x < n for x in row) for row in table), "invalid multiplication table")
    demand(all(table[0][a] == table[a][0] == a for a in range(n)), "group identity must be zero")
    demand(all(table[table[a][b]][c] == table[a][table[b][c]] for a, b, c in product(range(n), repeat=3)), "multiplication is not associative")
    demand(all(any(table[a][b] == table[b][a] == 0 for b in range(n)) for a in range(n)), "group inverse missing")
    raw = job["omega"]
    demand(isinstance(raw, list) and len(raw) == n ** 3, "wrong cochain table length")
    values = [rational(x) for x in raw]
    demand(all(q != 0 for q in values), "associator values must be invertible")
    omega = lambda a, b, c: values[(a * n + b) * n + c]
    demand(all(omega(a, b, c) == 1 for a, b, c in product(range(n), repeat=3) if 0 in [a, b, c]), "cochain is not normalized")
    probe = job["probe"]
    demand(isinstance(probe, list) and len(probe) == 4 and all(type(a) is int and 0 <= a < n for a in probe), "invalid pentagon probe")
    leaves = ["g" + str(a) + "@" + str(k) for k, a in enumerate(probe)]
    leaf_values = dict(zip(leaves, probe))

    def total(t):
        return leaf_values[t] if isinstance(t, str) else table[total(t[0])][total(t[1])]

    r = associahedron_data(job, leaves, lambda a, b, c: omega(total(a), total(b), total(c)))
    for s in r["states"]:
        s["data"]["product"] = total(s["data"]["tree"])
    defects = []
    for a, b, c, d in product(range(n), repeat=4):
        defect = omega(b, c, d) * omega(a, table[b][c], d) * omega(a, b, c) / (omega(table[a][b], c, d) * omega(a, b, table[c][d]))
        defects.append({"tuple": [a, b, c, d], "value": str(defect)})
    bad = [d for d in defects if d["value"] != "1"]
    probe_defect = next(d["value"] for d in defects if d["tuple"] == probe)
    r["claims"] = {"tier": "U" if bad else "L", "coherent": not bad, "normalized": True, "defects": defects,
                   "probe_defect": probe_defect, "first_defect": bad[0] if bad else None}
    return targets(r)


HANDLERS = {"planar": planar, "scalars": scalars, "associahedron": associahedron, "permutohedron": permutohedron,
            "braid": braid, "ribbon": ribbon, "rewrite": rewrite, "cochain": cochain}


def synthesize(request):
    demand(isinstance(request, dict) and request.get("schema") == "q79.request.v1", "invalid request schema")
    demand(set(request)=={'schema','id','title','jobs'}, 'unknown or missing request field')
    strings([request.get("id"), request.get("title")], "request identity", distinct=False)
    jobs = request.get("jobs")
    demand(isinstance(jobs, list) and 1 <= len(jobs) <= 64, "invalid job list")
    demand(all(isinstance(job, dict) for job in jobs), "job must be a record")
    strings([job.get("id") for job in jobs], "job identifiers")
    output = []
    fields={'planar':{'types','generators','lanes','events'},'scalars':{'labels'},'associahedron':{'leaves'},
            'permutohedron':{'n'},'braid':{'strands','mode','start','goal','max_steps'},'ribbon':{'delta','twist'},
            'rewrite':{'alphabet','rules','start'},'cochain':{'table','omega','probe'}}
    for job in jobs:
        demand(job.get("kind") in HANDLERS, "unsupported calculus kind")
        required={'id','kind'}|fields[job['kind']]
        optional={'higher_coherence'} if job['kind']=='permutohedron' else {'coherence'} if job['kind']=='rewrite' else set()
        demand(required<=set(job)<=required|optional, 'unknown or missing calculus input field')
        if job['kind']=='planar':
            demand(all(set(e)=={'id','gen','lane'} for e in job['events']), 'invalid event fields')
            demand(all(set(g)=={'in','out'} for g in job['generators'].values()),'invalid generator fields')
        if job['kind']=='rewrite':
            demand(all(set(r)=={'id','lhs','rhs'} for r in job['rules']),'invalid rewrite rule fields')
        try:
            output.append(HANDLERS[job["kind"]](job))
        except KeyError as exc:
            raise ValueError("missing request field " + str(exc)) from exc
    return {"schema": "q79.certificate.v1", "request": json.loads(canonical(request)),
            "request_sha256": hashlib.sha256(canonical(request).encode("utf-8")).hexdigest(), "jobs": output}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        request = json.loads(args.request.read_text(encoding="utf-8"))
        certificate = synthesize(request)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(certificate, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (ValueError, TypeError, OSError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}), file=sys.stderr)
        return 1
    print(json.dumps({"status": "ok", "jobs": len(certificate["jobs"]), "output": str(args.output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
