"""Construct and check positive-threshold rulers for recurring native readings."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from lattice_native import analyze_lattice
from metric_native import certify_metric
from rulers import compile_metric, compile_profile, l1

# The order input is also the native input used by the lattice-language tool.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lattice_languages"))
from lattice import tables


def prepare(source):
    if not isinstance(source, dict):
        raise ValueError("Supply an object with a distance matrix, an order, or two lattice tables.")
    choices = sum(key in source for key in ("leq", "distance", "meet"))
    if choices != 1 or ("join" in source) != ("meet" in source):
        raise ValueError("Choose one source: distance, leq, or meet and join.")
    mode = source.get("task", "distance" if "distance" in source else "join")
    if "distance" in source:
        if mode != "distance":
            raise ValueError("The distance matrix supports the distance task.")
        native = certify_metric(source["distance"])
    else:
        if mode not in ("meet", "join"):
            raise ValueError("Choose meet or join as the operation to preserve literally.")
        if "leq" in source:
            meet, join, *_ = tables(source)
        else:
            meet, join = source["meet"], source["join"]
        native = analyze_lattice(meet, join)
    n = native["n"]
    labels = source.get("labels", [str(i) for i in range(n)])
    if (not isinstance(labels, list) or len(labels) != n or
            any(not isinstance(s, str) or not s for s in labels) or len(set(labels)) != n):
        raise ValueError("Give one distinct nonempty label for each state in table order.")
    if "orientation" in source and mode != "distance":
        raise ValueError("Cut orientation only applies to a distance matrix.")
    return mode, native, labels


def derive(source):
    mode, native, labels = prepare(source)
    if mode == "distance":
        layout = compile_metric(source["distance"], native, source.get("orientation", "roots"))
        roles = []
        for support, cut, (a, b) in zip(layout["supports"], native["cuts"], native["cut_witnesses"]):
            if support != cut:
                a, b = b, a
            roles.append({"nearer": [a, b]})
    else:
        layout = compile_profile(len(labels), native["supports_" + mode])
        if mode == "meet":
            roles = [{"above": a} for a in native["join_irreducibles"]]
        else:
            roles = [{"not_below": a} for a in native["meet_irreducibles"]]
    return {"task": mode, "labels": labels, "roles": roles, "rulers": layout["chains"],
            "antichain": layout["antichain"], "coordinates": layout["coordinates"]}


def read_pair(mode, points, a, b, operation):
    if operation == "distance":
        return l1(points[a], points[b])
    combine = max if operation == "join" else min
    raw = [combine(x, y) for x, y in zip(points[a], points[b])]
    if mode == operation:
        return points.index(raw)
    if operation == "join":
        eligible = [p for p in points if all(x >= y for x, y in zip(p, raw))]
        corrected = [min(column) for column in zip(*eligible)]
    else:
        eligible = [p for p in points if all(x <= y for x, y in zip(p, raw))]
        corrected = [max(column) for column in zip(*eligible)]
    return points.index(corrected)


def verify(source, design):
    """Reconstruct each threshold from its native test and check every pair against the source."""
    mode, native, labels = prepare(source)
    if mode != design["task"] or labels != design["labels"]:
        raise ValueError("The task or state labels disagree with the native source.")
    supports = []
    n = len(labels)
    for role in design["roles"]:
        if mode == "distance":
            a, b = role["nearer"]
            if any(type(i) is not int or not 0 <= i < n for i in (a, b)) or source["distance"][a][b] != 1:
                raise ValueError("A cut must be anchored at a native unit edge.")
            truth = [row[a] < row[b] for row in source["distance"]]
        else:
            idx = role["above" if mode == "meet" else "not_below"]
            if type(idx) is not int or not 0 <= idx < n:
                raise ValueError("A threshold must name a native state.")
            truth = (native["leq"][idx] if mode == "meet" else
                     [not row[idx] for row in native["leq"]])
        supports.append(frozenset(i for i in range(n) if truth[i]))
    if mode == "distance":
        universe = frozenset(range(n))
        splits = {frozenset((s, universe - s)) for s in supports}
        if len(splits) != len(native["cuts"]) or len(splits) != len(supports):
            raise ValueError("The diagram must use every native cut once.")
        # Confirm the achieved number is optimal even among alternative permitted orientations.
        best = compile_metric(source["distance"], native, source.get("orientation", "roots"))
        if len(design["rulers"]) != best["width"]:
            raise ValueError("A permitted orientation uses fewer rulers.")
        if source.get("orientation", "roots") == "roots" and set().union(*supports) == universe:
            raise ValueError("Root orientation requires one native state at zero on every ruler.")
    else:
        expected = native["join_irreducibles" if mode == "meet" else "meet_irreducibles"]
        actual = [r["above" if mode == "meet" else "not_below"] for r in design["roles"]]
        if sorted(actual) != sorted(expected):
            raise ValueError("The native irreducible tests have not all been represented exactly once.")

    rulers = design["rulers"]
    indices = [i for chain in rulers for i in chain]
    if (any(not chain for chain in rulers) or any(type(i) is not int for i in indices) or
            sorted(indices) != list(range(len(supports)))):
        raise ValueError("Rulers must partition the threshold meanings.")
    for chain in rulers:
        if any(not supports[i] > supports[j] for i, j in zip(chain, chain[1:])):
            raise ValueError("Two successive threshold meanings do not imply one another in order.")
    antichain = design["antichain"]
    if (any(type(i) is not int or not 0 <= i < len(supports) for i in antichain)
            or len(set(antichain)) != len(rulers) or len(antichain) != len(rulers)):
        raise ValueError("The lower bound must exhibit one independent threshold per ruler.")
    for i in antichain:
        if any(i != j and supports[i] <= supports[j] for j in antichain):
            raise ValueError("Two thresholds in the reported antichain are comparable.")
    points = [[sum(x in supports[i] for i in chain) for chain in rulers] for x in range(n)]
    if json.dumps(design["coordinates"]) != json.dumps(points) or len({tuple(p) for p in points}) != n:
        raise ValueError("Ruler positions must represent the native states faithfully.")
    operations = ["distance"] if mode == "distance" else ["join", "meet"]
    for operation in operations:
        native_table = source["distance"] if mode == "distance" else native[operation]
        for a in range(n):
            for b in range(n):
                if read_pair(mode, points, a, b, operation) != native_table[a][b]:
                    raise ValueError(f"Readback disagrees with native {operation} at {a}, {b}.")
    return n * n * len(operations)


def viewer(data):
    text = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
    return Path(__file__).with_name("diagram.html").read_text().replace("__DATA__", text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("design", "check"))
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        source = json.loads(args.source.read_text())
        if args.action == "design":
            if args.output.exists():
                raise ValueError("Choose a new output directory.")
            design = derive(source)
            count = verify(source, design)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=args.output.parent) as tmp:
                stage = Path(tmp) / "design"
                stage.mkdir()
                (stage / "language.json").write_text(json.dumps(design, ensure_ascii=False, indent=2) + "\n")
                (stage / "diagram.html").write_text(viewer(design))
                stage.rename(args.output)
        else:
            design = json.loads((args.output / "language.json").read_text())
            count = verify(source, design)
            html = (args.output / "diagram.html").read_text()
            start = '<script type="application/json" id="language">'
            if start not in html:
                raise ValueError("The diagram has no embedded language.")
            shown = json.loads(html.split(start, 1)[1].split("</script>", 1)[0])
            if shown != design:
                raise ValueError("The diagram displays a different language from the checked one.")
        print(f"Checked {count} native pair readings on {len(design['rulers'])} rulers. "
              f"Open {args.output / 'diagram.html'}")
    except (OSError, ValueError, TypeError, IndexError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
