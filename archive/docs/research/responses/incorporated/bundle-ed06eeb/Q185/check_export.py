#!/usr/bin/env python3
"""Check the four Q185 SVG exports and four targeted binding mutations.

This runner imports the native interpreter and the SVG reader from design.py.
It does not call a synthesis, rendering, or generation entry point.  The
mutation copies exist only in a temporary directory; the submitted SVGs remain
unchanged.  Run: python3 check_export.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile
import traceback
import xml.etree.ElementTree as ET

import design


NS = {"s": "http://www.w3.org/2000/svg"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_expression(source):
    compact = "".join(source.split())
    tokens = re.findall(r"star|rev|R|I|[();|]", compact)
    assert "".join(tokens) == compact
    position = 0

    def take(expected=None):
        nonlocal position
        if position == len(tokens):
            raise ValueError("Incomplete relation expression")
        token = tokens[position]
        position += 1
        if expected is not None and token != expected:
            raise ValueError((expected, token))
        return token

    def expression():
        token = take()
        if token in ("R", "I"):
            return (token,)
        if token in ("star", "rev"):
            take("(")
            child = expression()
            take(")")
            return token, child
        if token == "(":
            left = expression()
            operation = take()
            if operation not in ("|", ";"):
                raise ValueError(operation)
            right = expression()
            take(")")
            return ("union" if operation == "|" else "compose"), left, right
        raise ValueError(token)

    result = expression()
    assert position == len(tokens)
    return result


def groups(root, kind):
    return [group for group in root.findall("s:g", NS)
            if group.attrib.get("class") == kind]


def point_texts(group):
    return [(text, text.text or "") for text in group.findall("s:text", NS)]


def path_endpoints(path):
    numbers = [float(value) for value in
               re.findall(r"-?\d+(?:\.\d+)?", path.attrib["d"])]
    assert len(numbers) == 8
    return (numbers[0], numbers[1]), (numbers[-2], numbers[-1])


def on_boundary(point, rectangle):
    x, y = point
    a, b, width, height = rectangle
    return (((abs(x - a) < 0.01 or abs(x - a - width) < 0.01)
             and b <= y <= b + height)
            or ((abs(y - b) < 0.01 or abs(y - b - height) < 0.01)
                and a <= x <= a + width))


def remove_edge(root):
    edge = groups(root, "edge")[0]
    word = edge.find("s:text", NS).text
    root.remove(edge)
    return {"removed_visible_word": word}


def remove_nonstart_point_and_incident_edges(root):
    selected = next(point for point in groups(root, "point")
                    if "START" not in [text for _, text in point_texts(point)])
    code = next(text for _, text in point_texts(selected) if text.startswith("("))
    rectangle = selected.find("s:rect", NS)
    bounds = tuple(float(rectangle.attrib[key]) for key in ("x", "y", "width", "height"))
    removed_words = []
    for edge in groups(root, "edge"):
        endpoints = path_endpoints(edge.find("s:path", NS))
        if any(on_boundary(endpoint, bounds) for endpoint in endpoints):
            removed_words.append(edge.find("s:text", NS).text)
            root.remove(edge)
    assert removed_words
    root.remove(selected)
    return {"removed_visible_point": code, "removed_incident_words": removed_words}


def change_start_tuple(root):
    start = next(point for point in groups(root, "point")
                 if "START" in [text for _, text in point_texts(point)])
    text, old = next((element, value) for element, value in point_texts(start)
                     if value.startswith("("))
    values = [int(value) for value in old[1:-1].split(",")]
    new = "(" + ", ".join("0" for _ in values) + ")"
    assert old != new
    text.text = new
    return {"old_visible_tuple": old, "new_visible_tuple": new}


def remove_arrowhead(root):
    edge = groups(root, "edge")[0]
    path = edge.find("s:path", NS)
    previous = path.attrib.pop("marker-end")
    return {"removed_marker_end": previous, "visible_word": edge.find("s:text", NS).text}


def run(root, output):
    inputs_path = root / "inputs.json"
    evidence_path = root / "generated" / "evidence.json"
    packet = json.loads(inputs_path.read_text())
    evidence = json.loads(evidence_path.read_text())
    assert digest(inputs_path) == evidence["input_sha256"]
    assert digest(root / "design.py") == evidence["engine_sha256"]
    natives = {target["id"]: design.Native(target) for target in packet["targets"]}
    records = {record["target_id"]: record for record in evidence["runs"]}
    specifications = [
        ("persistent.svg", "persistent", "persistent", "donor"),
        ("consuming.svg", "consuming", "consuming", "donor"),
        ("multiplicity.svg", "multiplicity", "multiplicity", "donor"),
        ("changed_donor.svg", "persistent", "persistent_changed_donor", "changed_donor"),
    ]
    cases, baseline = {}, []
    for filename, native_id, record_id, donor_id in specifications:
        path = root / "generated" / filename
        source = evidence[donor_id]["shortest_account"]
        assert source in evidence[donor_id]["surviving"]
        relation = records[record_id]["relation"]["chosen"]
        native = natives[native_id]
        account = parse_expression(source)
        selected = parse_expression(relation)
        result = design.read_svg(path, native, account, selected)
        assert (result["native_word_recovered"] is not None) == records[record_id]["goal_reachable"]
        baseline.append({"file": filename, "svg_sha256": digest(path),
                         "selected_relation": relation, **result})
        cases[filename] = (path, native, account, selected)
    ordinary, changed = baseline[0], baseline[-1]
    assert ordinary["display_arrows_used"] == 2
    assert changed["display_arrows_used"] == 1
    assert len(changed["native_word_recovered"]) == 2
    hashes_before = {filename: digest(case[0]) for filename, case in cases.items()}

    mutations = [
        ("remove_edge", "persistent.svg", remove_edge, "assert observed_pairs =="),
        ("remove_nonstart_point_and_incident_edges", "consuming.svg",
         remove_nonstart_point_and_incident_edges, "assert closed"),
        ("change_start_tuple", "persistent.svg", change_start_tuple, "assert start =="),
        ("remove_arrowhead", "persistent.svg", remove_arrowhead, "marker-end"),
    ]
    mutation_results = []
    with tempfile.TemporaryDirectory(prefix="q185-export-") as temporary:
        for name, filename, mutate, expected_check in mutations:
            original, native, account, selected = cases[filename]
            tree = ET.parse(original)
            changes = mutate(tree.getroot())
            copied_path = Path(temporary) / (name + ".svg")
            tree.write(copied_path, encoding="utf-8", xml_declaration=True)
            try:
                design.read_svg(copied_path, native, account, selected)
            except AssertionError as error:
                last = traceback.extract_tb(error.__traceback__)[-1]
                assert Path(last.filename).name == "design.py"
                assert expected_check in (last.line or ""), (name, expected_check, last.line)
                mutation_results.append({"mutation": name, "source": filename,
                                         "changes": changes, "rejected": True,
                                         "rejecting_check": last.line})
            else:
                raise AssertionError(f"Mutation was accepted: {name}")
    assert hashes_before == {filename: digest(case[0]) for filename, case in cases.items()}
    result = {
        "input_sha256": digest(inputs_path),
        "engine_sha256": digest(root / "design.py"),
        "evidence_sha256": digest(evidence_path),
        "export_checker_sha256": digest(Path(__file__)),
        "scope": "Four submitted SVGs and four specified export-binding mutations; no general SVG-security or layout guarantee.",
        "generator_called": False,
        "original_exports_unchanged": True,
        "baseline_readings": baseline,
        "mutation_checks": mutation_results,
        "all_checks_passed": True,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n")
    return {"exports_checked": len(baseline), "mutations_rejected": len(mutation_results),
            "normal_display_arrows": ordinary["display_arrows_used"],
            "changed_display_arrows": changed["display_arrows_used"],
            "changed_native_word": changed["native_word_recovered"],
            "all_checks_passed": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--out", type=Path)
    arguments = parser.parse_args()
    destination = arguments.out or arguments.root / "generated" / "export_checks.json"
    print(json.dumps(run(arguments.root, destination), indent=2))
