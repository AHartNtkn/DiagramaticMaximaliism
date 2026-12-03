"""Check semantics and optimal cost against the source order and workload."""
import argparse
from collections import Counter
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(spec, cert):
    states = set(spec["states"])
    require(states and len(states) == len(spec["states"]), "invalid states")
    require(spec["initial"] in states and cert["initial"] == spec["initial"], "initial state mismatch")
    leq = {tuple(edge) for edge in spec["leq"]}
    require(all(a in states and b in states for a, b in leq), "unknown endpoint")
    require(all((a, a) in leq for a in states), "order is not reflexive")
    strict = {(a, b) for a, b in leq if a != b}
    require(all((b, a) not in strict for a, b in strict), "order is not antisymmetric")
    lowers = {b: {a for a in states if (a, b) in strict} for b in states}
    require(all(lowers[a] <= lowers[b] for a, b in strict), "order is not transitive")
    covers = {(a, b) for a, b in strict if not any((a, c) in strict for c in lowers[b])}
    events = {b for b in states if sum(y == b for _, y in covers) == 1}
    require(len(cert["join_irreducibles"]) == len(events) and set(cert["join_irreducibles"]) == events,
            "wrong event set")
    codes = {s: frozenset(e for e in events if (e, s) in leq) for s in states}
    require(set(cert["ideals"]) == states and all(set(cert["ideals"][s]) == codes[s] for s in states),
            "wrong occupied cells")
    image = set(codes.values())
    require(frozenset() in image and all((codes[a] <= codes[b]) == ((a, b) in leq)
            and (codes[a] | codes[b]) in image for a in states for b in states),
            "state codes do not give the distributive ideal lattice")
    require({tuple(edge) for edge in cert["J_order"]} == {(a, b) for a, b in leq if a in events and b in events},
            "displayed event order differs")
    chains = cert["chains"]
    flat = [e for chain in chains for e in chain]
    require(set(flat) == events and len(flat) == len(events) and all(chains), "chains must partition events")
    location = {e: (i, k) for i, chain in enumerate(chains) for k, e in enumerate(chain)}
    links = {(a, b) for chain in chains for a, b in zip(chain, chain[1:])}
    require(links <= strict and links == {tuple(p) for p in cert["selected_links"]}, "incorrect chain ordering")
    adjacent = covers | {(b, a) for a, b in covers}
    allowed = {tuple(p) for p in spec.get("allowed", adjacent)}
    require(allowed <= adjacent, "edit outside covers")
    moves = {}
    for a, b in allowed:
        changed = codes[a] ^ codes[b]
        require(len(changed) == 1, "edit does not cross one cell")
        e, = changed
        i, k = location[e]
        height = sum(j in codes[a] for j in chains[i])
        direction = 1 if (a, b) in covers else -1
        require(k == (height if direction == 1 else height - 1), "changed cell is not at frontier")
        moves[a, i, direction] = (b, e)
    displayed = {(r["state"], r["chain"], r["direction"]): (r["next"], r["crossed_j"])
                 for r in cert["transitions"]}
    require(len(displayed) == len(cert["transitions"]) and displayed == moves, "displayed actions differ")
    price = spec.get("frontier_price", 1)
    require(type(price) is int and price > 0, "invalid boundary price")
    savings = Counter()
    ticks = starts = 0
    for trace in spec.get("traces", []):
        require(all(a in states for a in trace), "unknown workload state")
        previous = None
        sign = None
        for a, b in zip(trace, trace[1:]):
            require((a, b) in allowed, "illegal workload tick")
            up = (a, b) in covers
            require(sign in (None, up), "workload changes direction")
            e, = codes[a] ^ codes[b]
            ticks += 1
            starts += previous is None or location[previous][0] != location[e][0]
            if previous is not None:
                savings[(previous, e) if up else (e, previous)] += 1
            sign, previous = up, e
    objective = price * len(chains) + starts
    require(cert["costs"] == dict(tracks=len(chains), gestures=starts, ticks=ticks,
                                  frontier_price=price, objective=objective), "incorrect workload cost")
    # Any matching extends to a complete assignment. These dual inequalities
    # bound the complete assignment's weight, hence that of each matching.
    u, v = cert["optimality"]["row"], cert["optimality"]["column"]
    require(set(u) == set(v) == events and all(type(x) is int for x in (*u.values(), *v.values())),
            "missing integer assignment potentials")
    candidates = {(r["lower"], r["upper"]): (r["workload_savings"], r["benefit"])
                  for r in cert["link_candidates"]}
    expected = {}
    for a in events:
        for b in events:
            weight = 0
            if (a, b) in strict:
                weight = price + savings[a, b]
                expected[a, b] = (savings[a, b], weight)
            require(u[a] + v[b] >= weight, "assignment bound fails")
    require(candidates == expected, "incorrect link costs")
    require(sum(u.values()) + sum(v.values()) == price * len(events) + ticks - objective,
            "layout does not attain the optimum bound")
    if "replay" in cert:
        record = cert["replay"]
        path = [spec["initial"]]
        for gesture in record["gestures"]:
            chain, steps = gesture["chain"], gesture["requested"]
            require(type(chain) is int and 0 <= chain < len(chains) and type(steps) is int, "invalid gesture")
            direction = 1 if steps > 0 else -1
            completed = 0
            for _ in range(abs(steps)):
                move = moves.get((path[-1], chain, direction))
                if move is None:
                    break
                path.append(move[0])
                completed += direction
            require(gesture["completed"] == completed and gesture["blocked"] == (steps != completed),
                    "incorrect clamping")
        require(record["states"] == path and record["final"] == path[-1], "incorrect replayed states")
    return {"states": len(states), "events": len(events), "legal_ticks": len(allowed), "objective": objective}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path, help="producer's result")
    args = parser.parse_args()
    try:
        result = check(json.loads(args.input.read_text()), json.loads(args.output.read_text()))
    except (IndexError, TypeError, KeyError, ValueError, OSError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
