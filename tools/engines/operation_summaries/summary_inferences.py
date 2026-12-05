"""Compare a term reading on a derived summary with its validity on the native subject."""
import argparse
import json
from pathlib import Path
import sys

from summaries import discover

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model_inferences"))
from check_proof import verify
from quotients import compile_brief
from specimen import read_native


def algebra(name, size, operations):
    if len({op["name"] for op in operations}) != len(operations):
        raise ValueError("Model inference requires distinct operation names.")
    return {"name": name, "size": size,
            "operations": {op["name"]: {"arity": op["arity"], "table": op["table"]}
                           for op in operations}}


def compare(source, use):
    if "generators" in use["brief"]:
        raise ValueError("This workflow derives the model generators from the chosen view.")
    discovery = discover(source)
    labels = discovery["subject"]["elements"]
    members = {labels.index(name) for name in use["selected_class"]}
    matches = [view for view in discovery["quotients"]
               if any(set(block) == members for block in view["classes"])]
    if len(matches) != 1:
        raise ValueError(f"The selected native class identifies {len(matches)} minimum summaries; need one.")
    summary, = matches
    mark_labels = ["{" + ", ".join(labels[i] for i in block) + "}" for block in summary["classes"]]
    source_model = algebra(discovery["subject"]["name"], len(labels), discovery["subject"]["operations"])
    mark_model = algebra("derived summary", len(mark_labels), summary["operations"])
    native_valuation = {x: labels.index(name) for x, name in use["valuation"].items()}
    mark_valuation = {x: summary["partition"][i] for x, i in native_valuation.items()}
    native = {"algebra": source_model, "valuation": native_valuation, "labels": labels}
    marks = {"algebra": mark_model, "valuation": mark_valuation, "labels": mark_labels}
    cases = {}
    for name, generators, specimens in (
        ("summary", [mark_model], {"marks": marks}),
        ("native", [source_model], {"source": native, "marks": marks}),
        ("both", [source_model, mark_model], {"source": native, "marks": marks}),
    ):
        brief = {**use["brief"], "generators": generators}
        report = compile_brief(brief)
        verify(brief, report)
        if not report["consistent"]:
            raise ValueError(f"The supplied observations have no realization in the {name} model class.")
        cases[name] = {
            "rules": [{"left": rule["display_left"], "relation": rule["relation"],
                       "right": rule["display_right"],
                       "universally_valid": len(rule["positive_worlds"]) == len(report["worlds"])}
                      for rule in report["candidates"]],
            "specimens": {key: read_native(report, specimen)["display_native_labels"]
                          for key, specimen in specimens.items()},
        }
    return {"classes": mark_labels, "native_projection": dict(zip(labels, summary["partition"])),
            "model_classes": cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("use", type=Path)
    args = parser.parse_args()
    try:
        result = compare(json.loads(args.source.read_text()), json.loads(args.use.read_text()))
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
