"""Exact finite return channels when the original object may no longer be visible."""
from itertools import combinations
from html import escape


def minimum_coloring(graph):
    order = sorted(graph, key=lambda v: (-len(graph[v]), v))
    colors = {}

    def visit(i, used, limit):
        if i == len(order):
            return colors.copy()
        v = order[i]
        blocked = {colors[w] for w in graph[v] if w in colors}
        for color in range(min(used + 1, limit)):
            if color in blocked:
                continue
            colors[v] = color
            result = visit(i + 1, max(used, color + 1), limit)
            if result is not None:
                return result
            del colors[v]
        return None

    for limit in range(1, len(order) + 1):
        result = visit(0, 0, limit)
        if result is not None:
            return result


def solve(source):
    cases = source["cases"]
    fields = ("id", "at_save", "answer")
    if not cases or any(not all(isinstance(c.get(k), str) for k in fields)
                        or not isinstance(c.get("on_return"), list) or not c["on_return"]
                        or any(not isinstance(r, str) for r in c["on_return"]) for c in cases):
        raise ValueError("Each case needs named save and answer values and at least one possible return reply")
    if len({c["id"] for c in cases}) != len(cases):
        raise ValueError("Native case identifiers must be distinct")
    graph = {c["at_save"]: set() for c in cases}
    for a, b in combinations(cases, 2):
        common = set(a["on_return"]).intersection(b["on_return"])
        if a["answer"] == b["answer"] or not common:
            continue
        left, right = a["at_save"], b["at_save"]
        if left == right:
            return {"minimum_states": None, "obstruction": [a["id"], b["id"]],
                    "same_save": left, "same_reply": min(common)}
        graph[left].add(right)
        graph[right].add(left)
    colors = minimum_coloring(graph)
    decoder = {}
    for case in cases:
        color = colors[case["at_save"]]
        for reply in case["on_return"]:
            decoder[color, reply] = case["answer"]
    return {"minimum_states": max(colors.values()) + 1, "save": colors,
            "decoder": [{"saved": c, "reply": r, "answer": y} for (c, r), y in sorted(decoder.items())]}


def figure(result):
    rows = result.get("decoder", [])
    contents = ''.join(f'<tr><td>{r["saved"]}</td><td>{escape(r["reply"])}</td>'
                       f'<td>{escape(r["answer"])}</td></tr>' for r in rows)
    if not rows:
        pair = ' and '.join(escape(name) for name in result['obstruction'])
        return f'<meta charset="utf-8"><h1>Return cannot distinguish {pair}</h1><p>Both allow the same observation at save and the same reply on return.</p>'
    keys = ', '.join(f'{escape(name)} → {c}' for name, c in result["save"].items())
    return (f'<meta charset="utf-8"><h1>{result["minimum_states"]} stored values suffice</h1>'
            f'<p>At save time record the value for the observed label. {keys}.</p>'
            '<table><thead><tr><th>Stored value</th><th>Returned observation</th><th>Read back</th></tr></thead>'
            f'<tbody>{contents}</tbody></table>')
