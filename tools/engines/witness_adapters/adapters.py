"""Construct exact graph-cut and route interpretations from native operation tables."""

from collections import deque
from fractions import Fraction as F
from itertools import product
import math


def exact_feasibility(A, b):
    """Decide A x = b, x >= 0 by exact Phase I simplex with Bland's rule.

    Returns either a feasible x or a Farkas row y with y A >= 0, y b < 0.
    Tracks row transformations so infeasibility has an independently checkable
    rational certificate. Artificial variables may remain basic at value zero.
    """
    m, n = len(b), len(A[0])
    A = [[F(z) for z in row] for row in A]
    b = list(map(F, b))
    signs = [F(1) if z >= 0 else F(-1) for z in b]
    T = [[signs[i] * z for z in A[i]]
         + [F(i == k) for k in range(m)] for i in range(m)]
    rhs = [signs[i] * b[i] for i in range(m)]
    E = [[F(i == k) for k in range(m)] for i in range(m)]
    basis = [n + i for i in range(m)]
    cost = [F(0)] * n + [F(-1)] * m
    pivots = 0
    while True:
        cb = [cost[j] for j in basis]
        reduced = [cost[j] - sum(cb[i] * T[i][j] for i in range(m))
                   for j in range(n + m)]
        entering = next((j for j in range(n + m)
                         if j not in basis and reduced[j] > 0), None)
        if entering is None:
            objective = sum(cb[i] * rhs[i] for i in range(m))
            if objective == 0:
                x = [F(0)] * n
                for i, j in enumerate(basis):
                    if j < n:
                        x[j] = rhs[i]
                assert all(z >= 0 for z in x)
                assert all(sum(a * z for a, z in zip(row, x)) == v
                           for row, v in zip(A, b))
                return {"status": "feasible", "x": x, "pivots": pivots}
            assert objective < 0
            y = [signs[k] * sum(cb[i] * E[i][k] for i in range(m))
                 for k in range(m)]
            assert all(sum(y[i] * A[i][j] for i in range(m)) >= 0
                       for j in range(n))
            assert sum(y[i] * b[i] for i in range(m)) < 0
            return {"status": "infeasible", "y": y, "pivots": pivots}
        options = [(rhs[i] / T[i][entering], basis[i], i)
                   for i in range(m) if T[i][entering] > 0]
        if not options:
            raise AssertionError("Phase I objective is bounded above by zero")
        _, _, leaving = min(options)
        pivot = T[leaving][entering]
        T[leaving] = [z / pivot for z in T[leaving]]
        rhs[leaving] /= pivot
        E[leaving] = [z / pivot for z in E[leaving]]
        for i in range(m):
            if i == leaving:
                continue
            multiple = T[i][entering]
            if multiple:
                T[i] = [a - multiple * z
                        for a, z in zip(T[i], T[leaving])]
                rhs[i] -= multiple * rhs[leaving]
                E[i] = [a - multiple * z
                        for a, z in zip(E[i], E[leaving])]
        basis[leaving] = entering
        pivots += 1


def analyze_lattice(instance):
    """Validate raw operations, then derive all join-prime threshold tests."""
    states = list(instance["states"])
    if not states or not all(isinstance(s, str) for s in states) or len(set(states)) != len(states):
        raise ValueError("Native states must be nonempty and distinct")
    state_set = set(states)
    if set(instance.get("score", {})) != state_set:
        raise ValueError("The score table must have exactly the native state domain")
    for score in instance["score"].values():
        if type(score) not in (str, int):
            raise ValueError("An exact score must be an integer or rational string")
        try:
            F(score)
        except (ValueError, ZeroDivisionError) as error:
            raise ValueError("Invalid rational score") from error
    meet, join = instance["meet"], instance["join"]
    for table in (meet, join):
        if set(table) != state_set:
            raise ValueError("An operation table has the wrong domain")
        for x in states:
            if set(table[x]) != state_set or not set(table[x].values()) <= state_set:
                raise ValueError("An operation table is not total on native states")

    def fail(law, operands, lhs, rhs):
        return {"status": "law_failure", "law": law,
                "operands": operands, "left": lhs, "right": rhs}

    for table, name in ((meet, "meet"), (join, "join")):
        for x in states:
            if table[x][x] != x:
                return fail(name + " idempotence", [x], table[x][x], x)
        for x, y in product(states, repeat=2):
            if table[x][y] != table[y][x]:
                return fail(name + " commutativity", [x, y],
                            table[x][y], table[y][x])
        for x, y, z in product(states, repeat=3):
            lhs, rhs = table[table[x][y]][z], table[x][table[y][z]]
            if lhs != rhs:
                return fail(name + " associativity", [x, y, z], lhs, rhs)
    for x, y in product(states, repeat=2):
        for lhs, name in ((meet[x][join[x][y]], "meet absorption"),
                          (join[x][meet[x][y]], "join absorption")):
            if lhs != x:
                return fail(name, [x, y], lhs, x)
    for x, y, z in product(states, repeat=3):
        lhs, rhs = meet[x][join[y][z]], join[meet[x][y]][meet[x][z]]
        if lhs != rhs:
            return fail("distributivity", [x, y, z], lhs, rhs)
    bottom = next(x for x in states if all(meet[x][y] == x for y in states))
    top = next(x for x in states if all(join[x][y] == x for y in states))
    for key, derived in (("bottom", bottom), ("top", top)):
        if key in instance and instance[key] != derived:
            return fail("declared " + key, [], instance[key], derived)
    le = lambda x, y: meet[x][y] == x
    primes = [p for p in states if p != bottom and
              all(join[x][y] != p or x == p or y == p
                  for x, y in product(states, repeat=2))]
    features = {x: [int(le(p, x)) for p in primes] for x in states}
    covers = [(p, q) for p in primes for q in primes if p != q and le(p, q)
              and not any(r != p and r != q and le(p, r) and le(r, q)
                          for r in primes)]
    for x in states:
        decoded = bottom
        for p, bit in zip(primes, features[x]):
            if bit:
                decoded = join[decoded][p]
        assert decoded == x
    for x, y in product(states, repeat=2):
        assert features[meet[x][y]] == [a & b for a, b in zip(features[x], features[y])]
        assert features[join[x][y]] == [a | b for a, b in zip(features[x], features[y])]
    return {"status": "distributive", "states": states, "bottom": bottom,
            "top": top, "primes": primes, "features": features, "covers": covers,
            "target_nodes": {p: f"p:{i}" for i, p in enumerate(primes)}}


def fit_score(instance, structure):
    """Derive free unary terms and nonnegative directed pair-cut terms."""
    states, primes = structure["states"], structure["primes"]
    features = structure["features"]
    pairs = [(i, j) for i in range(len(primes)) for j in range(len(primes)) if i != j]
    U = [[1] + features[x] for x in states]
    V = [[features[x][i] * (1 - features[x][j]) for i, j in pairs] for x in states]
    A = [u + [-z for z in u] + v for u, v in zip(U, V)]
    f = [F(instance["score"][x]) for x in states]
    answer = exact_feasibility(A, f)
    if answer["status"] == "infeasible":
        y = answer["y"]
        norm = -sum(a * b for a, b in zip(y, f))
        y = [a / norm for a in y]
        assert all(sum(y[i] * U[i][j] for i in range(len(states))) == 0
                   for j in range(len(U[0])))
        assert all(sum(y[i] * V[i][j] for i in range(len(states))) >= 0
                   for j in range(len(pairs)))
        assert sum(a * b for a, b in zip(y, f)) == -1
        return {"status": "score_rejected", "dual": dict(zip(states, y)),
                "dual_score": F(-1), "pivots": answer["pivots"]}
    x, k = answer["x"], len(primes) + 1
    free = [x[i] - x[k + i] for i in range(k)]
    constant, unary = free[0], free[1:]
    interaction = {f"{primes[i]} -> {primes[j]}": x[2 * k + h]
                   for h, (i, j) in enumerate(pairs) if x[2 * k + h]}
    pair_values = [(primes[i], primes[j], x[2 * k + h])
                   for h, (i, j) in enumerate(pairs) if x[2 * k + h]]
    return {"status": "score_fitted", "constant": constant,
            "unary": dict(zip(primes, unary)), "interaction": interaction,
            "pair_values": pair_values, "pivots": answer["pivots"]}


def build_network(structure, fit, lower=None, upper=None):
    primes = structure["primes"]
    node = structure["target_nodes"]
    features = structure["features"]
    lower = structure["bottom"] if lower is None else lower
    upper = structure["top"] if upper is None else upper
    soft, hard = [], []
    for p, a in fit["unary"].items():
        if a > 0:
            soft.append((node[p], "@t", a, "unary"))
        elif a < 0:
            soft.append(("@s", node[p], -a, "unary"))
    soft += [(node[p], node[q], c, "pair") for p, q, c in fit["pair_values"]]
    W = sum((c for _, _, c, _ in soft), F(0))
    M = W + 1
    for p, q in structure["covers"]:
        hard.append((node[q], node[p], M, "order"))
    for p, on, allowed in zip(primes, features[lower], features[upper]):
        if on:
            hard.append(("@s", node[p], M, "lower"))
        if not allowed:
            hard.append((node[p], "@t", M, "upper"))
    offset = fit["constant"] + sum((a for a in fit["unary"].values() if a < 0), F(0))
    return {"vertices": ["@s"] + [node[p] for p in primes] + ["@t"], "arcs": soft + hard,
            "soft_sum": W, "hard_capacity": M, "offset": offset,
            "lower": lower, "upper": upper}


def min_cut(network):
    """Edmonds-Karp with exact rational residuals and a checked flow/cut pair."""
    vertices = network["vertices"]
    cap = {(u, v): F(0) for u in vertices for v in vertices}
    for u, v, c, _ in network["arcs"]:
        if c < 0:
            raise ValueError("A capacity is negative")
        cap[u, v] += F(c)
    residual = dict(cap)
    value, augmentations = F(0), 0
    while True:
        parent = {"@s": None}
        queue = deque(["@s"])
        while queue and "@t" not in parent:
            u = queue.popleft()
            for v in vertices:
                if v not in parent and residual[u, v] > 0:
                    parent[v] = u
                    queue.append(v)
        if "@t" not in parent:
            source_side = set(parent)
            break
        v, path = "@t", []
        while parent[v] is not None:
            u = parent[v]
            path.append((u, v))
            v = u
        amount = min(residual[e] for e in path)
        for u, v in path:
            residual[u, v] -= amount
            residual[v, u] += amount
        value += amount
        augmentations += 1
    net = {(u, v): cap[u, v] - residual[u, v] for u in vertices for v in vertices}
    flow = {(u, v): max(F(0), net[u, v]) for u in vertices for v in vertices}
    for u in vertices:
        balance = sum(flow[u, v] - flow[v, u] for v in vertices)
        assert balance == (value if u == "@s" else -value if u == "@t" else 0)
    assert all(0 <= flow[e] <= cap[e] for e in cap)
    cut_value = sum(c for (u, v), c in cap.items() if u in source_side and v not in source_side)
    assert cut_value == value
    return {"source_side": sorted(source_side), "capacity": cut_value,
            "flow": [(u, v, f) for (u, v), f in flow.items() if f],
            "augmentations": augmentations}


def decode_selection(instance, structure, source_side):
    target_selected = set(source_side) - {"@s"}
    inverse_nodes = {v: p for p, v in structure["target_nodes"].items()}
    if "@s" not in source_side or not target_selected <= set(inverse_nodes) or "@t" in source_side:
        raise ValueError("Invalid target cut")
    selected = {inverse_nodes[v] for v in target_selected}
    if any(q in selected and p not in selected for p, q in structure["covers"]):
        raise ValueError("A nonideal cut has no advertised native decoding")
    result = structure["bottom"]
    for p in structure["primes"]:
        if p in selected:
            result = instance["join"][result][p]
    assert set(p for p, bit in zip(structure["primes"], structure["features"][result]) if bit) == selected
    return result


def synthesize_lattice(instance, lower=None, upper=None):
    """Generic entry point; receives native tables and scores only."""
    structure = analyze_lattice(instance)
    if structure["status"] != "distributive":
        return structure
    fit = fit_score(instance, structure)
    if fit["status"] != "score_fitted":
        return {"status": fit["status"], "structure": structure, "fit": fit}
    if lower is not None and lower not in structure["states"]:
        raise ValueError("Unknown lower native bound")
    if upper is not None and upper not in structure["states"]:
        raise ValueError("Unknown upper native bound")
    network = build_network(structure, fit, lower, upper)
    result = min_cut(network)
    if result["capacity"] >= network["hard_capacity"]:
        return {"status": "empty_interval", "structure": structure, "fit": fit,
                "network": network, "result": result}
    native = decode_selection(instance, structure, result["source_side"])
    assert F(instance["score"][native]) == result["capacity"] + network["offset"]
    return {"status": "derived", "structure": structure, "fit": fit,
            "network": network, "result": result, "native": native,
            "native_score": F(instance["score"][native])}


def freeze(value):
    if isinstance(value, dict):
        if not all(isinstance(k, str) for k in value):
            raise ValueError("Observation record keys must be strings")
        return ("record", tuple((k, freeze(v)) for k, v in sorted(value.items())))
    if isinstance(value, list):
        return ("list", tuple(map(freeze, value)))
    if value is None:
        return ("null",)
    if isinstance(value, bool):
        return ("boolean", value)
    if isinstance(value, str):
        return ("string", value)
    if isinstance(value, int):
        return ("integer", value)
    if isinstance(value, float) and math.isfinite(value):
        return ("float", value.hex())
    raise ValueError("Observations must be finite typed JSON values")


def derive_routes(instance):
    """Coarsest uniform deterministic operational quotient, with native replay."""
    states, actions = instance["states"], instance["actions"]
    if (not states or not all(isinstance(s, str) for s in states)
            or not all(isinstance(a, str) for a in actions)
            or len(set(states)) != len(states) or len(set(actions)) != len(actions)):
        raise ValueError("Invalid native transition signature")
    goals = set(instance["goals"])
    obs = {s: (freeze(instance["observations"][s]), s in goals) for s in states}
    delta = instance["transitions"]
    if set(delta) != set(states) or set(instance["observations"]) != set(states):
        raise ValueError("Transitions and observations must cover exactly the native states")
    if instance["start"] not in states or not goals <= set(states):
        raise ValueError("Invalid start or goal")
    for s in states:
        if not set(delta[s]) <= set(actions) or not set(delta[s].values()) <= set(states):
            raise ValueError("Invalid native transition")

    def partition(signatures):
        ids = {}
        return {s: ids.setdefault(signatures[s], len(ids)) for s in states}

    ids = partition(obs)
    # Intern observation readings once; refinement uses fixed-size class IDs.
    obs = dict(ids)
    history = [len(set(ids.values()))]
    while True:
        signatures = {s: (obs[s], tuple(None if a not in delta[s]
                                         else ids[delta[s][a]] for a in actions)) for s in states}
        new = partition(signatures)
        if new == ids:
            break
        ids = new
        history.append(len(set(ids.values())))
    blocks = [[s for s in states if ids[s] == k] for k in range(len(set(ids.values())))]
    edges = [{a: ids[t] for a, t in delta[block[0]].items()} for block in blocks]
    qgoals = {ids[s] for s in goals}
    for s in states:
        assert edges[ids[s]] == {a: ids[t] for a, t in delta[s].items()}
        assert all(obs[s] == obs[t] for t in blocks[ids[s]])
    exact_length = instance.get("exact_length")
    if exact_length is not None and (type(exact_length) is not int or exact_length < 0):
        raise ValueError("An exact length must be a nonnegative integer")
    start = (ids[instance["start"]], 0)

    def next_nodes(node):
        q, length = node
        if exact_length is not None and length == exact_length:
            return []
        return [(a, (edges[q][a], length + 1 if exact_length is not None else 0))
                for a in actions if a in edges[q]]

    def accepting(node):
        q, length = node
        return q in qgoals and (exact_length is None or length == exact_length)

    parents, queue = {start: None}, deque([start])
    end = None
    while queue:
        node = queue.popleft()
        if accepting(node):
            end = node
            break
        for a, nxt in next_nodes(node):
            if nxt not in parents:
                parents[nxt] = (node, a)
                queue.append(nxt)
    if end is None:
        reachable = set(parents)
        assert not any(accepting(node) for node in reachable)
        assert all(v in reachable for node in reachable for _, v in next_nodes(node))
        return {"status": "no_path", "quotient_states": len(blocks),
                "blocks": blocks, "encoding": ids, "edges": edges,
                "refinement_sizes": history, "exact_length": exact_length,
                "closed_reachable_set": sorted(reachable)}
    word, q = [], end
    while parents[q] is not None:
        prev, a = parents[q]
        word.append(a)
        q = prev
    word.reverse()
    native_trace = [instance["start"]]
    for a in word:
        native_trace.append(delta[native_trace[-1]][a])
    assert native_trace[-1] in goals
    assert exact_length is None or len(word) == exact_length
    return {"status": "path", "quotient_states": len(blocks), "blocks": blocks,
            "encoding": ids, "edges": edges, "refinement_sizes": history,
            "exact_length": exact_length, "actions": word, "native_trace": native_trace}


def json_ready(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, dict):
        return {str(k): json_ready(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_ready(v) for v in value]
    return value
