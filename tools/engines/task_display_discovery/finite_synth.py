#!/usr/bin/env python3
"""Complete bounded synthesis for faithful finite tasks in binary cells.

Usage: python3 finite_synth.py SPEC.json CERT.json
Finite-state feasibility in the counted binary-cell model. Time and certificate
size grow rapidly with memory. An unfinished search gives no verdict.
"""
import itertools
import json
import sys

from finite_check import validate_spec


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def interpretations(n, size):
    """All partial decoders; -1 denotes an unused physical configuration."""
    required = set(range(n))
    for dec in itertools.product(range(-1, n), repeat=size):
        if required.issubset(dec):
            yield dec


def initial_pairs(dec):
    return tuple((s, c) for c, s in enumerate(dec) if s >= 0)


def command_limits(spec, kind):
    """Remove provably unnecessary reads/writes, not arbitrary search depth.

    A read-only query need never inspect a cell twice. For an update there
    are initially at most C=2**m possible (old state, current memory) pairs.
    Writes do not increase their number; every informative read strictly
    decreases it on either branch. Delete noninformative reads, leaving at
    most C-1 reads. Between reads, consecutive constant writes can be replaced
    by the last write to each cell, using at most m writes per block. These
    transformations preserve the result and never increase either cost.
    Immutable controller code and temporary computation are free in this
    profile; no preservation of their sizes is claimed.
    """
    b = spec["budget"]
    m = b["bits"]
    if kind == "query":
        return min(b["query_reads"], m), 0
    reads = min(b["update_reads"], (1 << m) - 1)
    return reads, min(b["update_writes"], m * (reads + 1))


def make_solver(spec, dec, kind, name):
    m = spec["budget"]["bits"]
    table = spec["queries" if kind == "query" else "updates"][name]

    def leaf(pairs):
        if kind == "query":
            wanted = {canonical(table[s]): table[s] for s, _ in pairs}
            if len(wanted) <= 1:
                return ["return", next(iter(wanted.values()), table[0])]
        elif all(dec[c] == table[s] for s, c in pairs):
            return ["done"]
        return None

    def read_pairs(pairs, i, b):
        return tuple((s, c) for s, c in pairs if (c >> i) & 1 == b)

    def write_pairs(pairs, i, b):
        return tuple(sorted({(s, (c & ~(1 << i)) | (b << i)) for s, c in pairs}))

    cache = {}

    def actions(pairs, reads, writes):
        if reads:
            for i in range(m):
                left, right = read_pairs(pairs, i, 0), read_pairs(pairs, i, 1)
                # A known outcome provides no information; its continuation
                # can be used immediately with strictly more remaining reads.
                if left and right:
                    yield ("read", i), ((left, reads - 1, writes),
                                        (right, reads - 1, writes))
        if kind == "update" and writes:
            for i in range(m):
                for b in (0, 1):
                    # A write that changes no possible memory can be omitted.
                    if any(((c >> i) & 1) != b for _, c in pairs):
                        yield ("write", i, b), ((write_pairs(pairs, i, b), reads, writes - 1),)

    def solve(pairs, reads, writes):
        """Evaluate the finite AND/OR search with an explicit work stack."""
        root = (pairs, reads, writes)
        if root in cache:
            return cache[root]
        frames = []

        def enter(key):
            end = leaf(key[0])
            if end is not None:
                cache[key] = end
            else:
                frames.append({"key": key, "actions": iter(actions(*key)),
                               "pending": None, "children": []})

        enter(root)
        while frames:
            frame = frames[-1]
            key = frame["key"]
            if frame["pending"] is None:
                try:
                    frame["pending"] = next(frame["actions"])
                    frame["children"] = []
                except StopIteration:
                    cache[key] = None
                    frames.pop()
                    continue
            action, successors = frame["pending"]
            position = len(frame["children"])
            if position == len(successors):
                cache[key] = list(action) + frame["children"]
                frames.pop()
                continue
            child = successors[position]
            if child not in cache:
                enter(child)
            elif cache[child] is None:
                frame["pending"] = None
            else:
                frame["children"].append(cache[child])
        return cache[root]

    def refutation(pairs, reads, writes):
        nodes = []
        ids = {}
        pending = []

        def reserve(ps, r, w):
            key = (ps, r, w)
            if key in ids:
                return ids[key]
            if solve(ps, r, w) is not None:
                raise RuntimeError("attempt to refute a winning state")
            ident = len(nodes)
            ids[key] = ident
            node = {"pairs": [list(p) for p in ps], "reads": r, "writes": w, "actions": []}
            nodes.append(node)
            pending.append(key)
            return ident

        root = reserve(pairs, reads, writes)
        while pending:
            ps, r, w = pending.pop()
            node = nodes[ids[(ps, r, w)]]
            if r:
                for i in range(m):
                    for b in (0, 1):
                        child = read_pairs(ps, i, b)
                        if solve(child, r - 1, w) is None:
                            node["actions"].append(["read", i, b, reserve(child, r - 1, w)])
                            break
                    else:
                        raise RuntimeError("missing losing read branch")
            if kind == "update" and w:
                for i in range(m):
                    for b in (0, 1):
                        child = write_pairs(ps, i, b)
                        node["actions"].append(["write", i, b, reserve(child, r, w - 1)])
        return {"root": root, "nodes": nodes}

    return solve, refutation


def synthesize(spec):
    n = validate_spec(spec)
    budget = spec["budget"]
    size = 1 << budget["bits"]
    base = {"schema": "finite-cell-display/1", "source": json.loads(canonical(spec))}
    if n > size:
        return dict(base, status="infeasible", obstruction="capacity", states=n, configurations=size)
    refuted = []
    commands = [("query", name) for name in sorted(spec["queries"])]
    commands += [("update", name) for name in sorted(spec["updates"])]
    for dec in interpretations(n, size):
        programs = {"query": {}, "update": {}}
        pairs = initial_pairs(dec)
        for kind, name in commands:
            r, w = command_limits(spec, kind)
            solve, refute = make_solver(spec, dec, kind, name)
            tree = solve(pairs, r, w)
            if tree is None:
                refuted.append({"decoder": list(dec), "kind": kind, "name": name,
                                "proof": refute(pairs, r, w)})
                break
            programs[kind][name] = tree
        else:
            return dict(base, status="feasible", decoder=list(dec),
                        loader=[dec.index(s) for s in range(n)], programs=programs)
    return dict(base, status="infeasible", obstruction="all_interpretations",
                refutations=refuted)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: finite_synth.py SPEC.json CERT.json")
    from display_json import read, write
    try:
        result = synthesize(read(sys.argv[1]))
        write(sys.argv[2], result)
    except (ValueError, OSError) as error:
        raise SystemExit(str(error)) from error
    print(json.dumps({"status": result["status"]}))


if __name__ == "__main__":
    main()
