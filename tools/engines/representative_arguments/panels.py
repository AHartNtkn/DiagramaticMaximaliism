#!/usr/bin/env python3
"""Derive finite graphical assembly certificates and native CRPQ readbacks.

Python 3.10+, standard library only. See README.md for the JSON schema.
The decision procedure has no mathematical cutoff. --limit is an optional
resource limit and returns UNKNOWN, never a positive or negative verdict.
"""
from __future__ import annotations

import itertools
from collections import defaultdict, deque
from dataclasses import dataclass

if not __debug__:
    raise RuntimeError("Run this proof checker without Python's -O/-OO flags")


def frozen(x):
    if isinstance(x, list):
        return tuple(map(frozen, x))
    return x


def labels(r):
    assert isinstance(r, (list, tuple)) and r, "A regular expression is a nonempty tagged list"
    tag = r[0]
    if tag == "lit":
        assert len(r) == 2 and isinstance(r[1], str)
        return {r[1]}
    if tag in ("eps", "zero"):
        assert len(r) == 1
        return set()
    assert tag in ("seq", "alt", "star", "plus"), "Unknown regular-expression constructor"
    if tag in ("star", "plus"):
        assert len(r) == 2
    return set().union(*(labels(t) for t in r[1:]))


@dataclass(frozen=True)
class FA:
    # All states are reachable and coaccessible, except the one-state empty FA.
    alphabet: tuple
    delta: tuple                 # delta[state][letter] is a tuple of states
    final: frozenset
    deterministic: bool

    @property
    def size(self):
        return len(self.delta)

    def accepts(self, word):
        current = {0}
        ix = {a: i for i, a in enumerate(self.alphabet)}
        for a in word:
            if a not in ix:
                return False
            current = {t for q in current for t in self.delta[q][ix[a]]}
        return bool(current & self.final)


def nfa(r, alphabet):
    edges = []

    def new():
        edges.append([])
        return len(edges) - 1

    def build(t):
        a, b = new(), new()
        tag = t[0]
        if tag == "lit":
            edges[a].append((t[1], b))
        elif tag == "eps":
            edges[a].append((None, b))
        elif tag == "zero":
            pass
        elif tag == "seq":
            last = a
            for u in t[1:]:
                c, d = build(u)
                edges[last].append((None, c))
                last = d
            edges[last].append((None, b))
        elif tag == "alt":
            for u in t[1:]:
                c, d = build(u)
                edges[a].append((None, c))
                edges[d].append((None, b))
        elif tag in ("star", "plus"):
            c, d = build(t[1])
            edges[a].append((None, c))
            edges[d].extend(((None, c), (None, b)))
            if tag == "star":
                edges[a].append((None, b))
        else:
            raise ValueError(tag)
        return a, b

    start, end = build(r)
    closures = []
    for q in range(len(edges)):
        seen, work = {q}, [q]
        while work:
            v = work.pop()
            for a, t in edges[v]:
                if a is None and t not in seen:
                    seen.add(t)
                    work.append(t)
        closures.append(seen)
    trans = []
    for q in range(len(edges)):
        trans.append(tuple(tuple(sorted({v for p in closures[q]
                                        for a, t in edges[p] if a == letter
                                        for v in closures[t]})) for letter in alphabet))
    finals = {q for q, c in enumerate(closures) if end in c}
    reachable, work = {start}, [start]
    while work:
        q = work.pop()
        for ts in trans[q]:
            for t in ts:
                if t not in reachable:
                    reachable.add(t)
                    work.append(t)
    live = set(finals)
    change = True
    while change:
        before = len(live)
        live.update(q for q in reachable if any(t in live for ts in trans[q] for t in ts))
        change = len(live) != before
    keep = reachable & live
    if start not in keep:
        return FA(alphabet, (tuple(() for _ in alphabet),), frozenset(), False)
    order = [start] + sorted(keep - {start})
    ix = {q: i for i, q in enumerate(order)}
    return FA(alphabet, tuple(tuple(tuple(ix[t] for t in ts if t in ix)
                                   for ts in trans[q]) for q in order),
              frozenset(ix[q] for q in finals & keep), False)


def determinize_minimize(a):
    states, ix = [frozenset({0})], {frozenset({0}): 0}
    trans = []
    for s in states:
        row = []
        for l in range(len(a.alphabet)):
            t = frozenset(v for q in s for v in a.delta[q][l])
            if t not in ix:
                ix[t] = len(states)
                states.append(t)
            row.append(ix[t])
        trans.append(tuple(row))
    finals = {i for i, s in enumerate(states) if s & a.final}
    colors = [int(i in finals) for i in range(len(states))]
    while True:
        signatures = [(int(i in finals), tuple(colors[t] for t in trans[i]))
                      for i in range(len(states))]
        lookup = {}
        refined = [lookup.setdefault(s, len(lookup)) for s in signatures]
        if refined == colors:
            break
        colors = refined
    reps = {}
    for i, c in enumerate(colors):
        reps.setdefault(c, i)
    initial = colors[0]
    good = {colors[i] for i in finals}
    changed = True
    while changed:
        old = len(good)
        good.update(c for c, i in reps.items() if any(colors[t] in good for t in trans[i]))
        changed = len(good) != old
    if initial not in good:
        return FA(a.alphabet, (tuple(() for _ in a.alphabet),), frozenset(), True)
    order, ren = [initial], {initial: 0}
    out = []
    for c in order:
        row = []
        for target in trans[reps[c]]:
            d = colors[target]
            if d not in good:
                row.append(())
            else:
                if d not in ren:
                    ren[d] = len(order)
                    order.append(d)
                row.append((ren[d],))
        out.append(tuple(row))
    return FA(a.alphabet, tuple(out), frozenset(ren[c] for c in order
              if reps[c] in finals), True)


def compile_fa(r, alphabet, deterministic=False):
    a = nfa(r, alphabet)
    d = determinize_minimize(a)
    # NFA fallback keeps the conclusion state bound linear in regex syntax size.
    return d if deterministic or d.size <= a.size else a


def close(rows):
    rows = list(rows)
    for k in range(len(rows)):
        bit, row = 1 << k, rows[k]
        for i in range(len(rows)):
            if rows[i] & bit:
                rows[i] |= row
    return tuple(rows)


def identity(n):
    return tuple(1 << i for i in range(n))


def reindex(rows, size, old_to_new, count, closure=False):
    out = [1 << i for i in range(count * size)]
    for v, dest in enumerate(old_to_new):
        if dest is None:
            continue
        for q in range(size):
            bits = rows[v * size + q]
            while bits:
                low = bits & -bits
                at = low.bit_length() - 1
                w, t = divmod(at, size)
                if old_to_new[w] is not None:
                    out[dest * size + q] |= 1 << (old_to_new[w] * size + t)
                bits ^= low
    return close(out) if closure else tuple(out)


class Branch:
    def __init__(self, engine, atoms):
        self.engine, self.atoms = engine, atoms
        self.variables = sorted({a[v] for a in atoms for v in ("src", "dst")} - set(engine.public))
        self.e = len(self.variables)
        self.pin = {v: engine.p + i for i, v in enumerate(self.variables)}
        self.cursor = 1 << (engine.p + self.e)
        self.fas, self.atom_fa = [], []
        for atom in atoms:
            fa = compile_fa(atom["re"], engine.alphabet)
            if fa not in self.fas:
                self.fas.append(fa)
            self.atom_fa.append(self.fas.index(fa))
        self.impossible = any(not fa.final for fa in self.fas)

    def initial(self):
        if self.impossible:
            return ()
        p = self.engine.p
        out = set()
        for choices in itertools.product(range(-1, p), repeat=self.e):
            masks = [1 << i for i in range(p)]
            for j, v in enumerate(choices):
                if v >= 0:
                    masks[v] |= 1 << (p + j)
            if self.engine.premise:
                masks[self.engine.base[self.engine.premise[0]["src"]]] |= self.cursor
            mats = tuple(identity(p * a.size) for a in self.fas)
            out.add(self.normalize(masks, mats))
        return tuple(sorted(out))

    def normalize(self, masks, mats):
        order = sorted((v for v in range(len(masks)) if masks[v]), key=lambda v: masks[v])
        inv = {v: i for i, v in enumerate(order)}
        mapping = [inv.get(v) for v in range(len(masks))]
        return (tuple(masks[v] for v in order), tuple(reindex(r, a.size, mapping, len(order))
                 for r, a in zip(mats, self.fas)))

    def letter(self, profile, letter):
        masks, mats = profile
        old = next(i for i, mask in enumerate(masks) if mask & self.cursor)
        occupied = 0
        for m in masks:
            occupied |= m
        unset = [i for i in range(self.e) if not occupied & (1 << (self.engine.p + i))]
        n = len(masks)
        new_mats = []
        for rows, fa in zip(mats, self.fas):
            rs = list(rows) + [1 << i for i in range(n * fa.size, (n + 1) * fa.size)]
            for q in range(fa.size):
                for t in fa.delta[q][letter]:
                    rs[old * fa.size + q] |= 1 << (n * fa.size + t)
            new_mats.append(close(rs))
        out = []
        for bits in range(1 << len(unset)):
            chosen = tuple(unset[j] for j in range(len(unset)) if bits & (1 << j))
            updated = list(masks)
            updated[old] ^= self.cursor
            updated.append(self.cursor | sum(1 << (self.engine.p + j) for j in chosen))
            out.append((self.normalize(updated, new_mats), chosen))
        return out

    def end(self, profile, stage):
        masks, mats = profile
        u = next(i for i, m in enumerate(masks) if m & self.cursor)
        target = 1 << self.engine.base[self.engine.premise[stage]["dst"]]
        v = next(i for i, m in enumerate(masks) if m & target)
        groups = [v if i == u else i for i in range(len(masks))]
        keys = sorted(set(groups))
        ren = {k: i for i, k in enumerate(keys)}
        mapping = [ren[k] for k in groups]
        updated = [0] * len(keys)
        for i, mask in enumerate(masks):
            updated[mapping[i]] |= mask
        updated[mapping[v]] &= ~self.cursor
        if stage + 1 < len(self.engine.premise):
            source = 1 << self.engine.base[self.engine.premise[stage + 1]["src"]]
            updated[next(i for i, m in enumerate(updated) if m & source)] |= self.cursor
        merged = tuple(reindex(r, a.size, mapping, len(keys), closure=True)
                       for r, a in zip(mats, self.fas))
        return self.normalize(updated, merged)

    def slot(self, masks, name):
        bit = 1 << (self.engine.base[name] if name in self.engine.public else self.pin[name])
        return next((i for i, m in enumerate(masks) if m & bit), None)

    def accepting(self, profile):
        masks, mats = profile
        if any(self.slot(masks, v) is None for v in self.variables):
            return False
        for atom, j in zip(self.atoms, self.atom_fa):
            a = self.fas[j]
            x, y = self.slot(masks, atom["src"]), self.slot(masks, atom["dst"])
            if x is None or y is None or not any(mats[j][x * a.size] & (1 << (y * a.size + q))
                                               for q in a.final):
                return False
        return True


class Engine:
    def __init__(self, problem):
        assert isinstance(problem, dict)
        self.problem = problem
        self.public = tuple(problem["public"])
        assert len(set(self.public)) == len(self.public) and all(isinstance(v, str) for v in self.public)
        self.premise = problem["premise"]
        conclusion = problem["conclusion"]
        assert isinstance(self.premise, list) and isinstance(conclusion, list)
        alph = set()
        for atom in self.premise + [a for b in conclusion for a in b]:
            assert set(atom) == {"src", "dst", "re"}
            assert isinstance(atom["src"], str) and isinstance(atom["dst"], str)
            alph |= labels(atom["re"])
        self.alphabet = tuple(sorted(alph))
        self.names = sorted(set(self.public) | {a[v] for a in self.premise for v in ("src", "dst")})
        self.base = {v: i for i, v in enumerate(self.names)}
        self.p = len(self.names)
        self.fas = [compile_fa(a["re"], self.alphabet, True) for a in self.premise]
        self.branches = [Branch(self, b) for b in conclusion]
        self.initial = (0, 0, tuple(b.initial() for b in self.branches))

    def transitions(self, state):
        stage, q, sets = state
        if stage == len(self.premise):
            return []
        fa = self.fas[stage]
        out = []
        for l, a in enumerate(self.alphabet):
            if fa.delta[q][l]:
                following = []
                for branch, profiles in zip(self.branches, sets):
                    following.append(tuple(sorted({p2 for p in profiles for p2, _ in branch.letter(p, l)})))
                out.append((a, (stage, fa.delta[q][l][0], tuple(following))))
        if q in fa.final:
            following = tuple(tuple(sorted({b.end(p, stage) for p in ps}))
                              for b, ps in zip(self.branches, sets))
            out.append((None, (stage + 1, 0, following)))
        return out

    def accepting(self, state):
        return any(b.accepting(p) for b, ps in zip(self.branches, state[2]) for p in ps)

    def words(self, trace):
        result = [[]]
        for a in trace:
            if a is None:
                result.append([])
            else:
                result[-1].append(a)
        assert len(result) == len(self.premise) + 1 and result[-1] == []
        return result[:-1]

    def produce(self, limit=None):
        states, ix, parent, arcs = [self.initial], {self.initial: 0}, [None], []
        for at, state in enumerate(states):
            if state[0] == len(self.premise) and not self.accepting(state):
                trace, n = [], at
                while parent[n] is not None:
                    n, token = parent[n]
                    trace.append(token)
                words = self.words(list(reversed(trace))) if self.premise else []
                graph, match, _ = expansion(self.problem, words)
                return {"status": "FALSE", "words": words,
                        "graph": graph, "match": match, "states_explored": at + 1}
            row = []
            for token, successor in self.transitions(state):
                if successor not in ix:
                    if limit is not None and len(states) >= limit:
                        return {"status": "UNKNOWN", "reason": "state limit", "limit": limit,
                                "states_discovered": len(states)}
                    ix[successor] = len(states)
                    states.append(successor)
                    parent.append((at, token))
                row.append([token, ix[successor]])
            arcs.append(row)
        return {"status": "VALID",
                "states": states, "transitions": arcs,
                "statistics": {"states": len(states), "transitions": sum(map(len, arcs)),
                    "maximum_profiles": max((sum(map(len, s[2])) for s in states), default=0),
                    "premise_dfa_sizes": [a.size for a in self.fas],
                    "conclusion_automata_sizes": [[a.size for a in b.fas] for b in self.branches]}}


class UnionFind:
    def __init__(self, n=0):
        self.parent = list(range(n))

    def new(self):
        self.parent.append(len(self.parent))
        return len(self.parent) - 1

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, x, y):
        x, y = self.find(x), self.find(y)
        self.parent[x] = y


def expansion(problem, words):
    engine = Engine(problem)
    assert len(words) == len(engine.premise)
    uf = UnionFind(engine.p)
    records, paths, introduced = [], [], []
    for i, (atom, word, fa) in enumerate(zip(engine.premise, words, engine.fas)):
        assert fa.accepts(word), "Word is not in premise language"
        here, walk = engine.base[atom["src"]], []
        new_vertices = []
        for j, label in enumerate(word):
            there = uf.new()
            edge = f"p{i}:{j}"
            records.append((edge, here, label, there))
            walk.append(edge)
            new_vertices.append(there)
            here = there
        uf.union(here, engine.base[atom["dst"]])
        paths.append(walk)
        introduced.append(new_vertices)
    rename = {r: f"v{i}" for i, r in enumerate(sorted({uf.find(v) for v in range(len(uf.parent))}))}
    vertex = lambda v: rename[uf.find(v)]
    graph = {"vertices": list(rename.values()), "edges": [
        {"id": e, "src": vertex(x), "label": a, "dst": vertex(y)} for e, x, a, y in records]}
    match = {"vertices": {name: vertex(i) for name, i in engine.base.items()}, "walks": paths}
    metadata = {"base_vertices": [vertex(i) for i in range(engine.p)],
                "introduced": [[vertex(v) for v in vs] for vs in introduced]}
    return graph, match, metadata


def graph_index(graph):
    vertices = graph["vertices"]
    vertex_set = set(vertices)
    assert len(vertices) == len(vertex_set)
    edges = {}
    adj = defaultdict(list)
    for edge in graph["edges"]:
        assert edge["id"] not in edges
        edges[edge["id"]] = edge
        assert edge["src"] in vertex_set and edge["dst"] in vertex_set
        adj[edge["src"]].append(edge)
    return vertices, edges, adj


def check_walk(edges, start, finish, sequence, fa):
    here, word = start, []
    for eid in sequence:
        edge = edges[eid]
        assert edge["src"] == here, "Nonincident consecutive edges"
        here = edge["dst"]
        word.append(edge["label"])
    assert here == finish, "Wrong walk endpoint"
    assert fa.accepts(word), "Wrong path language"
    return word


def validate_premise(engine, graph, match, indexed=None):
    vertices, edges, _ = graph_index(graph) if indexed is None else indexed
    assert set(match["vertices"]) == set(engine.names)
    assert all(v in vertices for v in match["vertices"].values())
    assert len(match["walks"]) == len(engine.premise)
    return [check_walk(edges, match["vertices"][a["src"]], match["vertices"][a["dst"]], w, fa)
            for a, w, fa in zip(engine.premise, match["walks"], engine.fas)]


def product_bfs(adj, start, finish, fa, counters=None):
    alphabet = {a: i for i, a in enumerate(fa.alphabet)}
    initial, todo, prev = (start, 0), deque([(start, 0)]), {(start, 0): None}
    while todo:
        v, q = todo.popleft()
        if counters is not None:
            counters["product_vertices_visited"] += 1
        if v == finish and q in fa.final:
            word, at = [], (v, q)
            while prev[at] is not None:
                before, eid = prev[at]
                word.append(eid)
                at = before
            return list(reversed(word))
        for edge in adj[v]:
            if counters is not None:
                counters["stored_edge_examinations"] += 1
            l = alphabet.get(edge["label"])
            if l is None:
                continue
            for t in fa.delta[q][l]:
                target = (edge["dst"], t)
                if target not in prev:
                    prev[target] = ((v, q), edge["id"])
                    todo.append(target)
    return None


def find_match(engine, graph, public_assignment):
    """Independent finite-graph oracle. Exponential in existential variables."""
    vertices, _, adj = graph_index(graph)
    for j, branch in enumerate(engine.branches):
        for values in itertools.product(vertices, repeat=branch.e):
            assignment = dict(public_assignment, **dict(zip(branch.variables, values)))
            walks = []
            for atom, k in zip(branch.atoms, branch.atom_fa):
                w = product_bfs(adj, assignment[atom["src"]], assignment[atom["dst"]], branch.fas[k])
                if w is None:
                    break
                walks.append(w)
            else:
                return {"branch": j, "vertices": assignment, "walks": walks}
    return None


def check_certificate(problem, cert):
    engine = Engine(problem)
    if cert["status"] == "FALSE":
        words = validate_premise(engine, cert["graph"], cert["match"])
        assert words == cert["words"]
        public = {v: cert["match"]["vertices"][v] for v in engine.public}
        assert find_match(engine, cert["graph"], public) is None, "Alleged countergraph has a conclusion"
        return {"checked": "FALSE", "vertices": len(cert["graph"]["vertices"]),
                "edges": len(cert["graph"]["edges"])}
    if cert["status"] == "UNKNOWN":
        return {"checked": "NO_CLAIM", "reason": cert["reason"]}
    assert cert["status"] == "VALID"
    states = [frozen(s) for s in cert["states"]]
    assert states and states[0] == engine.initial
    assert len(states) == len(set(states))
    ix = {s: i for i, s in enumerate(states)}
    assert len(cert["transitions"]) == len(states)
    for i, state in enumerate(states):
        expected = [[token, ix[successor]] for token, successor in engine.transitions(state)]
        assert cert["transitions"][i] == expected, "Missing, wrong, or invented assembly rule"
        if state[0] == len(engine.premise):
            assert engine.accepting(state), "A terminal panel has no joint witness"
    return {"checked": "VALID", "states": len(states),
            "transitions": sum(len(r) for r in cert["transitions"])}


def expansion_maps(engine, exp, match, premise_match, native_edges):
    edge_map = {f"p{i}:{j}": eid for i, w in enumerate(premise_match["walks"]) for j, eid in enumerate(w)}
    vertex_map = {match["vertices"][v]: premise_match["vertices"][v] for v in engine.names}
    for edge in exp["edges"]:
        native = native_edges[edge_map[edge["id"]]]
        for endpoint in ("src", "dst"):
            prior = vertex_map.setdefault(edge[endpoint], native[endpoint])
            assert prior == native[endpoint]
    return edge_map, vertex_map


def readback(problem, graph, premise_match):
    engine = Engine(problem)
    indexed = graph_index(graph)
    words = validate_premise(engine, graph, premise_match, indexed)
    exp, match, metadata = expansion(problem, words)
    # Every profile keeps one whole concrete valuation. Deduplication never mixes atoms.
    records = []
    for b in engine.branches:
        row = {}
        for profile in b.initial():
            masks = profile[0]
            chosen = []
            for name in b.variables:
                slot = b.slot(masks, name)
                if slot is None:
                    chosen.append(None)
                else:
                    mask = masks[slot]
                    base = next(i for i in range(engine.p) if mask & (1 << i))
                    chosen.append(metadata["base_vertices"][base])
            row[profile] = tuple(chosen)
        records.append(row)
    maximum = sum(map(len, records))
    steps = 0
    for i, word in enumerate(words):
        for j, label in enumerate(word):
            l = engine.alphabet.index(label)
            new_records = []
            for b, row in zip(engine.branches, records):
                following = {}
                for profile, valuation in row.items():
                    for p2, chosen in b.letter(profile, l):
                        vals = list(valuation)
                        for k in chosen:
                            vals[k] = metadata["introduced"][i][j]
                        following.setdefault(p2, tuple(vals))
                new_records.append(following)
            records = new_records
            maximum = max(maximum, sum(map(len, records)))
            steps += 1
        records = [{b.end(p, i): values for p, values in row.items()}
                   for b, row in zip(engine.branches, records)]
        steps += 1
    chosen = next(((j, b, vals) for j, (b, row) in enumerate(zip(engine.branches, records))
                   for p, vals in row.items() if b.accepting(p)), None)
    if chosen is None:
        raise ValueError("No conclusion exists on this canonical expansion")
    branch_id, b, vals = chosen
    assignment = {v: match["vertices"][v] for v in engine.public}
    assignment.update(zip(b.variables, vals))
    edge_map, vertex_map = expansion_maps(engine, exp, match, premise_match, indexed[1])
    _, _, adj = graph_index(exp)
    counts = {"recipient_vertex_records_indexed": len(graph["vertices"]),
              "recipient_edge_records_indexed": len(graph["edges"]),
              "supplied_walk_edge_lookups": sum(map(len, words)),
              "native_mapping_edge_lookups": sum(map(len, words)),
              "expansion_edges_materialized": sum(map(len, words)),
              "stored_label_replay_steps": sum(map(len, words)),
              "assembly_steps": steps, "maximum_profiles": maximum,
              "product_vertices_visited": 0, "stored_edge_examinations": 0,
              "recipient_adjacency_queries": 0}
    walks, expansion_walks = [], []
    for atom, k in zip(b.atoms, b.atom_fa):
        w = product_bfs(adj, assignment[atom["src"]], assignment[atom["dst"]], b.fas[k], counts)
        assert w is not None, "Summary invariant failure"
        expansion_walks.append(w)
        walks.append([edge_map[eid] for eid in w])
    result = {"branch": branch_id, "vertices": {v: vertex_map[x] for v, x in assignment.items()},
              "walks": walks, "expansion": {"vertices": assignment, "walks": expansion_walks}, "counts": counts}
    result["counts"]["witness_edge_output"] = sum(map(len, walks))
    return result


def check_readback(problem, graph, premise_match, result):
    engine = Engine(problem)
    words = validate_premise(engine, graph, premise_match)
    vertices, edges, _ = graph_index(graph)
    assert isinstance(result["branch"], int) and 0 <= result["branch"] < len(engine.branches)
    b = engine.branches[result["branch"]]
    assignment = result["vertices"]
    assert set(assignment) == set(engine.public) | set(b.variables)
    assert all(v in vertices for v in assignment.values())
    assert all(assignment[v] == premise_match["vertices"][v] for v in engine.public)
    assert len(result["walks"]) == len(b.atoms)
    for atom, k, w in zip(b.atoms, b.atom_fa, result["walks"]):
        check_walk(edges, assignment[atom["src"]], assignment[atom["dst"]], w, b.fas[k])
    # A walk merely available somewhere on the recipient need not come from this premise match.
    exp, match, _ = expansion(problem, words)
    edge_map, vertex_map = expansion_maps(engine, exp, match, premise_match, edges)
    lifted = result["expansion"]
    _, expansion_edges, _ = graph_index(exp)
    assert set(lifted["vertices"]) == set(assignment)
    assert all(lifted["vertices"][v] == match["vertices"][v] for v in engine.public)
    assert {v: vertex_map[x] for v, x in lifted["vertices"].items()} == assignment
    assert len(lifted["walks"]) == len(b.atoms)
    for atom, k, walk, native in zip(b.atoms, b.atom_fa, lifted["walks"], result["walks"]):
        check_walk(expansion_edges, lifted["vertices"][atom["src"]], lifted["vertices"][atom["dst"]], walk, b.fas[k])
        assert [edge_map[e] for e in walk] == native
    return {"checked": "NATIVE_WITNESS", "branch": result["branch"],
            "walks": len(result["walks"]), "edges": sum(map(len, result["walks"]))}
