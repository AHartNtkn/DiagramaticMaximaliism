#!/usr/bin/env python3
"""Compile a finite state order and edit relation into prefix-frontier drawings."""
import argparse
import json
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse_relation(data, key, names):
    pairs = data[key]
    require(isinstance(pairs, list), f"{key} must be a list of pairs")
    result = set()
    for pair in pairs:
        require(isinstance(pair, list) and len(pair) == 2 and
                all(isinstance(s, str) and s in names for s in pair),
                f"invalid {key} pair {pair!r}")
        result.add(tuple(pair))
    return result


def original_order(spec):
    """Read the entire supplied relation, check transitivity, derive covers."""
    names = spec["states"]
    require(isinstance(names, list) and names and all(isinstance(s, str) for s in names),
            "states must be a nonempty list of strings")
    known = set(names)
    require(len(names) == len(known), "duplicate state identifiers")
    require(isinstance(spec["initial"], str) and spec["initial"] in known, "unknown initial state")
    order = parse_relation(spec, "leq", known)
    above = {s: set() for s in names}
    below = {s: set() for s in names}
    for a, b in order:
        above[a].add(b)
        below[b].add(a)
    for a in names:
        require(a in above[a], f"missing reflexive pair at {a!r}")
        require((above[a] & below[a]) == {a}, f"antisymmetry fails at {a!r}")
        require(all(above[b] <= above[a] for b in above[a]), f"transitivity fails at {a!r}")
    covers = {(a, b) for a, b in order if a != b and len(above[a] & below[b]) == 2}
    adjacent = covers | {(b, a) for a, b in covers}
    allowed = parse_relation(spec, "allowed", known) if "allowed" in spec else adjacent
    require(allowed <= adjacent, "an allowed edit is not a directed cover")
    return names, order, covers, allowed


def recover_ideals(names, order, covers):
    """Recognize the ideal lattice via its distinct lower-set codes and unions."""
    lower_count = Counter(b for a, b in covers)
    events = [s for s in names if lower_count[s] == 1]
    ideals = {s: frozenset(j for j in events if (j, s) in order) for s in names}
    inverse = {ideal: s for s, ideal in ideals.items()}
    require(len(inverse) == len(names) and frozenset() in inverse,
            "states have duplicate ideal codes or no empty code")
    for a in names:
        for b in names:
            require((ideals[a] <= ideals[b]) == ((a, b) in order),
                    "ideal codes do not reflect the supplied order")
            require((ideals[a] | ideals[b]) in inverse, "ideal codes are not closed under union")
    # For each event j its state code is the principal ideal of j. Arbitrary
    # finite ideals are their unions, so these checks also prove surjectivity.
    return events, ideals, inverse


def workload(spec, names, covers, allowed, ideals):
    traces = spec.get("traces", [])
    require(isinstance(traces, list), "traces must be a list")
    weights = Counter()
    ticks = 0
    for trace in traces:
        require(isinstance(trace, list) and all(isinstance(s, str) and s in ideals for s in trace),
                "a trace must be a list of known state identifiers")
        previous_event = None
        trace_sign = None
        for a, b in zip(trace, trace[1:]):
            require((a, b) in allowed, "workload contains a forbidden edit")
            sign = 1 if (a, b) in covers else -1
            require(trace_sign is None or sign == trace_sign, "workload trace changes direction")
            trace_sign = sign
            event, = ideals[a] ^ ideals[b]
            if previous_event is not None:
                pair = (previous_event, event) if sign == 1 else (event, previous_event)
                weights[pair] += 1
            previous_event = event
            ticks += 1
    return ticks, weights


def maximum_weight_links(events, benefits):
    """Primal-dual Hungarian assignment, with zero weight for unavailable links.

    Any matching extends to a full row/column assignment. Removing zero-weight
    entries from an optimum assignment leaves an optimum admissible matching.
    """
    n = len(events)
    if not n:
        return [], {"row": {}, "column": {}}
    weight_bound = max(benefits.values(), default=0)
    cost = [[weight_bound - benefits.get((a, b), 0) for b in events] for a in events]
    row_potential = [0] * (n + 1)
    col_potential = [0] * (n + 1)
    matched_row = [0] * (n + 1)
    predecessor = [0] * (n + 1)
    for row in range(1, n + 1):
        matched_row[0] = row
        col = 0
        slack = [None] * (n + 1)
        visited = [False] * (n + 1)
        while True:
            visited[col] = True
            active_row = matched_row[col]
            delta = None
            next_col = None
            for candidate in range(1, n + 1):
                if visited[candidate]:
                    continue
                reduced = (cost[active_row - 1][candidate - 1]
                           - row_potential[active_row] - col_potential[candidate])
                if slack[candidate] is None or reduced < slack[candidate]:
                    slack[candidate] = reduced
                    predecessor[candidate] = col
                if delta is None or slack[candidate] < delta:
                    delta = slack[candidate]
                    next_col = candidate
            for candidate in range(n + 1):
                if visited[candidate]:
                    row_potential[matched_row[candidate]] += delta
                    col_potential[candidate] -= delta
                else:
                    slack[candidate] -= delta
            col = next_col
            if matched_row[col] == 0:
                break
        while col != 0:
            previous = predecessor[col]
            matched_row[col] = matched_row[previous]
            col = previous
    # Certify optimality in integer arithmetic via the assignment dual.
    require(all(row_potential[r + 1] + col_potential[c + 1] <= cost[r][c]
                for r in range(n) for c in range(n)), "invalid assignment dual")
    links = []
    for c in range(1, n + 1):
        r = matched_row[c]
        require(row_potential[r] + col_potential[c] == cost[r - 1][c - 1],
                "assignment failed complementary slackness")
        edge = (events[r - 1], events[c - 1])
        if edge in benefits:
            links.append(edge)
    return links, {
        "row": {a: weight_bound - row_potential[r + 1] for r, a in enumerate(events)},
        "column": {b: -col_potential[c + 1] for c, b in enumerate(events)},
    }


def synthesise(spec):
    names, order, covers, allowed = original_order(spec)
    events, ideals, inverse = recover_ideals(names, order, covers)
    ticks, weights = workload(spec, names, covers, allowed, ideals)
    price = spec.get("frontier_price", 1)
    require(type(price) is int and price > 0, "frontier_price must be a positive integer")
    comparable = [(a, b) for a in events for b in events if a != b and (a, b) in order]
    benefits = {pair: price + weights[pair] for pair in comparable}
    links, optimality = maximum_weight_links(events, benefits)
    successor = dict(links)
    has_predecessor = {b for a, b in links}
    chains = []
    for start in events:
        if start not in has_predecessor:
            chain = [start]
            while chain[-1] in successor:
                chain.append(successor[chain[-1]])
            chains.append(chain)

    transitions = []
    for state in names:
        ideal = ideals[state]
        for i, chain in enumerate(chains):
            h = sum(j in ideal for j in chain)
            for sign, index in ((1, h), (-1, h - 1)):
                if not 0 <= index < len(chain):
                    continue
                event = chain[index]
                next_ideal = ideal ^ {event}
                if next_ideal in inverse and (state, inverse[next_ideal]) in allowed:
                    transitions.append(dict(state=state, chain=i, direction=sign,
                                            next=inverse[next_ideal], crossed_j=event))
    decoded = [(t["state"], t["next"]) for t in transitions]
    require(set(decoded) == allowed and len(decoded) == len(allowed),
            "frontier moves disagree with the original allowed relation")
    gestures = ticks - sum(weights[pair] for pair in links)
    return {
        "initial": spec["initial"],
        "join_irreducibles": events,
        "J_order": [[a, b] for a in events for b in events if (a, b) in order],
        "ideals": {s: [j for j in events if j in ideals[s]] for s in names},
        "chains": chains,
        "optimality": optimality,
        "selected_links": [list(p) for p in links],
        "link_candidates": [{"lower": a, "upper": b, "workload_savings": weights[a, b],
                             "benefit": benefits[a, b]} for a, b in comparable],
        "costs": {"tracks": len(chains), "gestures": gestures, "ticks": ticks,
                  "frontier_price": price, "objective": price * len(chains) + gestures},
        "transitions": transitions,
    }


synthesize = synthesise


def replay(synth, spec, start, gestures):
    """Each [zero-based chain index, signed tick count] stops at its first blocked tick."""
    names, order, covers, allowed = original_order(spec)
    require(start in names, "unknown replay start")
    by_move = {(t["state"], t["chain"], t["direction"]): t for t in synth["transitions"]}
    path, records = [start], []
    state = start
    for chain, steps in gestures:
        require(type(chain) is int and 0 <= chain < len(synth["chains"]), "unknown replay chain")
        require(type(steps) is int, "tick count must be an integer")
        sign = 1 if steps > 0 else -1
        completed = 0
        for unused in range(abs(steps)):
            move = by_move.get((state, chain, sign))
            if move is None:
                break
            target = move["next"]
            require((state, target) in allowed, "replay violates the original change predicate")
            state = target
            path.append(state)
            completed += sign
        records.append({"chain": chain, "requested": steps, "completed": completed,
                        "blocked": completed != steps})
    return {"states": path, "gestures": records, "final": state}


def xml_text(value):
    # XML 1.0 excludes some characters accepted by JSON.
    clean = "".join(ch if (ord(ch) in (9, 10, 13) or 32 <= ord(ch) <= 0xd7ff or
                           0xe000 <= ord(ch) <= 0xfffd or 0x10000 <= ord(ch) <= 0x10ffff)
                    else ascii(ch)[1:-1] for ch in value)
    return escape(clean)


def render_svg(synth, state):
    """Render the ideal, its cut on each chain, and cross-chain Hasse arrows."""
    chains = synth["chains"]
    ideal = set(synth["ideals"][state])
    all_labels = [state, *synth["join_irreducibles"]]
    cell_w = max(98, 12 + 10 * max(map(len, all_labels)))
    stride, unit, left, top = cell_w + 65, 42, 28, 94
    longest = max(map(len, chains), default=0)
    base = top + longest * unit
    width = max(430, left * 2 + len(chains) * stride)
    height = base + 72
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
             f'viewBox="0 0 {width} {height}" role="img">',
             '<title>Occupied ideal and its chain frontiers</title>',
             '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" '
             'markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
             'fill="#766784"/></marker></defs>',
             f'<rect width="{width}" height="{height}" fill="#fcfbf7"/>',
             f'<text x="{left}" y="32" font-family="sans-serif" font-size="20">State {xml_text(state)}</text>',
             f'<text x="{left}" y="56" font-family="sans-serif" font-size="13">'
             'Filled cells are present. Teal edges mark the current cuts.</text>']
    where = {event: (i, r) for i, chain in enumerate(chains) for r, event in enumerate(chain)}
    relation = set(map(tuple, synth["J_order"]))
    for a, b in synth["J_order"]:
        i, r = where[a]
        k, s = where[b]
        if i == k or any(j != a and j != b and (a, j) in relation and (j, b) in relation
                         for j in where):
            continue
        x1 = left + i * stride + (cell_w if i < k else 0)
        x2 = left + k * stride + (0 if i < k else cell_w)
        y1, y2 = base - (r + .5) * unit, base - (s + .5) * unit
        parts.append(f'<path d="M{x1},{y1} L{x2},{y2}" stroke="#766784" stroke-width="1.5" '
                     'marker-end="url(#arr)" fill="none"><title>'
                     f'{xml_text(a)} precedes {xml_text(b)}</title></path>')
    for i, chain in enumerate(chains):
        x = left + i * stride
        for r, event in enumerate(chain):
            y = base - (r + 1) * unit
            fill = "#baded5" if event in ideal else "#fff"
            parts.append(f'<rect x="{x}" y="{y}" width="{cell_w}" height="{unit}" fill="{fill}" '
                         'stroke="#667674"/>')
            parts.append(f'<text x="{x + cell_w/2}" y="{y + unit/2 + 4}" text-anchor="middle" '
                         f'font-family="monospace" font-size="13">{xml_text(event)}</text>')
        h = sum(j in ideal for j in chain)
        y = base - h * unit
        parts.append(f'<path d="M{x},{y} h{cell_w}" stroke="#006b68" stroke-width="5" '
                     f'stroke-linecap="round"><title>Chain {i}, cut {h}</title></path>')
        parts.append(f'<text x="{x + cell_w/2}" y="{base + 25}" text-anchor="middle" '
                     f'font-family="sans-serif" font-size="13">Chain {i}</text>')
    parts.append('</svg>')
    return "\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--svg", type=Path, help="draw the final (or initial) state")
    parser.add_argument("--gestures", type=json.loads, help="JSON list of [chain, signed ticks]")
    args = parser.parse_args()
    try:
        spec = json.loads(args.input.read_text(encoding="utf-8"))
        result = synthesise(spec)
        if args.gestures is not None:
            result["replay"] = replay(result, spec, spec["initial"], args.gestures)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        if args.svg:
            args.svg.write_text(render_svg(result, result.get("replay", {}).get("final", spec["initial"])), encoding="utf-8")
    except (KeyError, ValueError, TypeError, OSError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")


if __name__ == "__main__":
    main()
