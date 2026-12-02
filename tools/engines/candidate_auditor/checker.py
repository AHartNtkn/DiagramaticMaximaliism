#!/usr/bin/env python3
"""Standalone exact finite Q100 verifier.

Parser/evaluator/report plumbing is adapted from the producer; graph algorithms
are separately written. See CHECKER_REVIEW.md for the independence boundary.
No sibling imports, candidate-supplied executable code, or floating arithmetic.
"""
import collections
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys


class Invalid(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Invalid(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def reject_number(value):
    raise Invalid("noninteger JSON number or nonfinite constant: " + value)


def unique_object(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "duplicate JSON key: " + key)
        out[key] = value
    return out


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_object,
                      parse_float=reject_number, parse_constant=reject_number)


def rational(value):
    require(type(value) is str and re.fullmatch(r"-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?", value) is not None,
            "expected canonical rational string")
    q = Fraction(value)
    require(str(q) == value, "rational is not reduced/canonical: " + value)
    return q


def encode(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, (tuple, list)):
        return [encode(v) for v in value]
    if isinstance(value, dict):
        return {k: encode(v) for k, v in value.items()}
    return value


def keys(value, wanted, name):
    require(type(value) is dict and set(value) == set(wanted.split()), "invalid fields: " + name)


def name(value):
    require(type(value) is str and bool(value), "expected nonempty identifier")


def scalar_type(e, dimensions):
    if type(e) is bool:
        return "b"
    if type(e) is str:
        rational(e)
        return "q"
    require(type(e) is list and len(e) >= 1 and type(e[0]) is str, "invalid scalar expression")
    op = e[0]
    if op in ("x", "v", "t"):
        require(len(e) == 2 and type(e[1]) is int and op in dimensions and 0 <= e[1] < dimensions[op],
                "invalid coordinate or variable scope")
        return "q"
    if op == "lookup":
        require(len(e) == 4 and type(e[1]) is list and len(e[1]) > 0 and type(e[2]) is list, "invalid lookup")
        require(all(scalar_type(k, dimensions) == "q" for k in e[1]), "lookup key type")
        require(type(e[3]) in (bool, str), "lookup default must be a scalar literal")
        result_type = scalar_type(e[3], {})
        seen = set()
        for row in e[2]:
            require(type(row) is list and len(row) == 2 and type(row[0]) is list and len(row[0]) == len(e[1]), "lookup row")
            k = tuple(rational(v) for v in row[0])
            require(k not in seen, "duplicate lookup key")
            seen.add(k)
            require(type(row[1]) in (bool, str) and scalar_type(row[1], {}) == result_type, "lookup value type")
        return result_type
    arities = {"-": (1, 2), "/": (2,), "abs": (1,), "eq": (2,), "lt": (2,), "le": (2,), "not": (1,), "if": (3,)}
    if op in ("+", "*", "min", "max", "and", "or"):
        require(len(e) >= 3, "variadic operation needs two arguments")
    else:
        require(op in arities and len(e)-1 in arities[op], "unknown operation or wrong arity")
    kinds = [scalar_type(a, dimensions) for a in e[1:]]
    if op == "if":
        require(kinds[0] == "b" and kinds[1] == kinds[2], "conditional type mismatch")
        return kinds[1]
    if op == "eq":
        require(kinds[0] == kinds[1], "equality type mismatch")
        return "b"
    if op in ("and", "or", "not"):
        require(all(k == "b" for k in kinds), "Boolean operand required")
        return "b"
    require(all(k == "q" for k in kinds), "rational operand required")
    return "b" if op in ("lt", "le") else "q"


def vector_type(v, dimensions, length=None, empty=False):
    require(type(v) is list and (empty or len(v) > 0), "expected expression vector")
    require(length is None or len(v) == length, "vector dimension mismatch")
    require(all(scalar_type(e, dimensions) == "q" for e in v), "rational vector required")


def boolean_type(e, dimensions):
    require(scalar_type(e, dimensions) == "b", "Boolean predicate required")


def evaluate(e, env):
    if type(e) is bool:
        return e
    if type(e) is str:
        return rational(e)
    op = e[0]
    if op in ("x", "v", "t"):
        return env[op][e[1]]
    if op == "if":
        return evaluate(e[2] if evaluate(e[1], env) else e[3], env)
    if op == "and":
        return all(evaluate(a, env) for a in e[1:])
    if op == "or":
        return any(evaluate(a, env) for a in e[1:])
    if op == "lookup":
        k = tuple(evaluate(a, env) for a in e[1])
        for row in e[2]:
            if k == tuple(rational(v) for v in row[0]):
                return evaluate(row[1], {})
        return evaluate(e[3], {})
    a = [evaluate(x, env) for x in e[1:]]
    if op == "+":
        return sum(a, Fraction(0))
    if op == "*":
        out = Fraction(1)
        for v in a:
            out *= v
        return out
    if op == "-":
        return -a[0] if len(a) == 1 else a[0]-a[1]
    if op == "/":
        require(a[1] != 0, "division by zero in evaluated expression")
        return a[0]/a[1]
    if op == "abs":
        return abs(a[0])
    if op == "min":
        return min(a)
    if op == "max":
        return max(a)
    if op == "eq":
        return type(a[0]) is type(a[1]) and a[0] == a[1]
    if op == "lt":
        return a[0] < a[1]
    if op == "le":
        return a[0] <= a[1]
    if op == "not":
        return not a[0]
    raise Invalid("unreachable expression operation")


def vec(expressions, **env):
    return tuple(evaluate(e, env) for e in expressions)


def named(records, expected, label):
    require(type(records) is list, "expected declaration list: " + label)
    seen = set()
    for r in records:
        keys(r, expected, label)
        name(r["id"])
        require(r["id"] not in seen, "duplicate declaration: " + r["id"])
        seen.add(r["id"])
    return sorted(records, key=lambda r: r["id"])


def validate(c):
    keys(c, "schema id contract space universe semantic task laws local repair observation geometry base grid viewport modalities cues gestures views coupled symmetries", "candidate")
    require(c["schema"] == "q100.candidate/1", "unsupported candidate schema")
    name(c["id"])
    name(c["contract"])
    keys(c["space"], "axes ambient legal", "space")
    axes = c["space"]["axes"]
    require(type(axes) is list and len(axes) > 0, "nonempty axes required")
    for axis in axes:
        require(type(axis) is list and len(axis) > 0, "empty axis")
        q = [rational(x) for x in axis]
        require(all(a < b for a, b in zip(q, q[1:])), "axis not strictly increasing")
    d = len(axes)
    context = {"x": d}
    for k in ("ambient", "legal"):
        boolean_type(c["space"][k], context)
    for k in ("semantic", "task", "observation", "geometry", "base"):
        vector_type(c[k], context)
    for k in ("local", "repair"):
        if c[k] is not None:
            vector_type(c[k], context, d)
    require(type(c["universe"]) is list and len(c["universe"]) > 0, "nonempty universe required")
    seen = set()
    for r in c["universe"]:
        keys(r, "semantic task", "universe entry")
        require(type(r["semantic"]) is list and len(r["semantic"]) == len(c["semantic"]), "semantic label dimension")
        require(type(r["task"]) is list and len(r["task"]) == len(c["task"]), "task answer dimension")
        s = tuple(rational(x) for x in r["semantic"])
        tuple(rational(x) for x in r["task"])
        require(s not in seen, "duplicate semantic label")
        seen.add(s)
    require(rational(c["grid"]) > 0, "positive grid required")
    require(type(c["viewport"]) is list and len(c["viewport"]) == 2, "viewport interval required")
    require(rational(c["viewport"][0]) < rational(c["viewport"][1]), "invalid viewport interval")
    for r in named(c["laws"], "id test", "laws"):
        boolean_type(r["test"], context)
    for r in named(c["modalities"], "id observation", "modalities"):
        require(r["id"] not in ("observation", "grid"), "reserved modality identifier")
        vector_type(r["observation"], context)
    for r in named(c["cues"], "id test meaning", "cues"):
        boolean_type(r["test"], context)
        boolean_type(r["meaning"], context)
    for r in named(c["gestures"], "id guard next", "gestures"):
        boolean_type(r["guard"], context)
        vector_type(r["next"], context, d)
    views = {}
    for r in named(c["views"], "id project repair", "views"):
        vector_type(r["project"], context)
        views[r["id"]] = len(r["project"])
        if r["repair"] is not None:
            vector_type(r["repair"], {"v": views[r["id"]]}, views[r["id"]])
    for r in named(c["coupled"], "id view guard request lift anchors", "coupled"):
        require(type(r["view"]) is str and r["view"] in views, "unknown coupled view")
        vdim = views[r["view"]]
        boolean_type(r["guard"], {"v": vdim})
        vector_type(r["request"], {"v": vdim}, vdim)
        vector_type(r["lift"], {"x": d, "t": vdim}, d)
        vector_type(r["anchors"], context, empty=True)
    for r in named(c["symmetries"], "id next", "symmetries"):
        vector_type(r["next"], context, d)


def lookup_paths(node, path):
    out = []
    if type(node) is list:
        if node and node[0] == "lookup":
            out.append(path)
        for i, child in enumerate(node):
            out.extend(lookup_paths(child, path + "/" + str(i)))
    elif type(node) is dict:
        for k in sorted(node):
            out.extend(lookup_paths(node[k], path + "/" + k))
    return out


def partition(items, key):
    groups = {}
    for i in items:
        groups.setdefault(key(i), []).append(i)
    return sorted(groups.values(), key=lambda a: a[0])


def components(items, pairs):
    """Undirected transitive closure, independent of producer union/find."""
    items = tuple(sorted(items))
    at = {node: i for i, node in enumerate(items)}
    size = len(items)
    joined = [[i == j for j in range(size)] for i in range(size)]
    for left, right in pairs:
        joined[at[left]][at[right]] = True
        joined[at[right]][at[left]] = True
    for middle in range(size):
        for left in range(size):
            if joined[left][middle]:
                for right in range(size):
                    if joined[middle][right]:
                        joined[left][right] = True
    remaining = set(items)
    groups = []
    for node in items:
        if node in remaining:
            group = [other for other in items if joined[at[node]][at[other]]]
            groups.append(group)
            remaining.difference_update(group)
    return groups


def all_reach_paths(nodes, commands, transition):
    """Floyd--Warshall and distance-decreasing lexical reconstruction."""
    nodes = tuple(sorted(nodes))
    commands = tuple(sorted(commands))
    pos = {node: i for i, node in enumerate(nodes)}
    count = len(nodes)
    unreachable = count + 1
    distances = [[unreachable for _ in nodes] for _ in nodes]
    edges = {}
    for source in nodes:
        edges[source] = tuple((command, transition[command][source][1])
                              for command in commands
                              if transition[command][source][0] == 'ok')
        distances[pos[source]][pos[source]] = 0
        for _, target in edges[source]:
            distances[pos[source]][pos[target]] = min(
                distances[pos[source]][pos[target]], 1)
    for middle in range(count):
        for source in range(count):
            prefix = distances[source][middle]
            if prefix == unreachable:
                continue
            for target in range(count):
                suffix = distances[middle][target]
                if suffix == unreachable:
                    continue
                distances[source][target] = min(
                    distances[source][target], prefix + suffix)
    words = {}
    for source in nodes:
        row = {}
        for target in nodes:
            remaining = distances[pos[source]][pos[target]]
            if remaining == unreachable:
                continue
            cursor = source
            word = []
            while remaining:
                found = False
                for command, successor in edges[cursor]:
                    if distances[pos[successor]][pos[target]] == remaining - 1:
                        word.append(command)
                        cursor = successor
                        remaining -= 1
                        found = True
                        break
                require(found, 'internal Floyd--Warshall witness reconstruction failed')
            row[target] = word
        words[source] = row
    return words


def trace_analysis(nodes, commands, transition, outputs):
    """Partition refinement plus independent least distinguishing depths.

    Distinguishing depths solve a finite Bellman fixed point on unordered state
    pairs. This avoids the producer's product-state breadth-first search.
    """
    nodes = tuple(sorted(nodes))
    commands = tuple(sorted(commands))
    classes = partition(nodes, lambda node: outputs[node])
    while True:
        block = {node: i for i, members in enumerate(classes) for node in members}
        signatures = {node: (outputs[node], tuple(
            (transition[command][node][0], block[transition[command][node][1]])
            for command in commands)) for node in nodes}
        refined = partition(nodes, lambda node: signatures[node])
        if refined == classes:
            break
        classes = refined
    pairs = [(a, b) for i, a in enumerate(nodes) for b in nodes[i + 1:]]
    depth = {pair: 0 for pair in pairs if outputs[pair[0]] != outputs[pair[1]]}

    def ordered(a, b):
        return (a, b) if a < b else (b, a)

    changed = True
    while changed:
        changed = False
        for a, b in pairs:
            previous = depth.get((a, b))
            if previous == 0:
                continue
            possible = []
            for command in commands:
                status_a, next_a = transition[command][a]
                status_b, next_b = transition[command][b]
                if status_a != status_b:
                    possible.append(1)
                elif next_a != next_b:
                    successor_depth = depth.get(ordered(next_a, next_b))
                    if successor_depth is not None:
                        possible.append(successor_depth + 1)
            if possible:
                best = min(possible)
                if previous is None or best < previous:
                    depth[(a, b)] = best
                    changed = True
    words = {}
    for a, b in pairs:
        remaining = depth.get((a, b))
        if remaining is None:
            words[(a, b)] = None
            continue
        word = []
        left, right = a, b
        while remaining:
            found = False
            for command in commands:
                status_left, next_left = transition[command][left]
                status_right, next_right = transition[command][right]
                if status_left != status_right:
                    if remaining == 1:
                        word.append(command)
                        remaining = 0
                        found = True
                        break
                    continue
                successor_depth = (None if next_left == next_right else
                                   depth.get(ordered(next_left, next_right)))
                if successor_depth == remaining - 1:
                    word.append(command)
                    left, right = next_left, next_right
                    remaining -= 1
                    found = True
                    break
            require(found, 'internal distinguishing-depth reconstruction failed')
        words[(a, b)] = word
    block = {node: i for i, group in enumerate(classes) for node in group}
    require(all((block[a] == block[b]) == (words[(a, b)] is None)
                for a, b in pairs), 'independent trace algorithms disagree')
    return classes, words


def trace(start, word, transition, observation):
    states = [start]
    records = []
    s = start
    for a in word:
        status, s = transition[a][s]
        states.append(s)
        records.append({"status": status, "observation": observation[s]})
    return {"states": states, "records": records}


def path_record(start, end, word, transition):
    states = [start]
    s = start
    for a in word:
        status, s = transition[a][s]
        require(status == "ok", "internal path uses an unsuccessful command")
        states.append(s)
    require(s == end, "internal path endpoint mismatch")
    return {"start": start, "end": end, "word": word, "states": states}


def norm_inf(a, b):
    return max(abs(x-y) for x, y in zip(a, b))


def square_distance(a, b):
    return sum(((x-y)*(x-y) for x, y in zip(a, b)), Fraction(0))


def minimum_record(values, empty="inf"):
    if not values:
        return {"value": empty, "witness": None}
    value, witness = min(values, key=lambda r: (r[0], canonical(encode(r[1]))))
    return {"value": value, "witness": witness}


def group_closure(n, generators):
    identity = tuple(range(n))
    found = {identity}
    queue = collections.deque([identity])
    while queue:
        p = queue.popleft()
        for g in generators:
            q = tuple(g[p[i]] for i in range(n))
            if q not in found:
                found.add(q)
                queue.append(q)
    return sorted(found)


def analyse(c):
    validate(c)
    M = [tuple(x) for x in itertools.product(*[[rational(q) for q in a] for a in c["space"]["axes"]])
         if evaluate(c["space"]["ambient"], {"x": tuple(x)})]
    index = {x: i for i, x in enumerate(M)}
    C = [i for i, x in enumerate(M) if evaluate(c["space"]["legal"], {"x": x})]
    legal = set(C)
    sem = {i: vec(c["semantic"], x=M[i]) for i in C}
    task = {i: vec(c["task"], x=M[i]) for i in C}
    observation = {i: vec(c["observation"], x=M[i]) for i in C}
    geometry = {i: vec(c["geometry"], x=M[i]) for i in C}
    base = {i: vec(c["base"], x=M[i]) for i in C}
    universe = {tuple(rational(x) for x in r["semantic"]): tuple(rational(x) for x in r["task"]) for r in c["universe"]}
    fibers = {s: [i for i in C if sem[i] == s] for s in sorted(universe)}
    unknown = [i for i in C if sem[i] not in universe]
    wrong = [i for i in C if sem[i] in universe and task[i] != universe[sem[i]]]
    missing = [s for s in fibers if not fibers[s]]
    coverage = {"empty": not bool(C), "missing": missing, "unknown": unknown, "wrong_task": wrong,
                "fibers": [{"semantic": s, "states": fibers[s]} for s in fibers],
                "sound": bool(C) and not unknown and not wrong and not missing,
                "exact": bool(C) and not unknown and not wrong and all(len(v) == 1 for v in fibers.values())}

    def selected_repair(raw):
        if raw not in index:
            return None
        if c["repair"] is None:
            return index[raw] if index[raw] in legal else None
        target = vec(c["repair"], x=raw)
        j = index.get(target)
        return j if j in legal else None

    def pipeline(expr):
        targets = []
        for i, x in enumerate(M):
            z = x if expr is None else vec(expr, x=x)
            j = index.get(z)
            targets.append(j if j in legal else None)
        bad = [i for i, j in enumerate(targets) if j is None]
        nonfixed = [i for i in C if targets[i] != i]
        return {"available": expr is not None or (bool(C) and len(C) == len(M)),
                "total": bool(C) and not bad, "retraction": bool(C) and not bad and not nonfixed,
                "targets": targets, "bad": bad, "nonfixed": nonfixed}

    repair = pipeline(c["repair"])
    local = pipeline(c["local"])
    local_valid = c["local"] is not None and local["retraction"]
    repair_valid = repair["available"] and repair["retraction"]
    native_free = not lookup_paths(c["space"]["ambient"], "/space/ambient")
    local_free = native_free and not lookup_paths(c["local"], "/local")
    runtime_paths = lookup_paths(c["space"]["ambient"], "/space/ambient")
    for key in ("local", "repair", "observation", "geometry", "base", "modalities", "gestures", "views", "coupled", "symmetries"):
        runtime_paths.extend(lookup_paths(c[key], "/" + key))
    tiers = {k: [] for k in ("A", "L", "E", "U")}
    law_details = []
    for law in sorted(c["laws"], key=lambda r: r["id"]):
        bad = [i for i, x in enumerate(M) if not evaluate(law["test"], {"x": x})]
        lbad = [i for i, j in enumerate(local["targets"]) if j is None or not evaluate(law["test"], {"x": M[j]})]
        rbad = [i for i, j in enumerate(repair["targets"]) if j is None or not evaluate(law["test"], {"x": M[j]})]
        tier = "U"
        if C and not (set(bad) & legal):
            if not bad and native_free:
                tier = "A"
            elif local_valid and local_free and not lbad:
                tier = "L"
            elif not bad or (local_valid and not lbad) or (repair_valid and not rbad):
                tier = "E"
        tiers[tier].append(law["id"])
        law_details.append({"id": law["id"], "tier": tier, "raw_bad": bad,
                            "local_valid": local_valid, "local_bad": lbad,
                            "repair_valid": repair_valid, "repair_bad": rbad})
    laws = {"partition": tiers, "details": law_details, "table_free": not runtime_paths,
            "lookup_paths": sorted(runtime_paths)}

    views = {r["id"]: r for r in c["views"]}
    projections = {k: [vec(r["project"], x=x) for x in M] for k, r in views.items()}
    transition = {}
    illegal_moves = []
    for g in sorted(c["gestures"], key=lambda r: r["id"]):
        label = "g:" + g["id"]
        transition[label] = {}
        for i in C:
            if not evaluate(g["guard"], {"x": M[i]}):
                transition[label][i] = ("refused", i)
                continue
            z = vec(g["next"], x=M[i])
            j = index.get(z)
            if j not in legal:
                transition[label][i] = ("error", i)
                illegal_moves.append({"state": i, "command": label, "target": z})
            else:
                transition[label][i] = ("ok", j)
    edits = []
    coupled_specs = sorted(c["coupled"], key=lambda r: r["id"])
    for e in coupled_specs:
        label = "e:" + e["id"]
        transition[label] = {}
        pi = projections[e["view"]]
        for i in C:
            if not evaluate(e["guard"], {"v": pi[i]}):
                transition[label][i] = ("refused", i)
                continue
            t = vec(e["request"], v=pi[i])
            raw = vec(e["lift"], x=M[i], t=t)
            j = selected_repair(raw)
            transition[label][i] = ("error", i) if j is None else ("ok", j)
            anchors = vec(e["anchors"], x=M[i])
            lifts = [k for k in C if pi[k] == t and vec(e["anchors"], x=M[k]) == anchors]
            edits.append({"id": e["id"], "state": i, "target": t, "raw": raw, "result": j,
                          "raw_projects": raw in index and pi[index[raw]] == t,
                          "put_get": j is not None and pi[j] == t,
                          "anchor_ok": j is not None and vec(e["anchors"], x=M[j]) == anchors,
                          "legal_lifts": lifts})
    ordinary = sorted(a for a in transition if a.startswith("g:"))
    all_commands = sorted(transition)
    paths = all_reach_paths(C, ordinary, transition)
    signatures = {i: (observation[i], frozenset(observation[j] for j in paths[i])) for i in C}
    parts = {"E0": partition(C, lambda i: observation[i]), "E1": partition(C, lambda i: signatures[i])}
    words = {}
    for level, commands in (("E2", ordinary), ("E3", all_commands)):
        parts[level], words[level] = trace_analysis(C, commands, transition, observation)
    block = {level: {i: b for b, group in enumerate(groups) for i in group} for level, groups in parts.items()}
    separators = {}
    options = []
    for i, j in itertools.combinations(C, 2):
        if block["E0"][i] != block["E0"][j] or block["E1"][i] == block["E1"][j]:
            continue
        for a, b in ((i, j), (j, i)):
            other = {observation[k] for k in paths[b]}
            for target, word in paths[a].items():
                if observation[target] not in other:
                    options.append(((len(word), tuple(word), i, j, a, target),
                                    {"pair": [i, j], "side": a, "other": b, "observation": observation[target],
                                     "path": path_record(a, target, word, transition)}))
    separators["E0_E1"] = min(options, key=lambda r: r[0])[1] if options else None
    for previous, level in (("E1", "E2"), ("E2", "E3")):
        options = []
        for (i, j), word in words[level].items():
            if block[previous][i] == block[previous][j] and word is not None:
                options.append(((len(word), tuple(word), i, j), {"pair": [i, j], "word": word,
                                "left": trace(i, word, transition, observation), "right": trace(j, word, transition, observation)}))
        separators[previous + "_" + level] = min(options, key=lambda r: r[0])[1] if options else None
    edges = [(i, transition[a][i][1]) for i in C for a in ordinary if transition[a][i][0] == "ok"]
    invariant_atoms = components(C, edges)
    observation_pairs = [(i, j) for i, j in itertools.combinations(C, 2) if observation[i] == observation[j]]
    observable_atoms = components(C, edges + observation_pairs)
    base_returns = []
    for i in C:
        options = [(len(word), tuple(word), j) for j, word in paths[i].items() if j != i and base[j] == base[i]]
        if options:
            _, word, j = min(options)
            rec = path_record(i, j, list(word), transition)
            rec["output_changed"] = observation[i] != observation[j]
            base_returns.append(rec)
    noninjective = []
    for a in all_commands:
        collisions = [(i, j) for i, j in itertools.combinations(C, 2)
                      if transition[a][i][0] == transition[a][j][0] == "ok" and transition[a][i][1] == transition[a][j][1]]
        if collisions:
            i, j = collisions[0]
            noninjective.append({"command": a, "pair": [i, j], "target": transition[a][i][1]})

    cue_specs = sorted(c["cues"], key=lambda r: r["id"])
    cue_values = {r["id"]: {i: evaluate(r["test"], {"x": M[i]}) for i in C} for r in cue_specs}
    # Independent bit-mask hitting-set computation of minimal certificates.
    cert_members = {i: set() for i in C}
    cue_certificates = []
    for i in C:
        true_ids = [r['id'] for r in cue_specs if cue_values[r['id']][i]]
        wrong_masks = [sum(1 << k for k, ident in enumerate(true_ids)
                           if cue_values[ident][j]) for j in C if task[j] != task[i]]
        certificates = {}
        for mask in range(1 << len(true_ids)):
            certificates[mask] = all(mask & ~wrong for wrong in wrong_masks)
        minimal = []
        for mask, certifies in certificates.items():
            if not certifies:
                continue
            if any(certificates[mask ^ (1 << k)] for k in range(len(true_ids))
                   if mask & (1 << k)):
                continue
            subset = [ident for k, ident in enumerate(true_ids) if mask & (1 << k)]
            minimal.append(subset)
            cert_members[i].update(subset)
        minimal.sort(key=lambda subset: (len(subset), subset))
        cue_certificates.append({'state': i, 'certificates': minimal})
    # A true cue is available at a state iff every state in its observation
    # equivalence class satisfies that cue. Compute this by fiber intersection.
    observation_fibers = partition(C, lambda i: observation[i])
    available_cues = {}
    for fiber in observation_fibers:
        common = {r['id'] for r in cue_specs}
        for j in fiber:
            common.intersection_update(ident for ident in common.copy()
                                       if cue_values[ident][j])
        for i in fiber:
            available_cues[i] = frozenset(common)
    raw_cue_certificates = []
    raw_cert_members = {}
    for record in cue_certificates:
        i = record['state']
        available_certificates = [subset for subset in record['certificates']
                                  if all(ident in available_cues[i] for ident in subset)]
        raw_cue_certificates.append({'state': i, 'certificates': available_certificates})
        raw_cert_members[i] = {ident for subset in available_certificates for ident in subset}
    cues = []
    walls = []
    for r in cue_specs:
        ident = r["id"]
        p = cue_values[ident]
        meaning = {i: evaluate(r["meaning"], {"x": M[i]}) for i in C}
        wall = [{"cue": ident, "state": i, "command": a, "target": transition[a][i][1]}
                for i in C for a in ordinary if transition[a][i][0] == "ok" and p[i] != p[transition[a][i][1]]]
        walls.extend(wall)
        refutations, unrefuted, classes, raw_classes = [], [], [], []
        universal = bool(C) and all(p.values())
        for i in C:
            if not p[i]:
                continue
            label = "Universal" if universal else "Discriminative" if ident in cert_members[i] else "Incidental"
            classes.append({"state": i, "class": label})
            if ident not in available_cues[i]:
                raw_label = "Unavailable"
            elif universal:
                raw_label = "Universal"
            elif ident in raw_cert_members[i]:
                raw_label = "Discriminative"
            else:
                raw_label = "Incidental"
            raw_classes.append({"state": i, "class": raw_label})
            options = [(len(word), tuple(word), j) for j, word in paths[i].items() if not p[j]]
            if options:
                _, word, j = min(options)
                refutations.append(path_record(i, j, list(word), transition))
            else:
                unrefuted.append(i)
        observation_bad = sorted([i, j] for fiber in observation_fibers
                                 for i, j in itertools.combinations(fiber, 2) if p[i] != p[j])
        cues.append({"id": ident, "invariant": not wall, "true": [i for i in C if p[i]],
                     "observable": not observation_bad, "observation_bad_pairs": observation_bad,
                     "warrant_bad": [i for i in C if p[i] and not meaning[i]],
                     "meaning_not_semantic": [[i, j] for i, j in itertools.combinations(C, 2) if sem[i] == sem[j] and meaning[i] != meaning[j]],
                     "classification": classes, "raw_classification": raw_classes,
                     "refutations": refutations, "unrefuted": unrefuted})
    distinguished = {}
    for level in parts:
        distinguished[level] = [[a, b] for a, b in itertools.combinations(sorted(fibers), 2) if fibers[a] and fibers[b]
                                and all(block[level][i] != block[level][j] for i in fibers[a] for j in fibers[b])]
    epistemic = {"partitions": parts, "reachability": [{"state": i, "targets": sorted(paths[i])} for i in C],
                 "invariant_atoms": invariant_atoms, "observable_invariant_atoms": observable_atoms,
                 "separators": separators, "base_returns": base_returns, "noninjective": noninjective,
                 "walls": walls, "illegal_moves": illegal_moves, "distinguished": distinguished,
                 "minimal_cue_certificates": cue_certificates,
                 "raw_minimal_cue_certificates": raw_cue_certificates}

    view_reports = []
    for ident in sorted(views):
        r = views[ident]
        pi = projections[ident]
        pv, pc = sorted(set(pi)), {pi[i] for i in C}
        vr = {v: (v if r["repair"] is None else vec(r["repair"], v=v)) for v in pv}
        range_bad = [v for v in pv if vr[v] not in pc]
        nonfixed = [v for v in sorted(pc) if vr[v] != v]
        available = repair["available"] and (r["repair"] is not None or set(pv) == pc)
        bad = []
        for i in range(len(M)):
            j = repair["targets"][i]
            left = None if j is None else pi[j]
            right = vr[pi[i]]
            if left is None or left != right:
                bad.append({"state": i, "left": left, "right": right})
        status = "unavailable" if not available else "pass" if not bad and not range_bad and not nonfixed and repair["retraction"] else "fail"
        view_reports.append({"id": ident, "status": status, "bad": bad, "range_bad": range_bad, "nonfixed": nonfixed,
                             "first": bad[0] if bad else None})

    lens_failures = []
    for e in coupled_specs:
        pi = projections[e["view"]]
        targets = sorted({pi[i] for i in C})
        put = {(i, t): selected_repair(vec(e["lift"], x=M[i], t=t)) for i in C for t in targets}
        for i in C:
            for t in targets:
                j = put[(i, t)]
                if j is None or pi[j] != t:
                    lens_failures.append({"edit": e["id"], "law": "PutGet", "state": i, "first": t, "second": None, "left": j, "right": None})
            j = put[(i, pi[i])]
            if j is None or j != i:
                lens_failures.append({"edit": e["id"], "law": "GetPut", "state": i, "first": pi[i], "second": None, "left": j, "right": i})
            for t in targets:
                for u in targets:
                    mid = put[(i, t)]
                    left = None if mid is None else put[(mid, u)]
                    right = put[(i, u)]
                    if left is None or right is None or left != right:
                        lens_failures.append({"edit": e["id"], "law": "PutPut", "state": i, "first": t, "second": u, "left": left, "right": right})

    symmetry_errors, generators = [], []
    for g in sorted(c["symmetries"], key=lambda r: r["id"]):
        perm = tuple(index.get(vec(g["next"], x=x)) for x in M)
        if None in perm or set(perm) != set(range(len(M))) or {perm[i] for i in C} != legal:
            symmetry_errors.append({"id": g["id"], "reason": "not_a_legal_permutation"})
        else:
            generators.append(perm)
    group = group_closure(len(M), generators)
    descended = {}
    for ident in sorted(views):
        pi = projections[ident]
        descended[ident] = []
        for p in group:
            mapping, failure = {}, None
            for i in range(len(M)):
                if pi[i] in mapping and mapping[pi[i]] != pi[p[i]]:
                    failure = i
                    break
                mapping[pi[i]] = pi[p[i]]
            if failure is not None:
                symmetry_errors.append({"view": ident, "permutation": p, "reason": "view_action_does_not_descend", "state": failure})
            else:
                descended[ident].append((p, mapping))
    equivariance_failures = []
    for e in coupled_specs:
        pi = projections[e["view"]]
        targets = sorted({pi[i] for i in C})
        put_results = {(i, t): selected_repair(vec(e["lift"], x=M[i], t=t))
                       for i in C for t in targets}
        for p, mapping in descended[e["view"]]:
            for i in C:
                for t in targets:
                    initial = put_results[(i, t)]
                    left = None if initial is None else p[initial]
                    right = put_results[(p[i], mapping[t])]
                    if left is None or right is None or left != right:
                        equivariance_failures.append({"edit": e["id"], "permutation": p,
                                                      "state": i, "target": t,
                                                      "left": left, "right": right})
    edit_by_id = {e["id"]: e for e in coupled_specs}
    for r in edits:
        e = edit_by_id[r["id"]]
        i, t, lifts = r["state"], r["target"], r["legal_lifts"]
        acting = descended[e["view"]]
        pi = projections[e["view"]]
        H = [p for p, mapping in acting if p[i] == i and t in mapping and mapping[t] == t]
        action_available = t in set(pi)
        orbit_failures, transported_requirements = [], []
        if action_available:
            for p, mapping in acting:
                anchor = vec(e["anchors"], x=M[p[i]])
                required = [j for j in C if pi[j] == mapping[t] and vec(e["anchors"], x=M[j]) == anchor]
                transported = sorted(p[j] for j in lifts)
                transported_requirements.append((p, set(required)))
                if transported != required:
                    orbit_failures.append({"permutation": p, "state": p[i], "target": mapping[t],
                                           "transported": transported, "required": required})
        invariant = action_available and not orbit_failures
        fixed = [j for j in lifts if all(p[j] == j for p in H)] if action_available else []
        admissible_fixed = [j for j in fixed if all(p[j] in required for p, required in transported_requirements)]
        r.update({"stabilizer": H, "relation_equivariant": invariant, "fixed_lifts": fixed,
                  "group_scope": "view_descending_subgroup", "orbit_failures": orbit_failures,
                  "orbit_admissible_fixed_lifts": admissible_fixed,
                  "selector_exists": bool(admissible_fixed) if action_available else None,
                  "ambiguous": len(lifts) > 1, "selector_obstruction": action_available and not admissible_fixed})
    sync_sound = (not symmetry_errors and not lens_failures and not illegal_moves and not equivariance_failures
                  and all(v["status"] == "pass" for v in view_reports)
                  and all(r["result"] is not None and r["raw_projects"] and r["put_get"] and r["anchor_ok"]
                          and r["relation_equivariant"] and r["selector_exists"] for r in edits)
                  and (c["repair"] is None or repair["retraction"]))
    coupling = {"views": view_reports, "edits": edits, "lens_failures": lens_failures,
                "symmetry_errors": symmetry_errors, "group": group, "sync_sound": sync_sound,
                "equivariance_failures": equivariance_failures}

    different = [(i, j) for i, j in itertools.combinations(C, 2) if task[i] != task[j]]
    task_sep = minimum_record([(norm_inf(geometry[i], geometry[j]), [i, j]) for i, j in different], None if not C else "inf")
    task_radius = {"value": task_sep["value"] / 2 if isinstance(task_sep["value"], Fraction) else task_sep["value"], "witness": task_sep["witness"]}
    state_sep = minimum_record([(norm_inf(geometry[i], geometry[j]), [i, j]) for i, j in itertools.combinations(C, 2)], None if not C else "inf")
    h = rational(c["grid"])
    snapped, boundary = {}, []
    for i in C:
        out = []
        for k, x in enumerate(geometry[i]):
            shifted = x/h + Fraction(1, 2)
            q = shifted.numerator // shifted.denominator
            out.append(h*q)
            margin = min(x-(q-Fraction(1, 2))*h, (q+Fraction(1, 2))*h-x)
            boundary.append((margin, {"state": i, "coordinate": k, "snap": h*q}))
        snapped[i] = tuple(out)
    grid_margin = minimum_record(boundary, None)
    drag = minimum_record([(norm_inf(M[i], M[j]), [i, j]) for i in C for j in range(len(M)) if j not in legal], None if not C else "inf")
    vor_values = []
    if repair["total"]:
        for i, j in enumerate(repair["targets"]):
            for k in C:
                if k == j:
                    continue
                denom = 2*sum((abs(a-b) for a, b in zip(M[k], M[j])), Fraction(0))
                val = (square_distance(M[i], M[k])-square_distance(M[i], M[j]))/denom
                vor_values.append((val, {"state": i, "selected": j, "competitor": k}))
        voronoi = minimum_record(vor_values)
    else:
        voronoi = {"value": None, "witness": None}
    low, high = (rational(q) for q in c["viewport"])
    viewport_bad = [i for i in C if any(x < low or x > high for x in geometry[i])]
    conditioning = {"dimension": len(c["geometry"]), "task_separation": task_sep, "task_radius": task_radius,
                    "state_separation": state_sep, "grid_margin": grid_margin, "drag_clearance": drag,
                    "voronoi_margin": voronoi, "viewport_bad": viewport_bad,
                    "snapped": [{"state": i, "value": snapped[i]} for i in C]}
    outputs = [("observation", observation), ("grid", snapped)]
    outputs += [(r["id"], {i: vec(r["observation"], x=M[i]) for i in C}) for r in sorted(c["modalities"], key=lambda r: r["id"])]
    modalities = []
    for ident, output in outputs:
        bad = [[i, j] for i, j in different if output[i] == output[j]]
        modalities.append({"id": ident, "adequate": bool(C) and not bad, "bad_pairs": bad})
    capabilities = [[s, a] for s in fibers for a in all_commands if fibers[s] and all(transition[a][i][0] == "ok" for i in fibers[s])]
    unwarranted, incidental = [], []
    for r in cues:
        bad_states = set(r["warrant_bad"])
        for i, j in r["meaning_not_semantic"]:
            bad_states.update((i, j))
        unwarranted.extend([[sem[i], r["id"]] for i in sorted(bad_states)])
        incidental.extend([[sem[v["state"]], r["id"]] for v in r["classification"] if v["class"] == "Incidental"])
    def unique_sort(values):
        return [json.loads(s) for s in sorted({canonical(encode(x)) for x in values})]
    quality = {"absorbed": tiers["A"], "local_supported": sorted(tiers["A"]+tiers["L"]),
               "supported": sorted(tiers["A"]+tiers["L"]+tiers["E"]), "table_free": laws["table_free"],
               "sync_sound": sync_sound, "exact_coverage": coverage["exact"], "capabilities": capabilities,
               "dimension": len(c["geometry"]), "adequate_modalities": sorted(r["id"] for r in modalities if r["adequate"]),
               "unwarranted": unique_sort(unwarranted), "incidental": unique_sort(incidental), "viewport_ok": not viewport_bad,
               "cue_access_sound": all(r["observable"] for r in cues)}
    for level in parts:
        quality["epistemic_"+level] = distinguished[level]
    for k in ("task_radius", "grid_margin", "drag_clearance", "voronoi_margin"):
        quality[k] = conditioning[k]["value"]
    return encode({"id": c["id"], "states": {"ambient": M, "legal": C}, "coverage": coverage, "laws": laws,
                   "repair": repair, "epistemic": epistemic, "cues": cues, "coupling": coupling,
                   "conditioning": conditioning, "modalities": modalities, "quality": quality})


def compare(left, right, la, ra):
    reasons = []
    for k in ("contract", "viewport", "grid"):
        if left[k] != right[k]:
            reasons.append("different_"+k)
    if sorted(left["universe"], key=canonical) != sorted(right["universe"], key=canonical):
        reasons.append("different_universe")
    for k in ("laws", "cues", "modalities", "views", "coupled", "gestures"):
        if sorted(r["id"] for r in left[k]) != sorted(r["id"] for r in right[k]):
            reasons.append("different_"+k+"_ids")
    if not la["coverage"]["sound"] or not ra["coverage"]["sound"]:
        reasons.append("invalid_or_incomplete_task_reading")
    if reasons:
        return {"left": left["id"], "right": right["id"], "verdict": "unavailable", "reasons": reasons, "coordinates": []}
    larger_sets = {"absorbed", "local_supported", "supported", "capabilities", "adequate_modalities", "epistemic_E0", "epistemic_E1", "epistemic_E2", "epistemic_E3"}
    smaller_sets = {"unwarranted", "incidental"}
    booleans = {"table_free", "sync_sound", "exact_coverage", "viewport_ok", "cue_access_sound"}
    numerical = {"task_radius", "grid_margin", "drag_clearance", "voronoi_margin"}
    coords = []
    for k in sorted(la["quality"]):
        a, b = la["quality"][k], ra["quality"][k]
        if k in larger_sets | smaller_sets:
            aa, bb = {canonical(x) for x in a}, {canonical(x) for x in b}
            if aa == bb:
                order = "equal"
            elif aa >= bb:
                order = "better" if k in larger_sets else "worse"
            elif aa <= bb:
                order = "worse" if k in larger_sets else "better"
            else:
                order = "incomparable"
        elif k in booleans or k == "dimension":
            if a == b:
                order = "equal"
            else:
                better = a > b if k in booleans else a < b
                order = "better" if better else "worse"
        elif k in numerical:
            if a == b:
                order = "equal"
            elif a is None or b is None:
                order = "incomparable"
            elif a == "inf":
                order = "better"
            elif b == "inf":
                order = "worse"
            else:
                order = "better" if rational(a) > rational(b) else "worse"
        else:
            raise Invalid("unknown quality coordinate")
        coords.append({"name": k, "left": a, "right": b, "order": order})
    advantages = [r["name"] for r in coords if r["order"] == "better"]
    disadvantages = [r["name"] for r in coords if r["order"] == "worse"]
    incomparables = [r["name"] for r in coords if r["order"] == "incomparable"]
    if not advantages and not disadvantages and not incomparables:
        verdict = "equivalent"
    elif advantages and not disadvantages and not incomparables:
        verdict = "left_dominates"
    elif disadvantages and not advantages and not incomparables:
        verdict = "right_dominates"
    else:
        verdict = "incomparable"
    return {"left": left["id"], "right": right["id"], "verdict": verdict, "reasons": [], "coordinates": coords,
            "left_advantages": advantages, "right_advantages": disadvantages, "incomparable_coordinates": incomparables}


def audit_document(document):
    require(type(document) is dict, "input must be a JSON object")
    if document.get("schema") == "q100.candidate/1":
        candidates, comparisons = [document], []
    else:
        keys(document, "schema candidates comparisons", "bundle")
        require(document["schema"] == "q100.bundle/1", "unsupported bundle schema")
        candidates, comparisons = document["candidates"], document["comparisons"]
        require(type(candidates) is list and candidates and type(comparisons) is list, "invalid bundle lists")
    ids = set()
    for c in candidates:
        validate(c)
        require(c["id"] not in ids, "duplicate candidate ID")
        ids.add(c["id"])
    for pair in comparisons:
        require(type(pair) is list and len(pair) == 2 and all(type(x) is str and x in ids for x in pair) and pair[0] != pair[1], "invalid comparison pair")
    ordered = sorted(candidates, key=lambda r: r["id"])
    reports = [analyse(c) for c in ordered]
    sources = {c["id"]: c for c in ordered}
    outputs = {r["id"]: r for r in reports}
    comparisons_out = [compare(sources[a], sources[b], outputs[a], outputs[b]) for a, b in comparisons]
    return {"schema": "q100.audit/1", "input_sha256": hashlib.sha256(canonical(document).encode("utf-8")).hexdigest(),
            "audits": reports, "comparisons": comparisons_out}


def self_test():
    nodes = [0, 1, 2, 3]
    transition = {'a': {0: ('ok', 1), 1: ('ok', 3), 2: ('ok', 3), 3: ('ok', 0)},
                  'b': {0: ('ok', 2), 1: ('refused', 1), 2: ('refused', 2), 3: ('refused', 3)}}
    paths = all_reach_paths(nodes, ['a', 'b'], transition)
    require(paths[0][3] == ['a', 'a'] and paths[0][0] == [], 'shortest path self-test')
    observation = {0: (Fraction(0),), 1: (Fraction(0),)}
    status_transition = {'a': {0: ('ok', 0), 1: ('refused', 1)}}
    classes, words = trace_analysis([0, 1], ['a'], status_transition, observation)
    require(classes == [[0], [1]] and words[(0, 1)] == ['a'], 'status trace self-test')
    require(canonical({'index': True}) != canonical({'index': 1}), 'type-sensitive comparison self-test')
    require(rational('-1/2') == Fraction(-1, 2), 'rational self-test')
    try:
        rational('2/2')
    except Invalid:
        pass
    else:
        raise Invalid('noncanonical rational self-test')
    sys.stdout.write('{"status":"self_test_passed"}\n')


def main():
    if len(sys.argv) == 2 and sys.argv[1] == '--self-test':
        self_test()
        return
    require(len(sys.argv) == 3, 'usage: python3 -I -O checker.py INPUT REPORT')
    document = read_json(sys.argv[1])
    supplied = read_json(sys.argv[2])
    expected = audit_document(document)
    require(canonical(supplied) == canonical(expected), 'report differs from exact recomputation')
    sys.stdout.write(json.dumps({'status': 'accepted', 'input_sha256': expected['input_sha256']}, sort_keys=True) + '\n')


if __name__ == '__main__':
    try:
        main()
    except (Invalid, ValueError, KeyError, IndexError, TypeError, OSError, RecursionError) as exc:
        sys.stderr.write(json.dumps({'status': 'rejected', 'reason': str(exc)}, sort_keys=True) + '\n')
        sys.exit(1)
