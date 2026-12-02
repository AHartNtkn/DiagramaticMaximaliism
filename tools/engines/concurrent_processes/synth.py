#!/usr/bin/env python3
"""Exact finite concurrency certificate synthesis. Python 3.12, standard library."""
import argparse
from collections import deque
from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys

LIMITS = dict(events=16, places=16, transitions=16, linear_extensions=200000,
              reachable_markings=10000)


class Invalid(ValueError):
    pass


def require(test, why):
    if not test:
        raise Invalid(why)


def keys(record, names, where):
    require(type(record) is dict and set(record) == set(names.split()),
            where + ": unexpected or missing fields")


def sequence(value, where):
    require(type(value) is list, where + ": expected array")
    return value


def string(value, where):
    require(type(value) is str, where + ": expected string")


def natural(value, where, upper=None):
    require(type(value) is int and value >= 0 and (upper is None or value < upper),
            where + ": expected nonnegative integer in range")


def names(value, where):
    sequence(value, where)
    for v in value:
        string(v, where)
    require(len(set(value)) == len(value), where + ": duplicate names")


def vector(value, size, where):
    sequence(value, where)
    require(len(value) == size, where + ": vector length")
    for v in value:
        natural(v, where)


def indices(value, n, where, ordered=False):
    sequence(value, where)
    for v in value:
        natural(v, where, n)
    require(len(set(value)) == len(value), where + ": repeated index")
    if ordered:
        require(value == sorted(value), where + ": indices not sorted")


def pairs(value, n, where, unordered=False):
    sequence(value, where)
    for p in value:
        require(type(p) is list and len(p) == 2, where + ": expected pair")
        for v in p:
            natural(v, where, n)
        require(p[0] < p[1] if unordered else p[0] != p[1], where + ": invalid pair")
    require(len({tuple(p) for p in value}) == len(value), where + ": duplicate pair")


def relation(n, edges):
    rows = [0] * n
    for a, b in edges:
        rows[a] |= 1 << b
    for middle in range(n):
        for source in range(n):
            if rows[source] & (1 << middle):
                rows[source] |= rows[middle]
    require(all(not (rows[e] & (1 << e)) for e in range(n)), "cyclic causal relation")
    return [[bool(rows[a] & (1 << b)) for b in range(n)] for a in range(n)]


def word_order(word, independence):
    ind = {tuple(p) for p in independence}
    return relation(len(word), [(a, b) for a in range(len(word))
        for b in range(a + 1, len(word)) if tuple(sorted((word[a], word[b]))) not in ind])


def trace_equal(first, second, independence):
    if sorted(first) != sorted(second):
        return False
    def identities(word):
        counts = {}
        result = []
        for letter in word:
            result.append((letter, counts.get(letter, 0)))
            counts[letter] = counts.get(letter, 0) + 1
        return result
    left, right = identities(first), identities(second)
    where = {v: i for i, v in enumerate(left)}
    mapping = [where[v] for v in right]
    a, b = word_order(first, independence), word_order(second, independence)
    return all(b[i][j] == a[mapping[i]][mapping[j]]
               for i in range(len(first)) for j in range(len(first)))


def validate_poset(p):
    keys(p, "id title events edges conflict cuts trace", "poset")
    string(p["id"], "poset id")
    string(p["title"], "poset title")
    names(p["events"], "events")
    n = len(p["events"])
    require(LIMITS["events"] is None or n <= LIMITS["events"], "event resource limit exceeded")
    pairs(p["edges"], n, "edges")
    pairs(p["conflict"], n, "conflict", True)
    order = relation(n, p["edges"])
    conflict = {tuple(v) for v in p["conflict"]}
    for a, b in conflict:
        for x, y in [(a, b), (b, a)]:
            for z in range(n):
                if order[y][z]:
                    require(x != z and tuple(sorted((x, z))) in conflict,
                            "conflict is not hereditary")
    sequence(p["cuts"], "cuts")
    for cut in p["cuts"]:
        keys(cut, "name members", "cut")
        string(cut["name"], "cut name")
        indices(cut["members"], n, "cut members", True)
    trace = p["trace"]
    if trace is not None:
        keys(trace, "alphabet independence word compare_words", "trace")
        names(trace["alphabet"], "alphabet")
        sequence(trace["independence"], "independence")
        for pair in trace["independence"]:
            require(type(pair) is list and len(pair) == 2, "independence pair")
            require(all(type(v) is str and v in trace["alphabet"] for v in pair)
                    and pair[0] < pair[1], "independence alphabet/order")
        require(len({tuple(v) for v in trace["independence"]}) == len(trace["independence"]),
                "duplicate independence pair")
        sequence(trace["compare_words"], "comparison words")
        for word in [trace["word"]] + trace["compare_words"]:
            sequence(word, "word")
            require(all(type(v) is str and v in trace["alphabet"] for v in word),
                    "letter outside alphabet")
        require(len(trace["word"]) == n, "word/event length mismatch")
        require(order == word_order(trace["word"], trace["independence"]),
                "input order does not equal trace dependence order")
    return order


def enumerate_extensions(predecessors, count):
    require(LIMITS["linear_extensions"] is None or count <= LIMITS["linear_extensions"],
            "linear extension resource limit exceeded")
    n = len(predecessors)
    full = (1 << n) - 1
    result = []
    def visit(mask, order):
        if mask == full:
            result.append(order)
            return
        for e in range(n):
            if not mask & (1 << e) and predecessors[e] & mask == predecessors[e]:
                visit(mask | (1 << e), order + [e])
    visit(0, [])
    return result


def chains_and_antichain(order):
    n = len(order)
    right_to_left = {}
    def augment(a, seen):
        for b in range(n):
            if order[a][b] and b not in seen:
                seen.add(b)
                if b not in right_to_left or augment(right_to_left[b], seen):
                    right_to_left[b] = a
                    return True
        return False
    for a in range(n):
        augment(a, set())
    next_event = {a: b for b, a in right_to_left.items()}
    chains = []
    for first in range(n):
        if first not in right_to_left:
            chain, e = [], first
            while True:
                chain.append(e)
                if e not in next_event:
                    break
                e = next_event[e]
            chains.append(chain)
    antichain = next((list(a) for a in itertools.combinations(range(n), len(chains))
        if all(not order[x][y] and not order[y][x] for x, y in itertools.combinations(a, 2))), None)
    require(antichain is not None, "internal chain/antichain duality failure")
    return chains, antichain


def dimensions(order, extensions, clocks):
    n = len(order)
    if n == 0:
        return dict(lower=0, upper=0, realizer=[], obstruction=None)
    if len(extensions) == 1:
        return dict(lower=1, upper=1, realizer=extensions, obstruction=None)
    failures = []
    for first in extensions:
        rank = {e: i for i, e in enumerate(first)}
        tournament = [[a != b and (order[a][b] or
            (not order[b][a] and rank[a] > rank[b])) for b in range(n)] for a in range(n)]
        second = sorted(range(n), key=lambda e: sum(tournament[v][e] for v in range(n)))
        if all(tournament[second[i]][second[j]] for i in range(n) for j in range(i + 1, n)):
            return dict(lower=2, upper=2, realizer=[first, second], obstruction=None)
        triangle = next(([a, b, c] for a in range(n) for b in range(n) for c in range(n)
            if tournament[a][b] and tournament[b][c] and tournament[c][a]), None)
        require(triangle is not None, "nontransitive tournament without triangle")
        failures.append(dict(order=first, cycle=triangle))
    base_rank = {e: i for i, e in enumerate(extensions[0])}
    realizer = []
    for coordinate in range(len(clocks[0])):
        linear = sorted(range(n), key=lambda e: (clocks[e][coordinate], base_rank[e]))
        if linear not in realizer:
            realizer.append(linear)
    return dict(lower=3, upper=len(realizer), realizer=realizer,
                obstruction=dict(kind="reverse_extension_triangles", rows=failures))


def synth_poset(p):
    order = validate_poset(p)
    n = len(order)
    closure = [[a, b] for a in range(n) for b in range(n) if order[a][b]]
    hasse = [[a, b] for a, b in closure if not any(order[a][c] and order[c][b] for c in range(n))]
    pred = [sum(1 << a for a in range(n) if order[a][b]) for b in range(n)]
    ideals, counts = [], {0: 1}
    for mask in range(1 << n):
        if not all(not mask & (1 << e) or pred[e] & mask == pred[e] for e in range(n)):
            continue
        ideals.append(mask)
        for e in range(n):
            if not mask & (1 << e) and pred[e] & mask == pred[e]:
                target = mask | (1 << e)
                counts[target] = counts.get(target, 0) + counts[mask]
    ideal_set = set(ideals)
    lattice = sorted([m, m | (1 << e)] for m in ideals for e in range(n)
                     if not m & (1 << e) and m | (1 << e) in ideal_set)
    chain_cover, antichain = chains_and_antichain(order)
    clocks = [[sum(a == e or order[a][e] for a in ch) for ch in chain_cover] for e in range(n)]
    configs = [m for m in ideals if all(not (m & (1 << a) and m & (1 << b)) for a, b in p["conflict"])]
    joinless = None
    if p["conflict"]:
        a, b = p["conflict"][0]
        joinless = [pred[a] | (1 << a), pred[b] | (1 << b)]
    cuts = []
    for cut in p["cuts"]:
        mask = sum(1 << e for e in cut["members"])
        witness = next(([a, b] for a, b in hasse if not mask & (1 << a) and mask & (1 << b)), None)
        cuts.append(dict(name=cut["name"], mask=mask, consistent=witness is None, witness=witness))
    total = counts[(1 << n) - 1]
    extensions = enumerate_extensions(pred, total)
    tr = p["trace"]
    equivalence = None if tr is None else [trace_equal(tr["word"], v, tr["independence"])
        for v in tr["compare_words"]]
    return dict(id=p["id"], closure=closure, hasse=hasse, chains=chain_cover,
        antichain=antichain, clocks=clocks, linearization_count=total,
        false_order_pairs=n * (n - 1) // 2 - len(closure), ideal_masks=ideals,
        lattice_edges=lattice, join_irreducibles=[dict(event=e, mask=pred[e] | (1 << e)) for e in range(n)],
        configuration_masks=configs, joinless_pair=joinless, cuts=cuts,
        trace_equivalence=equivalence, dimension=dimensions(order, extensions, clocks))


def validate_net(net):
    keys(net, "id title places transitions pre post initial queries traces", "net")
    for field in ["id", "title"]:
        string(net[field], field)
    for field in ["places", "transitions"]:
        names(net[field], field)
        require(len(net[field]) >= 1 and (LIMITS[field] is None or len(net[field]) <= LIMITS[field]),
                field + ": resource bound")
    p, t = len(net["places"]), len(net["transitions"])
    for field in ["pre", "post"]:
        sequence(net[field], field)
        require(len(net[field]) == p, field + ": matrix height")
        for row in net[field]:
            vector(row, t, field)
    vector(net["initial"], p, "initial marking")
    sequence(net["queries"], "queries")
    for q in net["queries"]:
        keys(q, "name marking counts", "query")
        string(q["name"], "query name")
        vector(q["marking"], p, "query marking")
        if q["counts"] is not None:
            vector(q["counts"], t, "query counts")
            require(all(net["initial"][i] + sum((net["post"][i][j] - net["pre"][i][j])
                    * q["counts"][j] for j in range(t)) == q["marking"][i] for i in range(p)),
                    "query counts do not satisfy state equation")
    sequence(net["traces"], "traces")
    for tr in net["traces"]:
        keys(tr, "name steps", "trace")
        string(tr["name"], "trace name")
        sequence(tr["steps"], "steps")
        for step in tr["steps"]:
            natural(step, "transition index", t)


def kernel_rays(matrix, size):
    """Extreme rays of {v>=0 : matrix v=0}; primitive integer scaling."""
    found = set()
    for support in range(1, 1 << size):
        cols = [i for i in range(size) if support & (1 << i)]
        a = [[Fraction(row[i]) for i in cols] for row in matrix]
        pivots, pivot_row = [], 0
        for j in range(len(cols)):
            pivot = next((i for i in range(pivot_row, len(a)) if a[i][j]), None)
            if pivot is None:
                continue
            a[pivot_row], a[pivot] = a[pivot], a[pivot_row]
            scale = a[pivot_row][j]
            a[pivot_row] = [v / scale for v in a[pivot_row]]
            for i in range(len(a)):
                if i != pivot_row and a[i][j]:
                    factor = a[i][j]
                    a[i] = [x - factor * y for x, y in zip(a[i], a[pivot_row])]
            pivots.append(j)
            pivot_row += 1
        free = [j for j in range(len(cols)) if j not in pivots]
        if len(free) != 1:
            continue
        v = [Fraction(0)] * len(cols)
        v[free[0]] = Fraction(1)
        for i, j in enumerate(pivots):
            v[j] = -a[i][free[0]]
        if not all(x > 0 for x in v):
            continue
        den = math.lcm(*(x.denominator for x in v))
        integers = [x.numerator * (den // x.denominator) for x in v]
        divisor = math.gcd(*integers)
        result = [0] * size
        for i, value in zip(cols, integers):
            result[i] = value // divisor
        found.add(tuple(result))
    return [list(v) for v in sorted(found)]


def enabled(net, marking, t):
    return all(marking[p] >= net["pre"][p][t] for p in range(len(marking)))


def fire(net, marking, t):
    require(enabled(net, marking, t), "disabled transition in requested firing trace")
    return tuple(marking[p] - net["pre"][p][t] + net["post"][p][t]
                 for p in range(len(marking)))


def synth_net(net):
    validate_net(net)
    p, t = len(net["places"]), len(net["transitions"])
    c = [[net["post"][i][j] - net["pre"][i][j] for j in range(t)] for i in range(p)]
    s_inv = kernel_rays(list(map(list, zip(*c))), p)
    t_inv = kernel_rays(c, t)
    siphons, traps = [], []
    for mask in range(1, 1 << p):
        produce = {j for j in range(t) if any(mask & (1 << i) and net["post"][i][j] for i in range(p))}
        consume = {j for j in range(t) if any(mask & (1 << i) and net["pre"][i][j] for i in range(p))}
        if produce <= consume:
            siphons.append(mask)
        if consume <= produce:
            traps.append(mask)
    start = tuple(net["initial"])
    parents = {start: None}
    todo = deque([start])
    transitions = []
    while todo:
        marking = todo.popleft()
        for j in range(t):
            if enabled(net, marking, j):
                target = fire(net, marking, j)
                if target not in parents:
                    require(LIMITS["reachable_markings"] is None or len(parents) < LIMITS["reachable_markings"],
                            "reachability resource limit exceeded; no complete certificate emitted")
                    parents[target] = (marking, j)
                    todo.append(target)
                transitions.append((marking, j, target))
    reachable = sorted(parents)
    index = {m: i for i, m in enumerate(reachable)}
    edges = sorted([index[a], j, index[b]] for a, j, b in transitions)
    outgoing = [set() for _ in reachable]
    backwards = [set() for _ in reachable]
    for a, j, b in edges:
        outgoing[a].add(j)
        backwards[b].add(a)
    live_t = []
    for j in range(t):
        possible = {i for i, options in enumerate(outgoing) if j in options}
        pending = list(possible)
        while pending:
            for v in backwards[pending.pop()]:
                if v not in possible:
                    possible.add(v)
                    pending.append(v)
        live_t.append(len(possible) == len(reachable))
    def path(marking):
        if marking not in parents:
            return None
        result = []
        while parents[marking] is not None:
            marking, j = parents[marking]
            result.append(j)
        return list(reversed(result))
    def tokens(mask, marking):
        return sum(marking[i] for i in range(p) if mask & (1 << i))
    def dot(a, b):
        return sum(x * y for x, y in zip(a, b))
    queries = []
    for q in net["queries"]:
        target = tuple(q["marking"])
        inv = next((i for i, y in enumerate(s_inv) if dot(y, start) != dot(y, target)), None)
        si = next((m for m in siphons if tokens(m, start) == 0 and tokens(m, target) > 0), None)
        tr = next((m for m in traps if tokens(m, start) > 0 and tokens(m, target) == 0), None)
        queries.append(dict(name=q["name"], reachable=target in parents, path=path(target),
            counts=q["counts"], invariant_obstruction=inv, siphon_obstruction=si, trap_obstruction=tr))
    trace_results = []
    for tr in net["traces"]:
        markings = [list(start)]
        current = start
        for j in tr["steps"]:
            current = fire(net, current, j)
            markings.append(list(current))
        trace_results.append(dict(name=tr["name"], markings=markings,
            deadlock=not any(enabled(net, current, j) for j in range(t)),
            emptied_siphons=[m for m in siphons if tokens(m, start) > 0 and tokens(m, current) == 0]))
    return dict(id=net["id"], incidence=c, s_invariants=s_inv, t_invariants=t_inv,
        siphons=siphons, traps=traps, reachable=[list(m) for m in reachable], reach_edges=edges,
        bounds=[max(m[i] for m in reachable) for i in range(p)],
        deadlocks=[i for i, options in enumerate(outgoing) if not options],
        live_transitions=live_t, live=all(live_t), queries=queries, traces=trace_results)


def reject_number(value):
    raise Invalid("nonintegral JSON number or nonfinite constant: " + value)


def unique_object(items):
    result = {}
    for name, value in items:
        require(name not in result, "duplicate JSON key: " + name)
        result[name] = value
    return result


def synth(raw):
    world = json.loads(raw, parse_float=reject_number, parse_constant=reject_number,
                       object_pairs_hook=unique_object)
    keys(world, "format title posets nets", "world")
    require(world["format"] == "q90-world-v1", "unknown input format")
    string(world["title"], "title")
    for field in ["posets", "nets"]:
        sequence(world[field], field)
        ids = [item.get("id") if type(item) is dict else None for item in world[field]]
        require(all(type(v) is str for v in ids) and len(set(ids)) == len(ids), "invalid or duplicate identifiers")
    return dict(format="q90-certificate-v1", input_sha256=hashlib.sha256(raw).hexdigest(),
                posets=[synth_poset(p) for p in world["posets"]],
                nets=[synth_net(n) for n in world["nets"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?")
    parser.add_argument("output", nargs="?")
    parser.add_argument("--limits", action="store_true")
    parser.add_argument("--unlimited", action="store_true",
                        help="remove explicit budgets; unbounded-net search may not terminate")
    args = parser.parse_args()
    if args.unlimited:
        for name in LIMITS:
            LIMITS[name] = None
    if args.limits:
        print(json.dumps(LIMITS, sort_keys=True))
        return
    require(args.input is not None and args.output is not None, "input and output paths required")
    certificate = synth(Path(args.input).read_bytes())
    Path(args.output).write_text(json.dumps(certificate, sort_keys=True, ensure_ascii=False, indent=2)
                                 + "\n", encoding="utf-8")
    print(json.dumps(dict(status="ok", posets=len(certificate["posets"]), nets=len(certificate["nets"]))))


if __name__ == "__main__":
    try:
        main()
    except (Invalid, OSError, UnicodeError, json.JSONDecodeError, RecursionError, MemoryError) as exc:
        print(json.dumps(dict(status="error", message=str(exc))), file=sys.stderr)
        sys.exit(1)
