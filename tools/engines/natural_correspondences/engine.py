"""Find and inspect label-natural correspondences or a specified retained partner fibre."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from constructors import (Bag, One, Pair, Support, Triple, Word, json_value, kernel_blocks,
                          recover_record, t_map)
from mathematical_checks import check_chart, check_generic_alignment
from shapes import (FiniteReader, Native, OrbitChart, finite_alignment, full_binary,
                    infer_binary_switches)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, mandatory, optional=()):
    require(isinstance(obj, dict) and set(mandatory) <= obj.keys() <= set(mandatory) | set(optional),
            f"Expected fields {sorted(mandatory)} with optional fields {sorted(optional)}")


def label(x):
    require(type(x) is str, "Each native label must be a string")
    return x


def natural(x):
    require(type(x) is int and x >= 0, "Expected a nonnegative integer")
    return x


def native(expr):
    require(isinstance(expr, dict), "Expected a constructor expression")
    kind = expr.get("kind")
    if kind == "iterate":
        fields(expr, ("kind", "height"), ("mode",))
        natural(expr["height"])
    elif kind in ("power", "blocks"):
        fields(expr, ("kind", "degree", "args"))
        natural(expr["degree"])
    elif kind == "multiset":
        fields(expr, ("kind", "degree", "palette"))
        natural(expr["degree"])
        for entry in expr["palette"]:
            fields(entry, ("color", "permutation"))
            label(entry["color"])
            for i in entry["permutation"]:
                natural(i)
    elif kind == "triple":
        fields(expr, ("kind", "args"), ("mode",))
    elif kind in ("product", "sum"):
        fields(expr, ("kind", "args"))
    else:
        require(kind == "atom", "Unknown constructor")
        fields(expr, ("kind",))
    if "mode" in expr:
        require(expr["mode"] in ("majority", "mixed", "reverse"), "Unknown triple law")
    for child in expr.get("args", ()):
        native(child)
    return Native.parse(expr)


def item(n, raw):
    if n.kind == "atom":
        return label(raw)
    if n.kind in ("power", "product", "sum"):
        require(isinstance(raw, list), "Expected a JSON array")
        if n.kind == "sum":
            require(len(raw) == 2 and type(raw[0]) is int and raw[0] in (0, 1), "Expected a tagged sum [0|1, value]")
            return (raw[0], item(n.args[raw[0]], raw[1]))
        components = (n.args[0],) * n.degree if n.kind == "power" else n.args
        require(len(raw) == len(components), "Wrong number of entries")
        return tuple(item(c, x) for c, x in zip(components, raw))
    if n.kind == "blocks":
        require(isinstance(raw, list), "Expected blocks [[positions, label], ...]")
        blocks = []
        for positions, val in raw:
            require(isinstance(positions, list) and len(set(positions)) == len(positions), "Invalid positions")
            blocks.append((frozenset(natural(i) for i in positions), item(n.args[0], val)))
        result = frozenset(blocks)
        require(len(result) == len(blocks), "Repeated block")
        recover_record(result, n.degree)
        return result
    if n.kind == "triple":
        k = raw.get("kind") if isinstance(raw, dict) else None
        inner = n.args[0]
        if k == "singleton":
            fields(raw, ("kind", "label"))
            return One(item(inner, raw["label"]))
        if k == "ordered_pair":
            fields(raw, ("kind", "first", "second"))
            return Pair(item(inner, raw["first"]), item(inner, raw["second"]))
        fields(raw, ("kind", "color", "labels"))
        require(k == "unordered_triple" and len(raw["labels"]) == 3, "Expected a native triple")
        return Triple(raw["color"], frozenset(item(inner, x) for x in raw["labels"]))
    k = raw.get("kind") if isinstance(raw, dict) else None
    if k == "tuple":
        fields(raw, ("kind", "entries"))
        require(len(raw["entries"]) == n.degree, "Wrong word length")
        return Word(tuple(label(x) for x in raw["entries"]))
    if k == "support":
        fields(raw, ("kind", "labels"))
        values = [label(x) for x in raw["labels"]]
        require(len(set(values)) == len(values) <= n.degree, "Invalid support")
        return Support(frozenset(values))
    fields(raw, ("kind", "weights", "color"))
    require(k == "colored_multiset" and raw["color"] in dict(n.palette), "Unknown multiset color")
    weights = [(label(x), natural(w)) for x, w in raw["weights"]]
    require(len({x for x, _ in weights}) == len(weights) > n.degree
            and sum(w for _, w in weights) == n.bound, "Incorrect bag weights")
    return Bag(raw["color"], frozenset(weights))


def exchange_layers(term, height, swaps):
    if not height:
        return term
    local = Pair(term.second, term.first) if swaps and isinstance(term, Pair) else term
    return t_map(local, lambda child: exchange_layers(child, height - 1, swaps))


def methods(spec):
    fields(spec, ("left", "right"), ("preserve_colors", "preserve_positions"))
    require(all(type(spec[k]) is bool for k in ("preserve_positions", "preserve_colors") if k in spec),
            "Preservation policies must be Boolean")
    left, right = native(spec["left"]), native(spec["right"])
    fixed = (left.kind in ("power", "blocks") and right.kind in ("power", "blocks")
             and left.degree == right.degree and left.args[0].kind == right.args[0].kind == "atom")
    if spec.get("preserve_positions"):
        require(fixed, "The named-position option requires two flat records or block descriptions of equal degree")
        return left, right, "named positions"
    if (left.kind == right.kind == "multiset" and left.degree == right.degree
            and dict(left.palette).keys() == dict(right.palette).keys() and spec.get("preserve_colors")):
        return left, right, "colored multiplicity histories"
    a, b = spec["left"], spec["right"]
    if a["kind"] == b["kind"] == "iterate" and a["height"] == b["height"] and a["height"] > 0:
        modes = a.get("mode", "majority"), b.get("mode", "majority")
        if modes == ("majority", "mixed"):
            return left, right, "synchronized binary histories"
        if not infer_binary_switches(*modes)["independent_local_switch"]:
            return left, right, "uniform collision rule"
    return left, right, "finite support squares"


def check_maps(maps):
    require(isinstance(maps, list), "maps must be a list of label maps")
    for f in maps:
        require(isinstance(f, dict) and all(type(x) is str for x in f.values()), "Each label map has string values")


def trace(source, target, query, forward, inverse):
    if "item" not in query:
        require(not query.get("maps"), "Name the selected item before supplying a merger")
        return []
    current = item(source, query["item"])
    partner = forward(current)
    stages = []
    for f in [None, *query.get("maps", [])]:
        if f is not None:
            require((source.support(current) | target.support(partner)) <= f.keys(),
                    "The label map omits a currently used label")
            current, partner = source.act(current, f.__getitem__), target.act(partner, f.__getitem__)
        require(forward(current) == partner and inverse(partner) == current,
                "The selected native square or inverse reading failed")
        stages.append({"source": json_value(current), "partner": json_value(partner)})
    return stages


def realize(colors, leaves):
    """Evaluate the synchronized seed without materializing its 3**height distinct trial labels."""
    def visit(start, width, path):
        if width == 1:
            return leaves[start], leaves[start]
        half = width // 2
        a, b = visit(start, half, path + "0")
        c, d = visit(start + half, half, path + "1")
        generic = Triple(colors[path], frozenset(range(3)))
        # Two disjoint copies of the first subhistory receive the same identification.
        return (t_map(generic, (a, a, c).__getitem__, "majority"),
                t_map(generic, (b, b, d).__getitem__, "mixed"))

    return visit(0, len(leaves), "")


def outer_policy(chart, partner):
    """Classify four-role partners by every future root-constructor reading."""
    names = list(dict.fromkeys(chart.values))
    partitions = [()]
    for _ in names:
        partitions = [p + (value,) for p in partitions for value in range(max(p, default=-1) + 2)]
    maps = [dict(zip(names, p)) for p in partitions]
    groups = {}
    for rank in range(chart.count):
        values = chart.unrank(rank)
        signature = tuple(all(f[a] == f[b] for a, b in zip(values[:2], values[2:])) for f in maps)
        groups.setdefault(signature, []).append(rank)
    signatures = list(groups)
    selected_rank = chart.rank(partner)
    selected = next(i for i, sig in enumerate(signatures) if selected_rank in groups[sig])
    separations = []
    for i, sig in enumerate(signatures):
        if i == selected:
            continue
        j = next(j for j, v in enumerate(sig) if v != signatures[selected][j])
        separations.append({"other_class": i, "label_map_to_classes": maps[j],
                            "selected_becomes_singleton": signatures[selected][j],
                            "other_becomes_singleton": sig[j]})
    return {"future_classes": list(groups.values()), "selected_class": selected,
            "bits": (len(groups)-1).bit_length(), "separating_mergers": separations}


def retained(spec, query, verify_charts=None):
    fields(query, ("leaves", "rank"), ("maps", "readout"))
    leaves = query["leaves"]
    height = spec["left"]["height"]
    require(isinstance(leaves, list) and len(leaves) == 2**height, "Give one label per expanded binary source leaf")
    readout = query.get("readout", "whole_partner")
    require(readout == "whole_partner" or (readout == "outer_constructor" and height == 2),
            "The optional future outer-constructor comparison expects four binary roles")
    current = tuple(label(x) for x in leaves)
    chart = OrbitChart(current)
    rank = natural(query["rank"])
    require(rank < chart.count, "Rank is outside this selected source's partner fibre")
    partner = chart.unrank(rank)
    stages = []
    for idx, f in enumerate([None, *query.get("maps", [])]):
        if f is not None:
            require(set(current) <= f.keys(), "The merger omits a used leaf label")
            current, partner = tuple(f[x] for x in current), tuple(f[x] for x in partner)
            chart = OrbitChart(current)
            rank = chart.rank(partner)
        colors = (verify_charts[idx]["realizing_colors"] if verify_charts is not None
                  else chart.realizing_colors(partner))
        require(set(colors) == set(chart.realizing_colors(partner)), "Wrong paths in synchronized history")
        src, dst = realize(colors, current)
        require(src == full_binary(current) and dst == full_binary(partner),
                "The supplied synchronized history does not produce these native readings")
        if verify_charts is None:
            evidence = chart.certificate(partner)
        else:
            evidence = verify_charts[idx]["chart"]
            check_chart(evidence)
            require(evidence["values"] == list(current) and evidence["selected"]["values"] == list(partner)
                    and int(evidence["selected"]["rank"]) == rank, "Orbit certificate has different endpoints")
        reverse, reverse_rank = chart.exchange(rank)
        require(reverse.unrank(reverse_rank) == current, "Exchanging the selection failed")
        stages.append({"source": json_value(full_binary(current)), "partner": json_value(full_binary(partner)),
                       "chart": evidence, "return_rank": reverse_rank, "realizing_colors": colors})
        if readout == "outer_constructor":
            policy = outer_policy(chart, partner)
            if f is not None:
                prior = stages[-2]["outer_readout"]
                alternatives = prior["future_classes"][prior["selected_class"]]
                images = [chart.rank(tuple(f[x] for x in previous_chart.unrank(old))) for old in alternatives]
                require(set(images) <= set(policy["future_classes"][policy["selected_class"]]),
                        "A discarded distinction affects a later root reading")
                policy["compatible_ranks_after_supplied_map"] = sorted(set(images))
            stages[-1]["outer_readout"] = policy
            previous_chart = chart
    return stages


def multiplicities(left, right, query):
    """Reachable partners of an emitted word under the actual palette, with native histories."""
    fields(query, ("word", "color"), ("maps",))
    require(isinstance(query["word"], list) and len(query["word"]) == left.degree, "Give a word of degree k")
    source = Word(tuple(label(x) for x in query["word"]))
    require(query["color"] in dict(left.palette), "Select a color from the native palette")
    options = {}
    histories = []
    for color, p in left.palette:
        # A bag with all labels distinct is fixed by arbitrary permutations of its support.
        # Choose multiplicities so the source emits exactly the requested word, for every color.
        base = tuple(source.entries[p.index(i)] for i in range(left.degree))
        image = [v for weight, v in enumerate(base, 1) for _ in range(weight)]
        bag = Bag(color, frozenset((j, 1) for j in range(len(image))))
        require(left.act(bag, image.__getitem__) == source, "Source color does not emit the displayed word")
        options[color] = right.act(bag, image.__getitem__)
        histories.append({"color": color, "multiplicity_order": list(base),
                          "emitted_partner": json_value(options[color])})
    relative = [tuple(p.index(i) for i in dict(right.palette)[c]) for c, p in left.palette]
    stages = []
    for f in [None, *query.get("maps", [])]:
        if f is not None:
            require(left.support(source) <= f.keys(), "The merger omits a used word label")
            source = left.act(source, f.__getitem__)
            options = {c: right.act(v, f.__getitem__) for c, v in options.items()}
        count = len(set(options.values()))
        stages.append({"source": json_value(source), "partner": json_value(options[query["color"]]),
                       "possible_partners": count, "whole_partner_bits": (count-1).bit_length()})
    return {"alignment_under_color_policy": ("uniform word permutation" if len(set(relative)) == 1 else
                                             "incompatible emissions from a shared word"),
            "color_histories": histories, "trace": stages}


def shape_obstruction(left, right, sizes, preserve_types):
    """Find a visible cardinality or declared-type obstruction on a named support."""
    for n, (a, b) in enumerate(sizes):
        labels = tuple(range(n))
        def rows(native):
            return [item for item in native.items(labels) if native.support(item) == frozenset(labels)]
        if a != b:
            return {"kind": "different shape counts", "labels": labels,
                    "left_count": a, "right_count": b,
                    "left_examples": [json_value(x) for x in rows(left)[:2]],
                    "right_examples": [json_value(x) for x in rows(right)[:2]]}
        if preserve_types:
            def groups(native):
                by_type = {}
                for value in rows(native):
                    by_type.setdefault(native.type_signature(value), []).append(value)
                return by_type
            lhs, rhs = groups(left), groups(right)
            for signature in dict.fromkeys([*lhs, *rhs]):
                ls, rs = lhs.get(signature, []), rhs.get(signature, [])
                if len(ls) != len(rs):
                    return {"kind": "different counts for a required type", "labels": labels,
                            "type": signature, "left_count": len(ls), "right_count": len(rs),
                            "left_examples": [json_value(x) for x in ls[:2]],
                            "right_examples": [json_value(x) for x in rs[:2]]}
    return None


def solve(spec, query, checked=None):
    left, right, method = methods(spec)
    require(isinstance(query, dict), "Expected a query object")
    check_maps(query.get("maps", []))
    result = {"method": method, "support_bounds": {"left": left.bound, "right": right.bound}}
    if method == "colored multiplicity histories":
        result.update(multiplicities(left, right, query))
        return result
    if method == "synchronized binary histories":
        result["collision_rule"] = infer_binary_switches("majority", "mixed")
        result["scope"] = "Whole-partner fibre for synchronized binary histories and their label-map descendants"
        result["trace"] = retained(spec, query, None if checked is None else checked["trace"])
        return result
    options = ("item", "side", "maps", "alignment")
    fields(query, (), (*options, "position") if method == "named positions" else options)
    side = query.get("side", "left")
    require(side in ("left", "right"), "Expected side left or right")
    source, target = (left, right) if side == "left" else (right, left)
    if method == "named positions":
        require("alignment" not in query, "Named positions already select the unique alignment")
        def convert(a, b, v):
            row = v if a.kind == "power" else recover_record(v, a.degree)
            return row if b.kind == "power" else kernel_blocks(row)
        forward = lambda v: convert(source, target, v)
        inverse = lambda v: convert(target, source, v)
    elif method == "uniform collision rule":
        require("alignment" not in query, "The selected uniform reader fixes a collision rule")
        a, b = spec["left"], spec["right"]
        rule = infer_binary_switches(a.get("mode", "majority"), b.get("mode", "majority"))
        result["collision_rule"] = rule
        forward = inverse = lambda v: exchange_layers(v, a["height"], bool(rule["inferred"]["red"]))
    else:
        if checked is None:
            alignment = finite_alignment(left, right, spec.get("preserve_colors", False))
            alignment = json.loads(json.dumps(alignment))
        else:
            alignment = checked["alignment"]
            check_generic_alignment({"native_input": spec, "alignment": alignment, "support_bounds": result["support_bounds"]})
        result["alignment"] = alignment
        if not alignment["solutions"]:
            require("alignment" not in query, "No alignment can be selected for an obstructed source")
            if "item" in query:
                selected = item(source, query["item"])
                for f in query.get("maps", []):
                    require(source.support(selected) <= f.keys(), "The merger omits a used label")
                    selected = source.act(selected, f.__getitem__)
            result["obstruction"] = alignment["failure"]
            witness = shape_obstruction(left, right, alignment["shape_sizes"], spec.get("preserve_colors", False))
            if witness:
                result["shape_witness"] = witness
            if left.kind == right.kind == "triple" and left.args[0].kind == right.args[0].kind == "atom":
                result["collision_rule"] = infer_binary_switches(left.mode, right.mode)
            result["trace"] = []
            return result
        natural(query.get("alignment", 0))
        selection = query.get("alignment", 0)
        require(selection < len(alignment["solutions"]), "Alignment index is out of range")
        result["selected_alignment"] = selection
        reader = FiniteReader(left, right, alignment["solutions"][selection])
        forward, inverse = (reader.forward, reader.backward) if side == "left" else (reader.backward, reader.forward)
    result["trace"] = trace(source, target, query, forward, inverse)
    if "position" in query:
        position = natural(query["position"])
        require(position < source.degree and "item" in query, "Select an existing position of an actual item")
        for row in result["trace"]:
            value = item(source, row["source"])
            record = value if source.kind == "power" else recover_record(value, source.degree)
            row["selected_position"] = {"position": position, "label": record[position],
                                        "block": [i for i, x in enumerate(record) if x == record[position]]}
    return result


def verify(spec, query, cert):
    expected = solve(spec, query, checked=cert)
    require(json.dumps(cert, sort_keys=True) == json.dumps(expected, sort_keys=True),
            "Certificate does not give the requested mathematical result")


def read(path):
    def unique(rows):
        result = {}
        for k, v in rows:
            require(k not in result, "Repeated JSON field: " + k)
            result[k] = v
        return result
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for action in ("build", "check"):
        sub = commands.add_parser(action)
        for name in ("source", "query", "certificate"):
            sub.add_argument(name, type=Path)
        if action == "build":
            sub.add_argument("--html", type=Path)
    args = parser.parse_args()
    try:
        source, query = read(args.source), read(args.query)
        if args.command == "check":
            verify(source, query, read(args.certificate))
            print("Verified against the source constructors, laws and selection.")
        else:
            result = solve(source, query)
            verify(source, query, result)
            args.certificate.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
            if args.html:
                from inspector import render
                args.html.write_text(render(source, query, result), encoding="utf-8")
            print(result["method"] + (" — " + result["obstruction"] if "obstruction" in result else ""))
        return 0
    except (ValueError, KeyError, TypeError, IndexError, OSError) as error:
        parser.exit(2, f"Invalid correspondence or query: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
