"""Check which readings of a recovered calculation suffice under two edit policies."""

import argparse
import json
from itertools import product
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "tools" / "dm.py"
sys.path.insert(0, str(ROOT / "tools" / "engines" / "replacement_diagrams"))
from engine import load_example, node_region


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def invoke(*args):
    subprocess.run([sys.executable, str(CLI), *map(str, args)], check=True)


def run(out):
    out.mkdir(parents=True)
    assignments = list(product(range(2), repeat=3))
    table = {
        "positions": [{"name": k, "alphabet": ["zero", "one"]} for k in "xyz"],
        "outputs": ["off", "on"],
        "values": [(x & y) ^ z for x, y, z in assignments],
    }
    table_path, design_path = out / "table.json", out / "design.json"
    save(table_path, table)
    invoke("run", "replacement_diagrams", table_path, design_path)
    invoke("check", "replacement_diagrams", table_path, design_path)
    design = json.loads(design_path.read_text())
    root = design["nodes"][design["root"]]
    child_ids = [root["left"], root["right"]]
    regions = [node_region(design, node) for node in child_ids]

    states = ["".join(map(str, bits)) for bits in assignments]
    view, observations = {}, {}
    for i, (state, bits) in enumerate(zip(states, assignments)):
        loaded = load_example(design, bits)
        view[state] = [loaded["states"][node] for node in child_ids]
        observations[state] = table["values"][i]

    for name, scopes in [("replace-parts", regions), ("replace-inputs", [[0], [1], [2]])]:
        actions = {}
        for scope in scopes:
            for donor in product("01", repeat=len(scope)):
                command = "".join("xyz"[i] for i in scope) + "=" + "".join(donor)
                actions[command] = {}
                for state in states:
                    target = list(state)
                    for i, value in zip(scope, donor):
                        target[i] = value
                    actions[command][state] = ["".join(target)]
        source_path, result_path = out / (name + ".json"), out / (name + "-coverage.json")
        save(source_path, {"states": states, "observations": observations,
                           "actions": actions, "portfolio": view})
        invoke("run", "portfolio_requirements", source_path, "--forward-only", "--output", result_path)
        invoke("check", "portfolio_requirements", source_path, result_path, "--forward-only")
        result = json.loads(result_path.read_text())
        print(name, "classes", len(result["partition"]), "covered", result["semantic_coverage"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_directory", type=Path)
    run(parser.parse_args().new_directory.resolve())
