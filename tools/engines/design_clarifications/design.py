"""Derive and check clarification policies for readbacks of native programs."""
import argparse
from html import escape
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from solver import Model, Grammar, PolicySolver, compile_native, joint_partition


def require(test, message):
    if not test:
        raise ValueError(message)


def names(items):
    return (isinstance(items, list) and all(isinstance(x, str) and x for x in items)
            and len(items) == len(set(items)))


def parse(raw):
    require(raw["brief"] == "nonconstant_success", "Specify the brief nonconstant_success.")
    states, selected = raw["states"], raw["selected"]
    require(names(states) and names(selected) and set(selected) <= set(states),
            "Give distinct native names and a subset of selected names.")
    index = {x: i for i, x in enumerate(states)}
    actions = []
    for a, table in sorted(raw["actions"].items()):
        require(a and set(table) == set(states), "Every action needs an entry at each state.")
        actions.append((a, tuple(None if table[x] is None else index[table[x]] for x in states)))
    data = raw["grammar"]
    count = data["states"]
    require(type(count) is int and count > 0, "Give a positive number of grammar states.")
    initial, accepting = data["initial"], data["accepting"]
    transitions = data["transitions"]
    require(isinstance(accepting, list) and set(transitions) == set(raw["actions"]),
            "The grammar must cover the native alphabet.")
    def valid(q):
        return type(q) is int and 0 <= q < count
    require(valid(initial) and all(valid(q) for q in accepting), "Invalid grammar state.")
    require(all(isinstance(t, list) and len(t) == count and all(valid(q) for q in t)
                for t in transitions.values()), "Invalid grammar transition.")
    pairs = None
    if "comparisons" in raw:
        require(isinstance(raw["comparisons"], list), "comparisons must list named state pairs.")
        local = {x: i for i, x in enumerate(selected)}
        pairs = []
        for pair in raw["comparisons"]:
            require(isinstance(pair, list) and len(pair) == 2, "Each comparison takes two states.")
            pairs.append(tuple(sorted(local[x] for x in pair)))
        pairs = tuple(sorted(set(pairs)))
    return (Model(tuple(states), tuple(index[x] for x in selected), tuple(actions)),
            Grammar(count, initial, frozenset(accepting), tuple((a, tuple(t)) for a, t in sorted(transitions.items()))),
            pairs)


def build(raw, bits):
    model, grammar, pairs = parse(raw)
    readings, closure = compile_native(model, grammar)
    masks = tuple(r.mask for r in readings)
    report = {"selected": raw["selected"], "bits": bits,
              "closure": [[q, extent, list(word)] for (q, extent), word in sorted(closure.items())],
              "readings": [{"word": list(r.word), "mask": r.mask} for r in readings]}
    if readings:
        report["policy"] = PolicySolver(len(model.selected), masks, bits, pairs).tree()
    else:
        report["policy"] = {"kind": "inconsistent_brief"}
    return report


def check(raw, bits, report):
    """Check closure by forward native replay; visit both replies and all promised decoders."""
    model, grammar, pairs = parse(raw)
    require(type(bits) is int and bits >= 0 and report["bits"] == bits, "Storage contract differs.")
    require(report["selected"] == raw["selected"], "Different selected state order.")
    rows = report["closure"]
    known = {(q, mask) for q, mask, _ in rows}
    full = 2 ** len(model.states) - 1
    for q, mask, word in rows:
        require(type(q) is int and 0 <= q < grammar.states and grammar.accepts(word, q),
                "Word is outside this grammar state.")
        actual = sum(1 << x for x in range(len(model.states)) if model.execute(x, word) is not None)
        require(mask == actual, "Wrong completion domain.")
    require(all((q, full) in known for q in grammar.accepting), "Missing empty-word seeds.")
    for action, steps in grammar.transitions:
        table = dict(model.actions)[action]
        for src, dst in enumerate(steps):
            for q, mask in known:
                if q == dst:
                    prior = sum(1 << x for x, y in enumerate(table) if y is not None and (mask >> y) & 1)
                    require((src, prior) in known, "Missing reachable program domain.")
    n = len(model.selected)
    possible = {sum(((mask >> x) & 1) << i for i, x in enumerate(model.selected))
                for q, mask in known if q == grammar.initial} - {0, 2**n-1}
    readings = report["readings"]
    masks = tuple(r["mask"] for r in readings)
    require(len(masks) == len(possible) and set(masks) == possible, "Derived reading family differs.")
    for r in readings:
        word = r["word"]
        require(grammar.accepts(word), "Unlicensed representative program.")
        actual = sum(1 << i for i,x in enumerate(model.selected) if model.execute(x, word) is not None)
        require(r["mask"] == actual, "Reading disagrees with native program.")
    if not masks:
        require(report["policy"] == {"kind": "inconsistent_brief"}, "No nonconstant reading exists.")
        return
    solver = PolicySolver(n, masks, bits, pairs)
    capacity = solver.capacity
    def visit(node, survivors):
        optimum = solver.depth(survivors)
        if node["kind"] == "design":
            require(optimum == 0 and list(survivors) == node["surviving"], "A required use was lost.")
            design = node["design"]
            blocks = design["blocks"]
            codes = design["encoding"]
            require(0 < len(blocks) == design["symbols"] <= capacity and len(codes) == n,
                    "Wrong message count.")
            require(sorted(x for block in blocks for x in block) == list(range(n)) and
                    all(block and all(codes[x] == c for x in block) for c, block in enumerate(blocks)),
                    "Code classes disagree with the encoding.")
            require(design["bits"] == (len(blocks) - 1).bit_length(), "Wrong size of encoding.")
            for h in survivors:
                decoder = design["decoders"][str(h)]
                require(len(decoder) == len(blocks) and
                        all(decoder[codes[x]] == ((masks[h] >> x) & 1) for x in range(n)),
                        "A named use reads back incorrectly.")
        elif node["kind"] == "obstruction":
            classes = node["indistinguishable"]
            require(classes and len(classes) == len(node["class_counts"]), "Missing obstruction family.")
            for cls, count in zip(classes, node["class_counts"]):
                require(cls and set(cls) <= set(survivors), "Impossible dialogue witness.")
                require(all(len({answer[h] for h in cls}) == 1 for answer in solver.answers),
                        "An allowed comparison distinguishes the claimed witnesses.")
                require(count == len(joint_partition(n, masks, tuple(cls))) and count > capacity,
                        "Claimed witnesses have a common design.")
        else:
            require(node["kind"] == "question" and 0 < optimum == node["depth"], "Wrong question depth.")
            pair = tuple(node["pair"])
            require(pair in solver.pairs, "Inaccessible comparison.")
            answers = solver.answers[solver.pairs.index(pair)]
            children = [tuple(h for h in survivors if answers[h] == reply) for reply in (0, 1)]
            require(all(children) and 1 + max(solver.depth(c) for c in children) == optimum,
                    "Question fails its cost claim.")
            require(len(node["native_witnesses"]) == 2 and
                    all(h in c for h, c in zip(node["native_witnesses"], children)), "Wrong reply witnesses.")
            for child, key in zip(children, ("no", "yes")):
                visit(node[key], child)
    visit(report["policy"], tuple(range(len(masks))))


def figure(report):
    states = report["selected"]
    words = [" ".join(row["word"]) or "empty word" for row in report["readings"]]
    def word(h):
        return escape(words[h])
    def draw(node):
        if node["kind"] == "inconsistent_brief":
            return '<p>No permitted program has a nonconstant completion reading on these states.</p>'
        if node["kind"] == "obstruction":
            items = []
            for cls, count in zip(node["indistinguishable"], node["class_counts"]):
                items.append(f'<li>{", ".join(word(h) for h in cls)} agree on every permitted reply. '
                             f'A common encoding needs {count} distinct messages.</li>')
            return '<h3>Clarification cannot guarantee an adequate view</h3><ul>'+''.join(items)+'</ul>'
        if node["kind"] == "design":
            d = node["design"]
            rows = []
            for code, block in enumerate(d["blocks"]):
                allowed = [word(h) for h in node["surviving"] if d["decoders"][str(h)][code]]
                rows.append(f'<tr><td>{code}</td><td>{", ".join(escape(states[x]) for x in block)}</td>'
                            f'<td>{", ".join(allowed) or "none"}</td></tr>')
            return (f'<h3>Store one of {d["symbols"]} messages</h3><p>Remaining possible uses: '
                    +', '.join(word(h) for h in node["surviving"])+'.</p><table><tr><th>Message</th>'
                    '<th>Native states</th><th>Remaining programs that succeed</th></tr>'+''.join(rows)+'</table>')
        a,b=(escape(states[i]) for i in node["pair"])
        inputs= '<p>For example, '+word(node["native_witnesses"][0])+' gives No and '+word(node["native_witnesses"][1])+' gives Yes.</p>'
        children=''.join('<details><summary>'+label+'</summary>'+draw(node[key])+'</details>' for key,label in
                         [('no','No, they can agree'),('yes','Yes, they must differ')])
        return f'<h3>Must the wanted reading distinguish {a} and {b}?</h3><p>At most {node["depth"]} more questions.</p>'+inputs+children
    return ('<!doctype html><meta charset="utf-8"><title>Clarify a program reading</title>'
            '<style>body{font:1rem/1.5 system-ui;max-width:60rem;margin:2rem auto;padding:0 1rem} '
            'table{border-collapse:collapse}td,th{border:1px solid #999;padding:.4rem}details{padding:.4rem 1rem}'
            'summary{cursor:pointer}</style><h1>Clarify a program reading</h1>'
            f'<p>{report["bits"]} retained bits per selected state. The intended program is named at readback.</p>'
            +draw(report["policy"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    for name in ("build", "check"):
        part = sub.add_parser(name)
        part.add_argument("source", type=Path)
        part.add_argument("--bits", type=int, required=True)
        if name == "build":
            part.add_argument("--out", type=Path, required=True)
        else:
            part.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        require(args.bits >= 0, "Give a nonnegative retained-bit budget.")
        raw = json.loads(args.source.read_text())
        if args.mode == "build":
            report = build(raw, args.bits)
            check(raw, args.bits, report)
            html = figure(report)
            require(not args.out.exists(), "Choose a fresh output directory.")
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=args.out.parent) as tmp:
                stage = Path(tmp) / "design"
                stage.mkdir()
                (stage / "policy.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n")
                (stage / "dialogue.html").write_text(html)
                stage.rename(args.out)
            print(f"Open {args.out / 'dialogue.html'}")
        else:
            report = json.loads((args.directory / "policy.json").read_text())
            check(raw, args.bits, report)
            print("Checked the program domains, replies and feasible readbacks.")
    except (ValueError, OSError, KeyError, IndexError, TypeError, AttributeError) as e:
        parser.exit(2, f"Invalid input or policy: {e}\n")


if __name__ == "__main__":
    main()
