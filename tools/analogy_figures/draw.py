"""Build a diagram of one rule system using a worked road diagram as the donor."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from construction import Native, design, learn_donor, read_svg, relation_terms, render_svg, term_name


def draw(source, output):
    if source.resolve() == output.resolve():
        raise ValueError("Choose a separate output path for the SVG.")
    packet = json.loads(source.read_text())
    donor, target = packet["donor"], packet["target"]
    fields = target["fields"]
    if not fields or len(set(fields)) != len(fields) or any(not name.isidentifier() for name in fields):
        raise ValueError("Supply distinct identifiers for the target fields.")
    actions = [rule["name"] for rule in target["rules"]]
    if len(set(actions)) != len(actions) or any(not name.isidentifier() for name in actions):
        raise ValueError("Supply distinct identifiers for the target rules.")
    scalar = target["scalar_type"]
    update = target["update"]
    allowed = {"bit": ["max", "state", "output"], "nat": ["add", ["sub", "state", "input"], "output"]}
    if scalar not in allowed or update != allowed[scalar]:
        raise ValueError("Use persistent Boolean facts or consuming natural-number tokens.")
    vectors = [target["initial"], target["goal_at_least"]]
    for rule in target["rules"]:
        vectors.extend([rule["input"], rule["output"]])
    for v in vectors:
        if len(v) != len(fields) or any(type(x) is not int or x < 0 or (scalar == "bit" and x > 1) for x in v):
            raise ValueError("Each vector must contain one native value per field.")
    allowance = donor["journey_law"]["maximum_moves"]
    if allowance is not None and (type(allowance) is not int or allowance != 1):
        raise ValueError("The worked readers assume arbitrary travel or a one-move pass.")
    terms = relation_terms()
    accounts, probes = learn_donor(donor, allowance, terms)
    native = Native(target)
    graph, result = design(native, accounts, terms)
    arrow_law = next(t for t in terms if term_name(t) == result["relation"]["chosen"])
    reader = ("Follow any number of arrows from START." if allowance is None
              else "Follow at most one arrow from START.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as directory:
        path = Path(directory) / "figure.svg"
        render_svg(graph, native, target["title"], reader + " Each arrow names a native action sequence.", path)
        reading = read_svg(path, native, accounts[0], arrow_law)
        path.replace(output)
    return {"donor_reading": probes["shortest_account"], "queries": probes["probes"],
            "arrow_meaning": result["relation"]["chosen"], "fields": graph["fields"],
            "visible_arrows": reading["visible_arrows"], "witness": reading["native_word_recovered"],
            "no_goal_in_displayed_fibres": reading["no_goal_in_displayed_fibres"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("figure", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(draw(args.source, args.figure), indent=2))
    except (OSError, AssertionError, IndexError, AttributeError, KeyError, TypeError, ValueError) as exc:
        parser.exit(1, f"Cannot certify this drawing from the supplied input: {exc}\n")


if __name__ == "__main__":
    main()
