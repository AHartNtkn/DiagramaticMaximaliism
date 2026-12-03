"""Derive and display the coarsest observations preserved by a finite partial action."""
import argparse
from collections import defaultdict, deque
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from audit import load_exact_json

TOOLS = Path(__file__).resolve().parent
ENGINE = TOOLS / "engines" / "linked_witness_views"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def exact(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def validate(spec):
    require(isinstance(spec, dict) and set(spec) == {"states", "edits", "observations", "readings"},
            "Expected states, edits, observations and readings.")
    states, edits, observations, readings = (spec[k] for k in ("states", "edits", "observations", "readings"))
    require(isinstance(states, list) and states and all(isinstance(s, str) and s for s in states)
            and len(set(states)) == len(states), "states must be distinct nonempty names")
    names = set(states)
    require(isinstance(edits, dict), "edits must map names to partial transitions")
    for name, table in edits.items():
        require(name and isinstance(table, dict) and table.keys() <= names and
                all(isinstance(s, str) and s in names for s in table.values()), f"Invalid partial edit {name!r}")
    require(isinstance(observations, dict), "observations must map names to reading tables")
    for name, table in observations.items():
        require(name and isinstance(table, dict) and table.keys() == names and
                all(v is None or type(v) in (bool, int, str) for v in table.values()),
                f"Observation {name!r} must supply a scalar for every state")
    require(isinstance(readings, list) and all(isinstance(r, str) and r in observations for r in readings)
            and len(set(readings)) == len(readings), "readings must be distinct names of supplied observations")


def linked_input(spec, classes, *, show_targets):
    projection = {state: block["name"] for block in classes for state in block["members"]}
    readings = {r: spec["observations"][r] for r in spec["readings"]}
    targets = {r: {b["name"]: readings[r][b["members"][0]] for b in classes} for r in readings} if show_targets else {}
    return {"kind": "finite", "brief": {"W": spec["states"], "V": [b["name"] for b in classes],
            "p": projection, "edits": spec["edits"], "source_readings": readings, "target_readings": targets,
            "tasks": {"source": spec["readings"], "target": spec["readings"]}}}


def native(program, *args):
    command = [sys.executable, "-B", ENGINE / program, *map(str, args)]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise ValueError((result.stderr or result.stdout).strip())
    return json.loads(result.stdout)


def separating_steps(spec):
    """Reverse pair search shares suffixes across distinguishing command sequences."""
    states, edits = spec["states"], spec["edits"]
    order = {s: i for i, s in enumerate(states)}
    reverse = defaultdict(list)
    immediate, disabled = [], []
    records = {}
    for i, j in combinations(range(len(states)), 2):
        left, right = states[i], states[j]
        pair = (i, j)
        reading = next((r for r in spec["readings"] if
                        exact(spec["observations"][r][left]) != exact(spec["observations"][r][right])), None)
        if reading is not None:
            records[pair] = {"kind": "reading", "reading": reading, "length": 0}
            immediate.append(pair)
            continue
        edit = next((name for name, table in edits.items() if (left in table) != (right in table)), None)
        if edit is not None:
            records[pair] = {"kind": "enabledness", "edit": edit, "length": 1}
            disabled.append(pair)
            continue
        for name, table in edits.items():
            if left in table and table[left] != table[right]:
                successor = tuple(sorted((order[table[left]], order[table[right]])))
                reverse[successor].append((pair, name))
    queue = deque(immediate + disabled)
    while queue:
        final = queue.popleft()
        for pair, name in reverse[final]:
            if pair not in records:
                records[pair] = {"kind": "advance", "edit": name, "length": records[final]["length"] + 1}
                queue.append(pair)
    return [{"pair": list(pair), **records[pair]} for pair in sorted(records)]


def check_quotient(spec, certificate):
    """Stability proves sufficiency. A terminating distinguishing trace proves each necessary split."""
    states = spec["states"]
    classes = certificate["classes"]
    flat = [s for b in classes for s in b["members"]]
    require(classes and all(b["members"] and isinstance(b["name"], str) and b["name"] for b in classes)
            and len({b["name"] for b in classes}) == len(classes) and len(flat) == len(states)
            and set(flat) == set(states), "Classes must partition the original state set")
    projection = {s: b["name"] for b in classes for s in b["members"]}
    for b in classes:
        for reading in spec["readings"]:
            require(len({exact(spec["observations"][reading][s]) for s in b["members"]}) == 1,
                    f"Reading {reading!r} varies within {b['name']!r}")
        for edit, table in spec["edits"].items():
            successors = {projection[table[s]] if s in table else None for s in b["members"]}
            require(len(successors) == 1, f"Edit {edit!r} does not descend to {b['name']!r}")
    indices = {s: i for i, s in enumerate(states)}
    steps = {tuple(row["pair"]): row for row in certificate["distinctions"]}
    separated = {(i, j) for i, j in combinations(range(len(states)), 2) if projection[states[i]] != projection[states[j]]}
    require(len(steps) == len(certificate["distinctions"]) and set(steps) == separated,
            "Every pair in different classes needs a distinguishing sequence")
    for (i, j), row in steps.items():
        require(all(type(index) is int for index in row["pair"]), "Pair indices must be integers")
        left, right = states[i], states[j]
        length = row["length"]
        require(type(length) is int and length >= 0, "Sequence length must be a nonnegative integer")
        if row["kind"] == "reading":
            r = row["reading"]
            require(length == 0 and r in spec["readings"] and
                    exact(spec["observations"][r][left]) != exact(spec["observations"][r][right]),
                    "Terminal observations must differ on a selected reading")
        elif row["kind"] == "enabledness":
            table = spec["edits"][row["edit"]]
            require(length == 1 and (left in table) != (right in table), "Exactly one edit must be enabled")
        else:
            require(row["kind"] == "advance", "Unknown distinguishing step")
            table = spec["edits"][row["edit"]]
            require(left in table and right in table, "Both states must admit an advance")
            successor = tuple(sorted((indices[table[left]], indices[table[right]])))
            require(successor in steps and steps[successor]["length"] + 1 == length,
                    "Successors must admit a strictly shorter distinguishing sequence")
    return {"classes_checked": len(classes), "distinct_pairs_checked": len(steps)}


def check_bundle(spec, directory):
    validate(spec)
    certificate = load_exact_json(directory / "quotient.json")
    verdict = check_quotient(spec, certificate)
    linked = load_exact_json(directory / "linked-input.json")
    require(exact(linked) == exact(linked_input(spec, certificate["classes"], show_targets=True)),
            "Linked panes must use the derived partition and the original readings and edits")
    verdict["linked_view"] = native("semantic_checker.py", directory / "linked-input.json", directory / "linked-view.json")
    return verdict


def add_explorer(page, spec, certificate):
    states = spec["states"]
    indices = {s: i for i, s in enumerate(states)}
    data = {"states": states, "certificate": certificate,
            "edits": [[e, [indices[table[s]] if s in table else None for s in states]] for e, table in spec["edits"].items()],
            "readings": [[r, [exact(spec["observations"][r][s]) for s in states]] for r in spec["readings"]]}
    # Typed display values are serialized in Python so large integers cannot round in the browser.
    embedded = exact(data).replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    section = ('<section id="state-comparison"><h2>Which states can the task distinguish?</h2>'
               '<p>Each class groups source states with identical selected readings and edit availability after every command sequence.</p>'
               '<p class="quotient-toolbar"><label>Inspect class <select id="quotient-class"></select></label> '
               '<label id="quotient-command-label">Transition <select id="quotient-command"></select></label></p>'
               '<div id="quotient-scene"></div><p id="quotient-playing" aria-live="polite"></p>'
               '<p id="quotient-selection"></p>'
               '<h3>Compare two source states</h3><p><label>First state <select id="pair-left"></select></label> '
               '<label>Second state <select id="pair-right"></select></label></p>'
               '<p aria-live="polite" id="pair-answer"></p><p id="pair-sequence"></p>'
               '<button type="button" id="pair-next">Next step</button> <button type="button" id="pair-restart">Restart</button>'
               '<ol id="pair-log" aria-live="polite"></ol>'
               '<button type="button" id="pair-inspect-left">Inspect first state in linked panes</button> '
               '<button type="button" id="pair-inspect-right">Inspect second state in linked panes</button></section>')
    script = (TOOLS / "finite_quotient_scene.js").read_text(encoding="utf-8") + "\n" + (TOOLS / "finite_task_view.js").read_text(encoding="utf-8")
    style = (TOOLS / "finite_quotient_scene.css").read_text(encoding="utf-8")
    page = page.replace("</head>", "<style>" + style + "</style></head>", 1)
    return page.replace("<main>", "<main>" + section, 1).replace("</body>",
                        '<script type="application/json" id="pair-data">' + embedded + '</script><script>' + script + '</script></body>', 1)


def design_transition_view(spec, directory):
    validate(spec)
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        source = linked_input(spec, [{"name": "All states", "members": spec["states"]}], show_targets=False)
        write(root / "input.json", source)
        native("synth.py", root / "input.json", "-o", root / "result.json")
        partition = load_exact_json(root / "result.json")["view"]["quotient"]
    classes = [{"name": f"Class {i}", "members": members} for i, members in enumerate(partition, 1)]
    certificate = {"classes": classes, "distinctions": separating_steps(spec)}
    write(directory / "quotient.json", certificate)
    write(directory / "linked-input.json", linked_input(spec, classes, show_targets=True))
    html = directory / "diagram.html"
    native("synth.py", directory / "linked-input.json", "-o", directory / "linked-view.json", "--html", html)
    verdict = check_bundle(spec, directory)
    write(directory / "verification.json", verdict)
    html.write_text(add_explorer(html.read_text(encoding="utf-8"), spec, certificate), encoding="utf-8")
    return "CHECKED", {"classes": classes, "class_count": len(classes), "observed_readings": spec["readings"],
                       "distinguished_pair_count": verdict["distinct_pairs_checked"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check"])
    parser.add_argument("brief", type=Path)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    from design import prepare

    try:
        spec, goal, status, _ = prepare(load_exact_json(args.brief))
        require(status is None and goal == "distinguish_states", "Expected a finite state distinction brief")
        print(json.dumps(check_bundle(spec, args.directory), indent=2))
    except (ValueError, OSError, KeyError, IndexError, TypeError) as exc:
        parser.exit(2, f"state-view check: {exc}\n")


if __name__ == "__main__":
    main()
