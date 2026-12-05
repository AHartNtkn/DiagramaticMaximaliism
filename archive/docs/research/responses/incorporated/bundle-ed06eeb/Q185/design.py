#!/usr/bin/env python3
"""Q185: bounded donor-account and target-display synthesis.

No case name is inspected by a synthesis or validation decision.  The native
packet gives rule data and update terms, never a drawing or a correspondence.
Core synthesis uses only the standard library. Optional PNG previews use
matplotlib. Run: python3 design.py --out generated
"""
from __future__ import annotations

import argparse
from collections import defaultdict, deque
from functools import lru_cache
import hashlib
from html import escape
from itertools import permutations, product
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

Expr = tuple
REL = ("R",)
IDENTITY = ("I",)


def term_name(term: Expr) -> str:
    op = term[0]
    if len(term) == 1:
        return op
    if op in ("rev", "star"):
        return f"{op}({term_name(term[1])})"
    return f"({term_name(term[1])}{' | ' if op == 'union' else ' ; '}{term_name(term[2])})"


def term_size(term: Expr) -> int:
    return 1 + sum(term_size(child) for child in term[1:])


def relation_terms(bound: int = 5) -> list[Expr]:
    """Generate expressions, not a list of named completed reader programs."""
    levels = {1: {REL, IDENTITY}}
    for size in range(2, bound + 1):
        current = {(op, t) for op in ("rev", "star") for t in levels[size - 1]}
        for a_size in range(1, size - 1):
            b_size = size - 1 - a_size
            for a in levels[a_size]:
                for b in levels[b_size]:
                    current.add(("compose", a, b))
                    # Union is commutative; order only removes syntactic copies.
                    if term_name(a) <= term_name(b):
                        current.add(("union", a, b))
        levels[size] = current
    return sorted(set().union(*levels.values()), key=lambda t: (term_size(t), term_name(t)))


def identity(n: int) -> tuple[int, ...]:
    return tuple(1 << i for i in range(n))


def rows(n: int, edges) -> tuple[int, ...]:
    result = [0] * n
    for u, v in edges:
        result[u] |= 1 << v
    return tuple(result)


def pairs(matrix: tuple[int, ...]):
    return [(i, j) for i, row in enumerate(matrix) for j in range(len(matrix)) if row & (1 << j)]


@lru_cache(maxsize=None)
def evaluate(term: Expr, base: tuple[int, ...]) -> tuple[int, ...]:
    n = len(base)
    op = term[0]
    if op == "R":
        return base
    if op == "I":
        return identity(n)
    a = evaluate(term[1], base)
    if op == "rev":
        return rows(n, ((j, i) for i, j in pairs(a)))
    if op == "star":
        result = [row | (1 << i) for i, row in enumerate(a)]
        for k in range(n):
            for i in range(n):
                if result[i] & (1 << k):
                    result[i] |= result[k]
        return tuple(result)
    b = evaluate(term[2], base)
    if op == "union":
        return tuple(x | y for x, y in zip(a, b))
    if op == "compose":
        result = []
        for row in a:
            value = 0
            for j in range(n):
                if row & (1 << j):
                    value |= b[j]
            result.append(value)
        return tuple(result)
    raise ValueError(op)


def legal_journey(n, edges, start, finish, maximum_moves):
    """Native travel oracle: explicitly execute moves, with a move allowance."""
    adjacency = defaultdict(list)
    for u, v in edges:
        adjacency[u].append(v)
    queue = deque([(start, 0)])
    best = {start: 0}
    while queue:
        place, used = queue.popleft()
        if place == finish:
            return True
        if maximum_moves is not None and used == maximum_moves:
            continue
        for destination in adjacency[place]:
            if destination not in best:
                best[destination] = used + 1
                queue.append((destination, used + 1))
    return False


def source_probes(packet):
    graphs = []
    for n in range(1, packet["legal_probes"]["all_loopless_graphs_through_order"] + 1):
        possible = [(i, j) for i in range(n) for j in range(n) if i != j]
        for mask in range(1 << len(possible)):
            graphs.append((n, tuple(e for i, e in enumerate(possible) if mask & (1 << i))))
    for n in packet["legal_probes"]["additional_chain_orders"]:
        graphs.append((n, tuple((i, i + 1) for i in range(n - 1))))
    return [(n, edges, u, v) for n, edges in graphs for u in range(n) for v in range(n)]


def learn_donor(packet, maximum_moves, terms):
    n = len(packet["vertices"])
    edges = tuple(map(tuple, packet["edges"]))
    u, v = packet["worked_query"]
    observed = packet["worked_answer"]
    assert legal_journey(n, edges, u, v, maximum_moves) == observed
    candidates = [t for t in terms if bool(evaluate(t, rows(n, edges))[u] & (1 << v)) == observed]
    initial_candidates = list(candidates)
    probes = source_probes(packet)
    ledger = []
    while True:
        choices = []
        for n, edges, u, v in probes:
            base = rows(n, edges)
            yes = sum(bool(evaluate(t, base)[u] & (1 << v)) for t in candidates)
            if yes in (0, len(candidates)):
                continue
            # Maximise worst-case elimination; then minimise observation size.
            key = (-min(yes, len(candidates) - yes), n + len(edges), n, edges, u, v)
            choices.append((key, (n, edges, u, v), yes))
        if not choices:
            break
        _, (n, edges, u, v), yes = min(choices)
        answer = legal_journey(n, edges, u, v, maximum_moves)
        before = len(candidates)
        base = rows(n, edges)
        candidates = [t for t in candidates if bool(evaluate(t, base)[u] & (1 << v)) == answer]
        ledger.append({"vertices": n, "edges": edges, "query": [u, v], "answer": answer,
                       "before": before, "predicted_yes": yes, "after": len(candidates)})
    assert candidates
    return candidates, {"grammar_bound": 5, "generated_expressions": len(terms),
                        "original_fitting_count": len(initial_candidates),
                        "original_fitting": [term_name(t) for t in initial_candidates],
                        "probes": ledger, "surviving_count": len(candidates),
                        "surviving": [term_name(t) for t in candidates],
                        "shortest_account": term_name(candidates[0]),
                        "maximum_moves": maximum_moves}


def vector_eval(term, state, rule):
    if isinstance(term, str):
        return tuple(state if term == "state" else rule[term])
    op, left, right = term
    a, b = vector_eval(left, state, rule), vector_eval(right, state, rule)
    operators = {"add": lambda x, y: x + y, "sub": lambda x, y: x - y, "max": max}
    return tuple(operators[op](x, y) for x, y in zip(a, b))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


class Native:
    def __init__(self, packet):
        self.packet = packet
        self.fields = tuple(packet["fields"])
        self.initial = tuple(packet["initial"])
        self.rules = tuple(packet["rules"])
        self.actions = tuple(rule["name"] for rule in self.rules)
        assert len(set(self.actions)) == len(self.actions)
        n = len(self.fields)
        if packet["scalar_type"] == "bit":
            self.domain = tuple(product(range(2), repeat=n))
            self.bound_certificate = {"type": "finite_bits", "coordinates": n}
        else:
            if packet["update"] != ["add", ["sub", "state", "input"], "output"]:
                raise ValueError("Natural-number domain needs a supported native invariant proof")
            weights = sorted(product(range(1, 4), repeat=n), key=lambda w: (sum(w), w))
            valid = [w for w in weights if all(dot(w, r["output"]) <= dot(w, r["input"]) for r in self.rules)]
            if not valid:
                raise ValueError("No positive weight bound found; no unbounded negative claim is licensed")
            w = valid[0]
            bound = dot(w, self.initial)
            self.domain = tuple(x for x in product(*(range(bound // v + 1) for v in w)) if dot(w, x) <= bound)
            self.bound_certificate = {"type": "positive_weight", "weight": w, "initial_bound": bound,
                                      "rule_changes": {r["name"]: dot(w, r["output"]) - dot(w, r["input"]) for r in self.rules},
                                      "search_weight_maximum": 3}
        self.domain_set = set(self.domain)
        assert self.initial in self.domain_set
        self.transitions = {x: {} for x in self.domain}
        for x in self.domain:
            for rule in self.rules:
                y = self.apply(x, rule["name"])
                if y is not None:
                    assert y in self.domain_set, (x, rule, y)
                    if y != x:
                        self.transitions[x][rule["name"]] = y

    def apply(self, x, action):
        rule = next(r for r in self.rules if r["name"] == action)
        if any(a < p for a, p in zip(x, rule["input"])):
            return None
        result = vector_eval(self.packet["update"], x, rule)
        assert all(isinstance(v, int) and v >= 0 for v in result)
        return result

    def goal(self, x):
        return all(a >= b for a, b in zip(x, self.packet["goal_at_least"]))

    def reachable(self, start):
        words = {start: ()}
        queue = deque([start])
        while queue:
            x = queue.popleft()
            for a, y in sorted(self.transitions[x].items()):
                if y not in words:
                    words[y] = words[x] + (a,)
                    queue.append(y)
        return words


def observe(state, modes):
    return tuple((int(x > 0) if mode == "positive" else x) for x, mode in zip(state, modes) if mode != "omit")


def check_chart(native, modes):
    fibres = defaultdict(list)
    for x in native.domain:
        fibres[observe(x, modes)].append(x)
    for code, fibre in sorted(fibres.items()):
        for x in fibre[1:]:
            first = fibre[0]
            if native.goal(first) != native.goal(x):
                return None, {"failure": "goal", "code": code, "states": [first, x]}
            for a in native.actions:
                y, z = native.transitions[first].get(a), native.transitions[x].get(a)
                if (y is None) != (z is None):
                    return None, {"failure": "strict_action_enabled", "code": code,
                                  "states": [first, x], "action": a, "successors": [y, z]}
                if y is not None and observe(y, modes) != observe(z, modes):
                    return None, {"failure": "successor_code", "code": code,
                                  "states": [first, x], "action": a,
                                  "successors": [y, z], "successor_codes": [observe(y, modes), observe(z, modes)]}
    return dict(fibres), None


def synthesize_chart(native):
    # Quotient extensionally identical unary observations, retaining aliases.
    coordinate_options, aliases = [], []
    for i in range(len(native.fields)):
        signatures, options, alias = {}, [], {}
        for mode in ("omit", "positive", "exact"):
            signature = tuple(0 if mode == "omit" else int(x[i] > 0) if mode == "positive" else x[i] for x in native.domain)
            if signature in signatures:
                alias[mode] = signatures[signature]
            else:
                signatures[signature] = mode
                options.append(mode)
        coordinate_options.append(options)
        aliases.append(alias)
    failures, valid = [], []
    for modes in product(*coordinate_options):
        fibres, failure = check_chart(native, modes)
        if failure:
            failures.append({"modes": modes, **failure})
            continue
        alphabet_cost = sum(len({observe(x, tuple(mode if j == i else "omit" for j in range(len(modes)))) for x in native.domain}) - 1
                            for i, mode in enumerate(modes) if mode != "omit")
        score = (sum(m != "omit" for m in modes), alphabet_cost, len(fibres))
        valid.append((score, modes, fibres))
    if not valid:
        raise ValueError("No adequate observation tuple in the admitted grammar")
    valid.sort(key=lambda item: (item[0], item[1]))
    score, modes, fibres = valid[0]
    record = {"tested": len(failures) + len(valid), "valid": len(valid), "chosen_modes": modes,
              "cost": score, "aliases": aliases, "failed_candidates": failures,
              "valid_candidates": [{"modes": m, "cost": s} for s, m, _ in valid],
              "equally_minimal": [m for s, m, _ in valid if s == score]}
    return modes, fibres, record


def test_literal_dictionary(native):
    n = len(native.fields)
    edges = [(i, j) for r in native.rules for i in range(n) for j in range(n) if r["input"][i] and r["output"][j]]
    failures = []
    for dictionary in permutations(range(n)):
        base = rows(n, [(dictionary[i], dictionary[j]) for i, j in edges])
        reach = evaluate(("star", REL), base)
        failure = None
        for x in native.domain:
            visible = 0
            for i, value in enumerate(x):
                if value:
                    visible |= reach[dictionary[i]]
            predicted = all(not need or (visible & (1 << dictionary[i])) for i, need in enumerate(native.packet["goal_at_least"]))
            actual = any(native.goal(y) for y in native.reachable(x))
            if bool(predicted) != actual:
                failure = {"state": x, "predicted": bool(predicted), "native": actual}
                break
        if failure:
            failures.append({"permutation": dictionary, **failure})
    return {"dictionary_count": math.factorial(n), "rejected": len(failures),
            "atomic_edges": sorted(set(edges)), "counterexamples": failures}


def quotient(native, modes, fibres):
    codes = sorted(fibres)
    index = {c: i for i, c in enumerate(codes)}
    actions = {}
    for code in codes:
        representative = fibres[code][0]
        actions[code] = {a: observe(y, modes) for a, y in native.transitions[representative].items()}
    base = rows(len(codes), [(index[c], index[d]) for c in codes for d in actions[c].values()])
    desired = []
    for c in codes:
        # Compare all representatives, not merely a convenient one.
        possible = {tuple(sorted({index[observe(y, modes)] for y in native.reachable(x)})) for x in fibres[c]}
        assert len(possible) == 1
        desired.append(sum(1 << j for j in possible.pop()))
    return codes, index, actions, base, tuple(desired)


def action_word(actions, start, finish):
    known = {start: ()}
    queue = deque([start])
    while queue:
        x = queue.popleft()
        if x == finish:
            return known[x]
        for a, y in sorted(actions[x].items()):
            if y not in known:
                known[y] = known[x] + (a,)
                queue.append(y)
    raise ValueError("No native word for proposed arc")


def synthesize_relation(base, desired, donor_models, terms):
    candidates, failures = [], []
    for expression in terms:
        proposed = evaluate(expression, base)
        invalid_edge = next(((u, v) for u, v in pairs(proposed) if not (desired[u] & (1 << v))), None)
        if invalid_edge is not None:
            failures.append({"expression": term_name(expression), "failure": "no_native_word", "pair": invalid_edge})
            continue
        disagreement = None
        # Identity pairs have no drawn arrow. Validate the actual visible
        # relation, rather than quietly relying on omitted loops.
        visible = tuple(row & ~(1 << i) for i,row in enumerate(proposed))
        for account in donor_models:
            read = evaluate(account, visible)
            if read != desired:
                u = next(i for i in range(len(base)) if read[i] != desired[i])
                v = next(j for j in range(len(base)) if (read[u] ^ desired[u]) & (1 << j))
                disagreement = {"expression": term_name(expression), "failure": "reader_disagreement",
                                "account": term_name(account), "pair": [u, v],
                                "predicted": bool(read[u] & (1 << v)), "native": bool(desired[u] & (1 << v))}
                break
        if disagreement:
            failures.append(disagreement)
        else:
            candidates.append(((term_size(expression), len(pairs(proposed))), expression, proposed))
    if not candidates:
        raise ValueError("Donor accounts disagree on every admitted target relation")
    candidates.sort(key=lambda item: (item[0], term_name(item[1])))
    cost, chosen, matrix = candidates[0]
    return chosen, matrix, {"tested": len(terms), "valid": len(candidates), "chosen": term_name(chosen),
                            "cost": cost, "equally_minimal": [term_name(e) for c, e, _ in candidates if c == cost],
                            "failed_candidates": failures,
                            "valid_candidates": [term_name(e) for _, e, _ in candidates]}


def design(native, models, terms):
    literal = test_literal_dictionary(native)
    modes, fibres, chart_log = synthesize_chart(native)
    codes, index, actions, base, desired = quotient(native, modes, fibres)
    expression, relation, relation_log = synthesize_relation(base, desired, models, terms)
    start = observe(native.initial, modes)
    reachable_native = native.reachable(native.initial)
    reached = sorted({observe(x, modes) for x in reachable_native})
    if len(reached) > 12:
        raise ValueError("Drawing exceeds the declared 12-point page limit")
    graph_edges = []
    for c in reached:
        for d in reached:
            if c != d and relation[index[c]] & (1 << index[d]):
                word = action_word(actions, c, d)
                # Check the same displayed word on every state denoted by its source point.
                certificates = []
                for x in fibres[c]:
                    trail = [x]
                    for a in word:
                        y = native.transitions[trail[-1]].get(a)
                        assert y is not None
                        trail.append(y)
                    assert observe(trail[-1], modes) == d
                    certificates.append(trail)
                graph_edges.append({"from": c, "to": d, "word": word, "native_trails": certificates})
    graph = {"fields": [name + ("?" if mode == "positive" else "") for name, mode in zip(native.fields, modes) if mode != "omit"],
             "modes": modes, "start": start, "vertices": reached, "edges": graph_edges,
             "native_step_edges": [{"from": c, "to": d, "word": [a]} for c in reached for a, d in actions[c].items() if c != d],
             "fibres": [{"code": c, "states": fibres[c]} for c in reached],
             "query_truth": [{"code": c, "goal": native.goal(fibres[c][0])} for c in reached]}
    goal_states = [x for x in reachable_native if native.goal(x)]
    witness = min((reachable_native[x] for x in goal_states), key=lambda word: (len(word), word), default=None)
    ledger = {"target_id": native.packet["id"], "native_domain_size": len(native.domain),
              "bound_certificate": native.bound_certificate, "literal_dictionary": literal,
              "chart": chart_log, "relation": relation_log,
              "all_donor_accounts_checked": len(models), "graph": graph,
              "native_reachable_states": sorted(reachable_native), "goal_reachable": bool(goal_states),
              "native_goal_word": witness}
    return graph, ledger


def choose_target_probe(first, second):
    """Finite active observation: one legal action, then inspect one coordinate."""
    assert first.initial == second.initial
    candidates = []
    for action in sorted(set(first.actions) & set(second.actions)):
        a, b = first.apply(first.initial, action), second.apply(second.initial, action)
        if a is None or b is None:
            continue
        for i, field in enumerate(first.fields):
            if a[i] != b[i]:
                candidates.append((action, i, {"start": first.initial, "action": action, "observe_field": field,
                                               "first_result": a[i], "second_result": b[i],
                                               "first_successor": a, "second_successor": b}))
    if not candidates:
        return None
    return min(candidates)[2]


def ambiguity_record(natives, records):
    """Hide the update law, keep the admitted candidate law packets distinct."""
    first, second = natives[:2]
    def reduct(native):
        reached = native.reachable(native.initial)
        return {"fields":native.fields,"initial_presence":tuple(int(x>0) for x in native.initial),
                "rules":[{"name":r["name"],"input":r["input"],"output":r["output"]} for r in native.rules],
                "individual_attainability":tuple(any(x[i]>0 for x in reached) for i in range(len(native.fields)))}
    coarse_first, coarse_second = reduct(first), reduct(second)
    assert coarse_first == coarse_second
    assert records[0]["goal_reachable"] != records[1]["goal_reachable"]
    probe = choose_target_probe(first,second)
    assert probe is not None
    i=first.fields.index(probe["observe_field"])
    outcomes={}
    for actual in (first,second):
        observed=actual.apply(actual.initial,probe["action"])[i]
        compatible=[n.packet["id"] for n in (first,second) if n.apply(n.initial,probe["action"])[i]==observed]
        assert len(compatible)==1
        outcomes[str(observed)]={"compatible_laws":compatible,"enabled_figure":compatible[0]+".svg"}
    return {"same_available_evidence":coarse_first,"candidate_laws":[n.packet["id"] for n in (first,second)],
            "different_required_goal_answers":[records[0]["goal_reachable"],records[1]["goal_reachable"]],
            "chosen_probe":probe,"outcomes":outcomes}


def layout(graph):
    """Generic acyclic layout; no target names, goal answers, or fixed positions."""
    vertices = list(map(tuple, graph["vertices"]))
    edges = graph.get("native_step_edges", graph["edges"])
    outgoing, indegree = defaultdict(set), {x: 0 for x in vertices}
    for edge in edges:
        u, v = tuple(edge["from"]), tuple(edge["to"])
        if u != v and v not in outgoing[u]:
            outgoing[u].add(v)
            indegree[v] += 1
    queue = deque(sorted(x for x in vertices if indegree[x] == 0))
    depth = {x: 0 for x in queue}
    done = []
    while queue:
        x = queue.popleft()
        done.append(x)
        for y in sorted(outgoing[x]):
            depth[y] = max(depth.get(y, 0), depth[x] + 1)
            indegree[y] -= 1
            if not indegree[y]:
                queue.append(y)
    if len(done) != len(vertices):
        # A deterministic circular fallback handles arbitrary finite relations.
        return {x: (470 + 330 * math.cos(2 * math.pi * i / len(vertices)),
                    250 + 150 * math.sin(2 * math.pi * i / len(vertices))) for i, x in enumerate(vertices)}, 1000, 470
    levels = defaultdict(list)
    for x in vertices:
        levels[depth[x]].append(x)
    max_depth = max(levels, default=0)
    width = max(800, 240 + 285 * max_depth)
    extra_top = 90 if any(len(e["word"]) > 1 for e in graph["edges"]) else 0
    coords = {}
    for d, level in levels.items():
        for i, x in enumerate(sorted(level)):
            coords[x] = (120 + (width - 240) * d / max(1, max_depth), 200 + extra_top + 145 * (i - (len(level) - 1) / 2))
    height = max(y for _, y in coords.values()) + 115
    return coords, width, height


def compact(vector, fields):
    items = [str(value) + name if value != 1 else name for name, value in zip(fields, vector) if value]
    return " + ".join(items) if items else "0"


def render_svg(graph, native, title, subtitle, destination):
    coords, width, height = layout(graph)
    node_w, node_h = 198, 70
    body = []
    body.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height + 180}" viewBox="0 0 {width} {height + 180}">')
    body.append('<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L9,5 L0,10 Z" fill="#334155"/></marker></defs>')
    body.append(f'<rect width="{width}" height="{height + 180}" fill="#fbfcfe"/>')
    body.append(f'<text x="28" y="36" font-family="DejaVu Sans,sans-serif" font-size="24" font-weight="bold" fill="#14253d">{escape(title)}</text>')
    body.append(f'<text x="28" y="64" font-family="DejaVu Sans,sans-serif" font-size="14" fill="#334155">{escape(subtitle)}</text>')
    for edge in graph["edges"]:
        u, v = tuple(edge["from"]), tuple(edge["to"])
        x, y = coords[u]
        xx, yy = coords[v]
        if xx >= x:
            x1, y1, x2, y2 = x + node_w / 2, y, xx - node_w / 2, yy
        else:
            x1, y1, x2, y2 = x - node_w / 2, y, xx + node_w / 2, yy
        macro = len(edge["word"]) > 1
        midx = (x1 + x2) / 2
        if macro:
            # Use top ports and a lane outside every rectangle; crossings are
            # never semantic junctions. The route is generic, not case-specific.
            route_y = min(cy - node_h / 2 for _, cy in coords.values()) - 55
            x1, y1, x2, y2 = x, y - node_h/2, xx, yy - node_h/2
            path_data = f"M {x1} {y1} L {x1} {route_y} L {x2} {route_y} L {x2} {y2}"
            labelx, labely = (x1+x2)/2, route_y-10
        else:
            c1, c2 = (midx, y1), (midx, y2)
            path_data = f"M {x1} {y1} C {c1[0]} {c1[1]} {c2[0]} {c2[1]} {x2} {y2}"
            labelx, labely = midx, (y1+y2)/2-10
        label = ";".join(edge["word"])
        body.append('<g class="edge">')
        body.append(f'<path d="{path_data}" fill="none" stroke="#334155" stroke-width="2.2" marker-end="url(#arrow)"/>')
        body.append(f'<text x="{labelx}" y="{labely}" text-anchor="middle" font-family="DejaVu Sans,sans-serif" font-size="17" font-weight="bold" fill="#1c5b91">{escape(label)}</text></g>')
    for code, (x, y) in coords.items():
        start = code == tuple(graph["start"])
        body.append('<g class="point">')
        body.append(f'<rect x="{x-node_w/2}" y="{y-node_h/2}" width="{node_w}" height="{node_h}" rx="10" fill="#edf4fb" stroke="#236394" stroke-width="2"/>')
        if start:
            body.append(f'<rect x="{x-node_w/2+5}" y="{y-node_h/2+5}" width="{node_w-10}" height="{node_h-10}" rx="7" fill="none" stroke="#236394" stroke-width="1"/>')
        body.append(f'<text x="{x}" y="{y-10}" text-anchor="middle" font-family="DejaVu Sans Mono,monospace" font-size="14" fill="#445e77">{escape("  ".join(graph["fields"]))}</text>')
        body.append(f'<text x="{x}" y="{y+18}" text-anchor="middle" font-family="DejaVu Sans Mono,monospace" font-size="21" font-weight="bold" fill="#14253d">({", ".join(map(str,code))})</text>')
        if start:
            body.append(f'<text x="{x}" y="{y+node_h/2+19}" text-anchor="middle" font-family="DejaVu Sans,sans-serif" font-size="12" fill="#236394">START</text>')
        body.append('</g>')
    y = height - 30
    goal = ", ".join(f"{n} >= {g}" for n, g in zip(native.fields, native.packet["goal_at_least"]) if g)
    lines = ["Question: can one state satisfy " + goal + "?",
             "Slot x? is 1 exactly when x > 0. A slot without ? gives the exact count.",
             "Each point denotes all native states with that slot tuple; path words recover native states from START."]
    def vector_text(term):
        if isinstance(term,str): return "x" if term=="state" else term
        op,left,right=term
        a,b=vector_text(left),vector_text(right)
        return "max("+a+", "+b+")" if op=="max" else "("+a+(" + " if op=="add" else " - ")+b+")"
    update_text = vector_text(native.packet["update"])
    rule_text = ";   ".join(f'{r["name"]}: {compact(r["input"],native.fields)} -> {compact(r["output"],native.fields)}' for r in native.rules)
    lines += ["Rules: " + rule_text, "All inputs are required together. Update: " + update_text + ".",
              "All strict successors are accounted for. Updates that change no native state are omitted."]
    if native.bound_certificate["type"] == "positive_weight":
        lines.append("Native bound: " + " + ".join(f"{w}{name}" if w != 1 else name for w, name in zip(native.bound_certificate["weight"], native.fields)) + " <= " + str(native.bound_certificate["initial_bound"]))
    else:
        lines.append("Native domain: every slot is Boolean before abstraction.")
    for i, line in enumerate(lines):
        body.append(f'<text x="28" y="{y + 24*i}" font-family="DejaVu Sans,sans-serif" font-size="13" fill="#334155">{escape(line)}</text>')
    body.append('</svg>')
    destination.write_text("\n".join(body), encoding="utf-8")
    return {"width": width, "height": height + 180}


def read_svg(path, native, reader_account, relation_expression):
    """Decode only visible text, rectangle geometry and arrow path endpoints.

    No answer, graph JSON, fibre table, state ID or edge metadata is read.
    Group classes merely identify visible glyph types. Letter labels are native
    rule names; arrow endpoints are attached to rectangles by geometry.
    """
    import re
    root = ET.parse(path).getroot()
    ns = {"s": "http://www.w3.org/2000/svg"}
    marker = root.find("s:defs/s:marker[@id='arrow']",ns)
    assert marker is not None and marker.attrib.get("orient")=="auto"
    arrowhead=marker.find("s:path",ns)
    assert arrowhead is not None and arrowhead.attrib.get("d")=="M0,0 L9,5 L0,10 Z"
    points, arrows, start, headers = [], [], None, []
    for group in root.findall("s:g", ns):
        if group.attrib.get("class") != "point":
            continue
        rect = group.find("s:rect", ns)
        texts = [t.text or "" for t in group.findall("s:text", ns)]
        headers.append(tuple(texts[0].split()))
        code_text = next(t for t in texts if t.startswith("("))
        code = tuple(int(v) for v in code_text[1:-1].split(",")) if code_text[1:-1].strip() else ()
        x, y, w, h = (float(rect.attrib[k]) for k in ("x", "y", "width", "height"))
        points.append((code, (x, y, w, h)))
        if "START" in texts:
            assert start is None
            start = code
    assert headers and all(h == headers[0] for h in headers)
    header = headers[0]
    named = [name.rstrip("?") for name in header]
    assert len(named) == len(set(named))
    assert named == [name for name in native.fields if name in named]
    modes = tuple("positive" if name+"?" in header else "exact" if name in header else "omit" for name in native.fields)
    assert start == observe(native.initial, modes)

    def touching(x, y):
        found = [code for code, (a, b, w, h) in points
                 if ((abs(x-a) < 0.01 or abs(x-a-w) < 0.01) and b <= y <= b+h)
                 or ((abs(y-b) < 0.01 or abs(y-b-h) < 0.01) and a <= x <= a+w)]
        assert len(found) == 1, (x, y, found)
        return found[0]

    for group in root.findall("s:g", ns):
        if group.attrib.get("class") != "edge":
            continue
        path_element = group.find("s:path", ns)
        assert path_element.attrib.get("marker-end")=="url(#arrow)"
        assert "marker-start" not in path_element.attrib
        numbers = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", path_element.attrib["d"])]
        assert len(numbers) == 8
        source = touching(numbers[0], numbers[1])
        target = touching(numbers[-2], numbers[-1])
        label = group.find("s:text", ns).text
        word = tuple(label.split(";"))
        assert all(a in native.actions for a in word)
        arrows.append((source, target, word))
    assert len({p for p, _ in points}) == len(points)
    fibres = {code: [x for x in native.domain if observe(x, modes) == code] for code, _ in points}
    assert all(fibres.values())
    for source, target, word in arrows:
        for x in fibres[source]:
            y = x
            for a in word:
                y = native.transitions[y].get(a)
                assert y is not None
            assert observe(y, modes) == target
    # This proves the negative reading independently of any missing-path heuristic.
    displayed_states = {x for fibre in fibres.values() for x in fibre}
    closed = all(y in displayed_states for x in displayed_states for y in native.transitions[x].values())
    no_goal = all(not native.goal(x) for x in displayed_states)
    assert closed
    codes = sorted(fibres)
    index = {c:i for i,c in enumerate(codes)}
    native_pairs = set()
    for code, fibre in fibres.items():
        signatures = {tuple(sorted((a, observe(y,modes)) for a,y in native.transitions[x].items())) for x in fibre}
        assert len(signatures) == 1
        assert len({native.goal(x) for x in fibre}) == 1
        for _, target in signatures.pop():
            native_pairs.add((index[code], index[target]))
    expected_relation = evaluate(relation_expression,rows(len(codes),native_pairs))
    observed_pairs = {(index[u],index[v]) for u,v,_ in arrows}
    assert observed_pairs == {(u,v) for u,v in pairs(expected_relation) if u!=v}

    # An expression-directed decoder enforces the recovered donor reader:
    # in particular, I|R may use zero or ONE displayed arrow, even when that
    # arrow carries several native actions. Signed edge IDs handle converse.
    def witness_eval(term):
        op=term[0]
        if op=="R":
            return {(index[u],index[v]):(i+1,) for i,(u,v,_) in enumerate(arrows)}
        if op=="I":
            return {(i,i):() for i in range(len(codes))}
        a=witness_eval(term[1])
        if op=="rev":
            return {(v,u):tuple(-j for j in reversed(w)) for (u,v),w in a.items()}
        def add(result,key,word):
            if key not in result or (len(word),word)<(len(result[key]),result[key]):
                result[key]=word
        if op=="star":
            result={(i,i):() for i in range(len(codes))}
            for start_i in range(len(codes)):
                queue=deque([start_i]); reached={start_i}
                while queue:
                    u=queue.popleft()
                    for (v,w),path_word in sorted(a.items()):
                        if v==u and w not in reached:
                            reached.add(w)
                            result[start_i,w]=result[start_i,u]+path_word
                            queue.append(w)
            return result
        b=witness_eval(term[2]); result={}
        if op=="union":
            for key,w in list(a.items())+list(b.items()): add(result,key,w)
        elif op=="compose":
            for (u,v),wa in a.items():
                for (vv,w),wb in b.items():
                    if v==vv: add(result,(u,w),wa+wb)
        else: raise ValueError(op)
        return result
    observed_reading=witness_eval(reader_account)
    found, used_arrows=None,None
    for (u,v),arc_word in sorted(observed_reading.items(),key=lambda item:(len(item[1]),item[1])):
        if u!=index[start] or not native.goal(fibres[codes[v]][0]): continue
        x=native.initial; word=[]; code=start
        for signed_id in arc_word:
            assert signed_id>0, "This reader needs a separately certified reverse-arc interpretation"
            source,target,actions=arrows[signed_id-1]
            assert source==code
            for action in actions:
                x=native.transitions[x][action]
                word.append(action)
            assert observe(x,modes)==target
            code=target
        assert native.goal(x)
        found,used_arrows=tuple(word),len(arc_word)
        break
    assert found is not None or no_goal
    return {"file": path.name, "visible_points": len(points), "visible_arrows": len(arrows),
            "visible_words": [list(word) for _, _, word in arrows],
            "native_word_recovered": found, "display_arrows_used":used_arrows,
            "reader_account":term_name(reader_account),"slot_modes_read_from_glyphs":modes,
            "selected_relation_complete":True,"closed_union_of_fibres": closed,
            "no_goal_in_displayed_fibres": no_goal,
            "reads_conclusion_label": False, "reads_hidden_graph_metadata": False}


def make_png(svg_path):
    """Rasterize the same visible SVG primitives with matplotlib, if installed."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import FancyBboxPatch, PathPatch, FancyArrowPatch
        from matplotlib.path import Path as MPath
    except ImportError:
        return None
    import re
    root = ET.parse(svg_path).getroot()
    width, height = float(root.attrib["width"]), float(root.attrib["height"])
    fig, ax = plt.subplots(figsize=(width/120, height/120), dpi=160)
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    ax.set(xlim=(0,width), ylim=(height,0), aspect="equal")
    ax.axis("off")
    for el in root.iter():
        tag = el.tag.rsplit("}",1)[-1]
        a = el.attrib
        if tag == "rect":
            x,y,w,h = (float(a.get(k,0)) for k in ("x","y","width","height"))
            fill = a.get("fill","none")
            patch = FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={a.get("rx",0)}',
                                  facecolor=fill,edgecolor=a.get("stroke","none"),linewidth=float(a.get("stroke-width",0)))
            ax.add_patch(patch)
        elif tag == "path" and "marker-end" in a:
            nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", a["d"])]
            points = list(zip(nums[::2],nums[1::2]))
            codes = [MPath.MOVETO] + ([MPath.CURVE4]*3 if " C " in a["d"] else [MPath.LINETO]*(len(points)-1))
            p = MPath(points,codes)
            ax.add_patch(FancyArrowPatch(path=p,arrowstyle='-|>',mutation_scale=14,
                                        color=a.get("stroke","#334155"),linewidth=1.7))
        elif tag == "text":
            ax.text(float(a["x"]),float(a["y"]),el.text or "",ha="center" if a.get("text-anchor")=="middle" else "left",
                    va="baseline",fontsize=float(a.get("font-size",14))*0.60,
                    fontweight=a.get("font-weight","normal"),color=a.get("fill","black"),
                    fontfamily="DejaVu Sans Mono" if "Mono" in a.get("font-family","") else "DejaVu Sans")
    output=svg_path.with_suffix(".png")
    fig.savefig(output,dpi=160,facecolor="#fbfcfe")
    plt.close(fig)
    return output.name


def run(input_path, out):
    packet = json.loads(input_path.read_text())
    out.mkdir(parents=True,exist_ok=True)
    terms = relation_terms()
    source = packet["donor"]
    models, donor_log = learn_donor(source, source["journey_law"]["maximum_moves"], terms)
    counter_models, counter_log = learn_donor(source, source["counterfactual_journey_law"]["maximum_moves"], terms)
    natives = [Native(t) for t in packet["targets"]]
    records, reader_records = [], []
    for native in natives:
        graph, record = design(native, models, terms)
        path = out / (native.packet["id"] + ".svg")
        render_svg(graph, native, native.packet["title"],
                   "One arrow = a native action word; the ordinary run selects one action per arrow.", path)
        selected=next(t for t in terms if term_name(t)==record["relation"]["chosen"])
        reader_records.append(read_svg(path,native,models[0],selected))
        make_png(path)
        records.append(record)
    fixed = natives[0]
    graph, record = design(fixed,counter_models,terms)
    record["target_id"] += "_changed_donor"
    path=out / "changed_donor.svg"
    render_svg(graph,fixed,"Same target, one-move donor",
               "A displayed arrow must now carry a whole native word. Read at most one arrow.",path)
    selected=next(t for t in terms if term_name(t)==record["relation"]["chosen"])
    reader_records.append(read_svg(path,fixed,counter_models[0],selected))
    make_png(path)
    records.append(record)
    assert records[0]["relation"]["chosen"] != record["relation"]["chosen"]
    evidence = {"input_sha256":hashlib.sha256(input_path.read_bytes()).hexdigest(),
                "engine_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "donor":donor_log,"changed_donor":counter_log,
                "target_observation":choose_target_probe(natives[0],natives[1]),
                "ambiguous_target_recovery":ambiguity_record(natives,records),
                "runs":records,"svg_readers":reader_records}
    (out / "evidence.json").write_text(json.dumps(evidence,indent=2)+"\n")
    summary={"generated_reader_expressions":len(terms),
             "source":{"shortest":donor_log["shortest_account"],"remaining":len(models),"queries":len(donor_log["probes"])},
             "changed_source":{"shortest":counter_log["shortest_account"],"remaining":len(counter_models),"queries":len(counter_log["probes"])},
             "runs":[{"id":r["target_id"],"domain":r["native_domain_size"],"modes":r["chart"]["chosen_modes"],
                      "chart_tested":r["chart"]["tested"],"chart_valid":r["chart"]["valid"],
                      "relation":r["relation"]["chosen"],"points":len(r["graph"]["vertices"]),
                      "arrows":len(r["graph"]["edges"]),"word":r["native_goal_word"]} for r in records],
             "svg_readers":reader_records}
    (out / "summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    return summary


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--input",type=Path,default=Path(__file__).with_name("inputs.json"))
    parser.add_argument("--out",type=Path,default=Path(__file__).with_name("generated"))
    args=parser.parse_args()
    print(json.dumps(run(args.input,args.out),indent=2))
