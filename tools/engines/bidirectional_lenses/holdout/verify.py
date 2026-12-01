"""Independent, isolated replay of the attempt-2 automata holdout.

Only Python standard-library modules are imported. No encoder, compiler,
checker, engine, runtime, or sibling module is imported or executed.
"""

import argparse
import copy
from datetime import datetime
import hashlib
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_SHA = "53f6fc74123e944b99dc4c6fe0b9b8a234572c49748a798aa89d93a481ee1d59"
WORLD_ID = "holdout_dfa2_observations"
WORDS = ("", "a", "b", "aa", "ab", "ba", "bb")
FIELDS = ("transition:0:a", "transition:0:b", "transition:1:a", "transition:1:b", "accept:0", "accept:1")
WORD_MARKS = tuple("word:" + (word or "epsilon") for word in WORDS)
KINDS = ("unique_sync", "canonical_equivariant_lift", "ambiguous_multi_lift", "coupled_infeasible")
LAW_BINDINGS = {
    "native_dfa_grammar": {"kind": "pane_grammar", "pane": 0},
    "native_transition_table_grammar": {"kind": "pane_grammar", "pane": 1},
    "finite_word_observation_grammar": {"kind": "pane_grammar", "pane": 2},
    "dfa_table_identity": {"kind": "projection_membership", "panes": [0, 1]},
    "table_observation_consistency": {"kind": "projection_membership", "panes": [1, 2]},
    "two_state_observation_realizability": {"kind": "projection_membership", "panes": [2]},
}

# Fixed positions put q0 at (105,130) and q1 at (255,130).
# These exact route strings identify source, letter and endpoint independently
# of scene metadata. The graph is not claimed to be a planar graph drawing.
ROUTES = {
    (0, "a", 0): "M 92 114 C 5 15 5 120 85 130",
    (0, "b", 0): "M 92 146 C 5 245 5 140 85 130",
    (0, "a", 1): "M 121 118 Q 180 45 239 118",
    (0, "b", 1): "M 124 126 Q 180 85 236 126",
    (1, "a", 0): "M 239 142 Q 180 215 121 142",
    (1, "b", 0): "M 236 134 Q 180 175 124 134",
    (1, "a", 1): "M 268 114 C 355 15 355 120 275 130",
    (1, "b", 1): "M 268 146 C 355 245 355 140 275 130",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def same(actual, expected, message):
    require(canonical(actual) == canonical(expected), message)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def read_json(path):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "Duplicate JSON key: " + key)
            result[key] = value
        return result
    return json.loads(Path(path).read_text(), object_pairs_hook=pairs)


def verify_freeze():
    path = ROOT / "freeze-manifest.json"
    require(hashlib.sha256(path.read_bytes()).hexdigest() == MANIFEST_SHA, "Attempt-2 manifest changed")
    manifest = read_json(path)
    for name, expected in manifest["files"].items():
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, "Frozen file changed: " + name)
    selection = read_json(ROOT / "holdout/selection.json")
    require(selection["attempt"] == 2 and selection["freeze_manifest_sha256"] == MANIFEST_SHA, "Selection pins the wrong freeze")
    require(datetime.fromisoformat(selection["selected_utc"]) > datetime.fromisoformat(manifest["created_utc"]), "Selection did not follow freeze")
    same(selection["observed_words"], list(WORDS), "Selected observation domain changed")
    return {"manifest_sha256": MANIFEST_SHA, "files": len(manifest["files"]),
            "created_utc": manifest["created_utc"], "selected_utc": selection["selected_utc"]}


def machine_id(bits):
    return "dfa_" + "".join(map(str, bits))


def swap(bits):
    return (bits[1], bits[0], bits[3], bits[2], bits[4], bits[5])


def transition(bits, state, letter):
    return bits[2 * state + (0 if letter == "a" else 1)]


def accepts(bits, word):
    state = 0
    for letter in word:
        state = transition(bits, state, letter)
    return bool(bits[4 + state])


def observed(bits):
    return tuple(accepts(bits, word) for word in WORDS)


def views(bits):
    return [
        {"start": 0, "transitions": [[state, letter, transition(bits, state, letter)] for state in (0, 1) for letter in ("a", "b")],
         "accepting": [state for state in (0, 1) if bits[4 + state]]},
        {"rows": [[bits[0], bits[1], bool(bits[4])], [bits[2], bits[3], bool(bits[5])]]},
        {"accepted": [word for word in WORDS if accepts(bits, word)]},
    ]


def features(bits):
    cells = {field: bits[i] if i < 4 else bool(bits[i]) for i, field in enumerate(FIELDS)}
    return [cells, dict(cells), {mark: accepts(bits, word) for mark, word in zip(WORD_MARKS, WORDS)}]


def machines():
    # Numeric binary expansion is independent of the encoder's Cartesian loop.
    return [tuple((number >> shift) & 1 for shift in range(5, -1, -1)) for number in range(64)]


def full_language_difference(left, right):
    """Breadth-first search of the product automaton returns a shortest witness."""
    queue, seen = [(0, 0, "")], {(0, 0)}
    for a, b, word in queue:
        if bool(left[4 + a]) != bool(right[4 + b]):
            return word
        for letter in ("a", "b"):
            pair = (transition(left, a, letter), transition(right, b, letter))
            if pair not in seen:
                seen.add(pair)
                queue.append((*pair, word + letter))
    return None


def group_action(data, machine_list):
    result = []
    for name, action in (("identity", lambda x: x), ("swap_alphabet", swap)):
        if name == "identity":
            target_maps = [[[v, v] for v in pane["targets"]] for pane in data["panes"]]
            mark_maps = [{mark: mark for mark in pane["marks"]} for pane in data["panes"]]
        else:
            target_maps = [[ [views(bits)[pane], views(action(bits))[pane]] for bits in machine_list] for pane in (0, 1)]
            target_maps.append([[target, {"accepted": [word for word in WORDS if word.translate(str.maketrans("ab", "ba")) in target["accepted"]]}]
                                for target in data["panes"][2]["targets"]])
            exchange = {field: field[:-1] + ("b" if field[-1] == "a" else "a") if field.startswith("transition:") else field for field in FIELDS}
            mark_maps = [exchange, dict(exchange), {mark: "word:" + (word.translate(str.maketrans("ab", "ba")) or "epsilon")
                                                     for mark, word in zip(WORD_MARKS, WORDS)}]
        result.append({"id": name, "stateAction": {machine_id(bits): machine_id(action(bits)) for bits in machine_list},
                       "viewAction": target_maps, "markAction": mark_maps})
    return result


def target_vectors(machine_list):
    targets = [[views(bits)[i] for bits in machine_list] for i in (0, 1)]
    targets.append([{"accepted": [word for word, bit in zip(WORDS, pattern) if bit]} for pattern in product((False, True), repeat=7)])
    return targets


def exact_interventions(machine_list):
    answer = []
    for pane in range(3):
        for before in machine_list:
            left = before if pane < 2 else observed(before)
            for after in machine_list:
                right = after if pane < 2 else observed(after)
                if sum(a != b for a, b in zip(left, right)) == 1:
                    answer.append({"pane": pane, "from": machine_id(before), "to": machine_id(after)})
    return answer


def exact_diagnostics(machine_list, targets):
    realized = {canonical(views(bits)[2]) for bits in machine_list}
    result = []
    for target in targets:
        if canonical(target) in realized:
            continue
        requested = set(target["accepted"])
        rejection_indices = []
        for bits in machine_list:
            index = next(i for i, word in enumerate(WORDS) if accepts(bits, word) != (word in requested))
            rejection_indices.append(index)
        result.append({"pane": 2, "target": target, "law": "two_state_observation_realizability",
                       "witness": {"kind": "exhaustive_transition_acceptance_assignments", "automata": 64,
                                   "assignment_order": "000000..111111", "first_mismatch_word_indices": rejection_indices}})
    return result


def check_scenes(world, machine_list):
    allowed = {"line", "rect", "circle", "path", "text", "polygon", "polyline"}
    checks = 0
    for pane, definition in enumerate(world["panes"]):
        require(len(definition["scenes"]) == len(definition["targets"]), "Scene completeness")
        for index, scene in enumerate(definition["scenes"]):
            require(scene["width"] == 360 and scene["height"] == 300, "Scene dimensions")
            nodes = scene["nodes"]
            require(all(node["tag"] in allowed for node in nodes), "Scene primitive whitelist")
            require(all("mark" not in node or node["mark"] in definition["marks"] for node in nodes), "Scene mark scope")
            if pane == 0:
                bits = machine_list[index]
                routes = [node for node in nodes if node.get("role") == "transition"]
                require(len(routes) == 4, "Four displayed DFA transitions")
                expected = {(state, letter, transition(bits, state, letter)) for state in (0, 1) for letter in ("a", "b")}
                require({(node["source"], node["letter"], node["target"]) for node in routes} == expected, "Displayed transition relation")
                for node in routes:
                    triple = (node["source"], node["letter"], node["target"])
                    require(node["tag"] == "path" and node["attrs"]["d"] == ROUTES[triple], "Displayed transition route")
                    require(node["mark"] == f"transition:{triple[0]}:{triple[1]}", "Transition route mark")
                circles = [node for node in nodes if node.get("role") == "acceptance"]
                require(len(circles) == 2 and {node["state"] for node in circles} == {0, 1}, "Displayed acceptance states")
                for node in circles:
                    state = node["state"]
                    require(node["tag"] == "circle" and node["mark"] == f"accept:{state}", "Acceptance mark")
                    require(node["attrs"]["fill"] == ("#dbeafe" if bits[4 + state] else "#f8fafc"), "Displayed accepting-state fill")
                    require(node["attrs"]["cx"] == 105 + 150 * state and node["attrs"]["cy"] == 130, "State coordinates")
                rings = [node for node in nodes if node.get("role") == "acceptance_ring"]
                require({node["state"] for node in rings} == {q for q in (0, 1) if bits[4 + q]}, "Displayed accepting-state rings")
            elif pane == 1:
                bits = machine_list[index]
                cells = [node for node in nodes if node.get("role") == "table_value"]
                expected = {field: "q" + str(bits[i]) if i < 4 else "yes" if bits[i] else "no" for i, field in enumerate(FIELDS)}
                require(len(cells) == 6 and {node["mark"]: node["text"] for node in cells} == expected, "Displayed transition/acceptance table")
            else:
                accepted = set(definition["targets"][index]["accepted"])
                values = [node for node in nodes if node.get("role") == "word_value"]
                labels = [node for node in nodes if node.get("role") == "word_label"]
                require(len(values) == len(labels) == 7, "Seven displayed finite word observations")
                require({node["mark"]: node["text"] for node in values} == {mark: "accepted" if word in accepted else "rejected" for mark, word in zip(WORD_MARKS, WORDS)}, "Displayed word acceptance")
                require({node["mark"]: node["text"] for node in labels} == {mark: word or "epsilon" for mark, word in zip(WORD_MARKS, WORDS)}, "Displayed word identities")
            checks += 1
    return checks


def validate_fixture(source):
    require(source["schema"] == "q73-source-v1" and len(source["worlds"]) == 1 and source.get("lp_models", []) == [], "Holdout source envelope")
    world = source["worlds"][0]
    require(world["id"] == WORLD_ID and len(world["panes"]) == 3, "Holdout identity/arity")
    machine_list = machines()
    expected_states = {machine_id(bits): {"views": views(bits), "features": features(bits), "metric": list(bits)} for bits in machine_list}
    require(len(world["states"]) == 64 and {s["id"] for s in world["states"]} == set(expected_states), "Complete 64-machine domain")
    for state in world["states"]:
        same({key: state[key] for key in ("views", "features", "metric")}, expected_states[state["id"]], "Mathematical state/observation/metric: " + state["id"])
    expected_targets = target_vectors(machine_list)
    for i, pane in enumerate(world["panes"]):
        same(pane["marks"], list(FIELDS if i < 2 else WORD_MARKS), "Native semantic marks")
        same(pane["targets"], expected_targets[i], "Exact native target grammar")
    same(world["distance"], {"kind": "hamming"}, "Declared exact metric")
    same(world["group"], group_action(world, machine_list), "Full C2 mathematical action")
    same(world["interventions"], exact_interventions(machine_list), "Exact fixed-complement interventions")
    same(world["diagnostics"], exact_diagnostics(machine_list, expected_targets[2]), "Exhaustive infeasibility witnesses")
    require(len(world["laws"]) == len(LAW_BINDINGS) and {law["id"] for law in world["laws"]} == set(LAW_BINDINGS), "Known holdout law-ID set")
    for law in world["laws"]:
        same({key: law[key] for key in ("kind", "pane", "panes") if key in law}, LAW_BINDINGS[law["id"]], "Holdout law binding")
    require("edits" not in world and "lift_transitions" not in world, "Complete local edit and fiber domains")
    mathematical = world["mathematics"]
    require(mathematical["kind"] == "dfa2_binary_observation_v1", "Fresh mathematical descriptor")
    same(mathematical["observed_words"], list(WORDS), "Explicit finite truncation")
    require(mathematical["selection_record_sha256"] == hashlib.sha256((ROOT / "holdout/selection.json").read_bytes()).hexdigest(), "Selection record digest")
    scene_checks = check_scenes(world, machine_list)
    discrepancy, equivalent_pairs = None, 0
    for left in machine_list:
        for right in machine_list:
            witness = full_language_difference(left, right)
            equivalent = witness is None
            equivalent_pairs += equivalent
            if (observed(left) == observed(right)) != equivalent and discrepancy is None:
                discrepancy = {"left": machine_id(left), "right": machine_id(right), "distinguishing_word": witness}
    summary = {"states": 64, "target_counts": [64, 64, 128], "realized_observations": len({observed(x) for x in machine_list}),
               "infeasible_observations": len(world["diagnostics"]), "group_order": 2, "scenes_checked": scene_checks,
               "interventions": len(world["interventions"]), "full_language_pairs_checked": 4096,
               "full_language_equivalent_pairs": equivalent_pairs,
               "finite_observation_equivalence_equals_full_language_equivalence": discrepancy is None,
               "finite_vs_full_counterexample": discrepancy}
    return world, machine_list, summary


def derive_certificate(world, machine_list):
    """Direct exhaustive formulas over the independently reconstructed machines."""
    ids = [machine_id(bits) for bits in machine_list]
    byid = dict(zip(ids, machine_list))
    projections = {sid: [canonical(value) for value in views(bits)] for sid, bits in byid.items()}
    observations = {sid: features(bits) for sid, bits in byid.items()}
    targets = [[canonical(value) for value in pane["targets"]] for pane in world["panes"]]
    view_indices = {sid: [targets[p].index(value) for p, value in enumerate(row)] for sid, row in projections.items()}
    fibers = [[[sid for sid in ids if projections[sid][pane] == value] for value in values] for pane, values in enumerate(targets)]
    swapped = {sid: machine_id(swap(bits)) for sid, bits in byid.items()}
    distances = {(a, b): sum(x != y for x, y in zip(byid[a], byid[b])) for a in ids for b in ids}
    group = group_action(world, machine_list)
    maps = [{canonical(a): canonical(b) for a, b in pairs} for pairs in group[1]["viewAction"]]
    diagnostics = {(d["pane"], canonical(d["target"])): d for d in world["diagnostics"]}
    updates, selection = [], {}
    for sid in ids:
        for pane, values in enumerate(targets):
            for ti, value in enumerate(values):
                fiber = fibers[pane][ti]
                fixed_query = swapped[sid] == sid and maps[pane][value] == value
                minimum = min((distances[sid, t] for t in fiber), default=None)
                minimizers = [t for t in fiber if distances[sid, t] == minimum]
                fixed_fiber = [t for t in fiber if not fixed_query or swapped[t] == t]
                fixed_min = [t for t in minimizers if t in fixed_fiber]
                selected = None
                if not fiber:
                    kind, reason = "coupled_infeasible", "empty_admissible_fiber"
                elif len(fiber) == 1:
                    kind, reason, selected = "unique_sync", "singleton_fiber", fiber[0]
                elif len(fixed_min) == 1:
                    kind, reason, selected = "canonical_equivariant_lift", "unique_fixed_minimizer", fixed_min[0]
                else:
                    kind, reason = "ambiguous_multi_lift", "no_fixed_minimizer" if not fixed_min else "multiple_fixed_minimizers"
                infeasibility = None
                if not fiber:
                    infeasibility = {"law": "admissible_joint_state", "raw_fiber_size": 0, "excluded_states": ids,
                                     "domain_diagnostic": diagnostics[(pane, value)]}
                row = {"source": sid, "pane": pane, "target_index": ti, "classification": kind, "reason": reason,
                       "raw_fiber": fiber, "fiber": fiber, "fiber_size": len(fiber),
                       "minimum_distance": None if minimum is None else str(minimum), "minimizers": minimizers,
                       "stabilizer": ["identity", "swap_alphabet"] if fixed_query else ["identity"],
                       "fixed_fiber": fixed_fiber, "fixed_minimizers": fixed_min, "selected": selected,
                       "equivariant_minimum_obstructed": bool(fiber and not fixed_min),
                       "equivariant_any_lift_obstructed": bool(fiber and not fixed_fiber),
                       "obstruction": [{"candidate": t, "symmetry": "swap_alphabet", "image": swapped[t]} for t in minimizers] if fiber and not fixed_min else [],
                       "infeasibility": infeasibility}
                updates.append(row)
                selection[sid, pane, ti] = selected
    lenses = []
    for pane, values in enumerate(targets):
        counterexample, checked, undefined = None, 0, 0
        for sid in ids:
            for a in range(len(values)):
                first = selection[sid, pane, a]
                for b in range(len(values)):
                    direct = selection[sid, pane, b]
                    sequential = selection[first, pane, b] if first is not None else None
                    if first is None or direct is None or sequential is None:
                        undefined += 1
                    else:
                        checked += 1
                        if sequential != direct and counterexample is None:
                            counterexample = {"source": sid, "first_target": a, "last_target": b, "first_result": first,
                                              "sequential_result": sequential, "direct_result": direct}
        sizes = [len(fiber) for fiber in fibers[pane]]
        unequal = next(([a, b] for a in range(len(sizes)) for b in range(a + 1, len(sizes)) if sizes[a] != sizes[b]), None)
        lenses.append({"pane": pane, "total": all(selection[sid, pane, ti] is not None for sid in ids for ti in range(len(values))),
                       "PutGet": all(selected is None or view_indices[selected][pane] == ti for (sid, p, ti), selected in selection.items() if p == pane),
                       "GetPut": all(selection[sid, pane, view_indices[sid][pane]] == sid for sid in ids),
                       "PutPut": counterexample is None, "putput_checked": checked, "putput_undefined": undefined,
                       "putput_counterexample": counterexample, "fiber_sizes": sizes,
                       "total_set_lens_exists": min(sizes) > 0 and len(set(sizes)) == 1,
                       "unequal_fiber_witness": unequal, "scope": "full Cartesian update domain"})
    relation = {tuple(row) for row in projections.values()}
    ledger = []
    for pane, values in enumerate(targets):
        bad, missing = [], []
        for sid in ids:
            for ti, value in enumerate(values):
                row = list(projections[sid]); row[pane] = value
                if tuple(row) not in relation:
                    bad.append({"source": sid, "target_index": ti})
                if not fibers[pane][ti]:
                    missing.append({"source": sid, "target_index": ti})
        ledger.append({"pane": pane, "raw_coupling_tier": "E" if bad else "A", "legal_raw_edits": len(ids) * len(values),
                       "raw_coupling_violations": len(bad), "raw_counterexample": bad[0] if bad else None,
                       "every_target_liftable": not missing, "infeasible_edits": len(missing),
                       "infeasible_counterexample": missing[0] if missing else None})
    law_ledger = []
    for law in world["laws"]:
        scope = [law["pane"]] if law["kind"] == "pane_grammar" else law["panes"]
        allowed = {tuple(row[p] for p in scope) for row in projections.values()}
        directions = []
        for pane, values in enumerate(targets):
            violations = []
            if law["kind"] != "pane_grammar":
                for sid in ids:
                    for ti, value in enumerate(values):
                        row = list(projections[sid]); row[pane] = value
                        if tuple(row[p] for p in scope) not in allowed:
                            violations.append({"source": sid, "target_index": ti})
            directions.append({"pane": pane, "raw_tier": "E" if violations else "A", "violations": len(violations),
                               "counterexample": violations[0] if violations else None})
        law_ledger.append({"id": law["id"], "kind": law["kind"], "description": law.get("description", law["id"]),
                           "panes": directions, "coupled_tier": "A" if law["kind"] == "pane_grammar" else "E"})
    interventions = {}
    for edit in exact_interventions(machine_list):
        interventions.setdefault((edit["from"], edit["pane"]), []).append(edit["to"])
    dependencies = []
    for sid in ids:
        for pane, definition in enumerate(world["panes"]):
            for mark in sorted(definition["marks"]):
                for mode in ("strict", "anchored"):
                    alternatives = [tid for tid in interventions.get((sid, pane), []) if observations[sid][pane][mark] != observations[tid][pane][mark]]
                    target_marks, witnesses = {}, {}
                    for other, other_definition in enumerate(world["panes"]):
                        if other == pane:
                            continue
                        marks = {}
                        for tid in alternatives:
                            for target_mark in sorted(other_definition["marks"]):
                                if observations[sid][other][target_mark] != observations[tid][other][target_mark] and target_mark not in marks:
                                    marks[target_mark] = {"from": sid, "to": tid, "source_support": [mark]}
                        target_marks[str(other)] = sorted(marks)
                        witnesses[str(other)] = marks
                    dependencies.append({"source": sid, "pane": pane, "mark": mark, "mode": mode,
                                         "perturbation_count": len(alternatives), "vacuous": not alternatives,
                                         "targets": target_marks, "witnesses": witnesses})
    return {"id": WORLD_ID, "source_sha256": digest(world), "states": 64,
            "classification_counts": {kind: sum(row["classification"] == kind for row in updates) for kind in KINDS},
            "updates": updates, "lenses": lenses,
            "absorption": {"law": "joint_view_tuple_membership", "panes": ledger, "certified_update_tier": "E",
                           "reason": "This implementation uses an external finite relation guard."},
            "dependencies": dependencies, "law_ledger": law_ledger}


def negative_controls(source, expected):
    rejected = []
    for name, mutate in (
        ("missing_machine", lambda w: w["states"].pop()),
        ("false_observation", lambda w: w["states"][0]["features"][2].__setitem__("word:a", True)),
        ("false_alphabet_action", lambda w: w["group"][1]["stateAction"].__setitem__("dfa_000000", "dfa_111111")),
        ("false_infeasibility_witness", lambda w: w["diagnostics"][0]["witness"]["first_mismatch_word_indices"].__setitem__(0, 0)),
        ("false_law_binding", lambda w: w["laws"][-1].update({"kind": "pane_grammar", "pane": 2})),
    ):
        forged = copy.deepcopy(source)
        mutate(forged["worlds"][0])
        try:
            validate_fixture(forged)
        except ValueError:
            rejected.append(name)
        else:
            raise ValueError("Negative control accepted: " + name)
    for name, mutate in (
        ("forged_sync", lambda c: c["updates"][0].__setitem__("selected", "dfa_111111")),
        ("broken_lens_claim", lambda c: c["lenses"][0].__setitem__("GetPut", False)),
        ("fake_dependency", lambda c: c["dependencies"][0]["targets"].__setitem__("1", [])),
    ):
        forged = copy.deepcopy(expected)
        mutate(forged)
        try:
            same(forged, expected, "forged certificate")
        except ValueError:
            rejected.append(name)
        else:
            raise ValueError("Negative certificate control accepted: " + name)
    return rejected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", default=str(ROOT / "fixtures/holdout.json"))
    parser.add_argument("--certificate", default=str(ROOT / "certificates/all.cert.json"))
    parser.add_argument("--no-certificate", action="store_true")
    parser.add_argument("--self-test", action="store_true", help="Compatibility alias: negative controls always run")
    args = parser.parse_args()
    before = verify_freeze()
    path = Path(args.fixture)
    require(path.exists(), "Holdout fixture must exist; independent verifier was written before its encoder")
    source = read_json(path)
    world, machine_list, summary = validate_fixture(source)
    expected = derive_certificate(world, machine_list)
    certificate_checked = False
    if not args.no_certificate and Path(args.certificate).exists():
        certificate = read_json(args.certificate)
        candidates = [item for item in certificate["worlds"] if item["id"] == WORLD_ID]
        require(len(candidates) == 1, "Compiler certificate lacks exactly one holdout result")
        same(candidates[0], expected, "Independent mathematical certificate replay")
        certificate_checked = True
    negatives = negative_controls(source, expected)
    after = verify_freeze()
    same(after, before, "Freeze changed during independent verification")
    summary.update({"status": "passed", "freeze": after, "certificate_checked": certificate_checked,
                    "classification_counts": expected["classification_counts"], "updates_checked": len(expected["updates"]),
                    "dependency_queries_checked": len(expected["dependencies"]), "lens_results": expected["lenses"],
                    "vacuous_dependency_queries": sum(row["vacuous"] for row in expected["dependencies"]),
                    "nonempty_dependency_queries": sum(any(row["targets"].values()) for row in expected["dependencies"]),
                    "dependency_target_mark_incidences": sum(sum(len(marks) for marks in row["targets"].values()) for row in expected["dependencies"]),
                    "equivariant_minimum_obstructions": sum(row["equivariant_minimum_obstructed"] for row in expected["updates"]),
                    "equivariant_any_lift_obstructions": sum(row["equivariant_any_lift_obstructed"] for row in expected["updates"]),
                    "interventions_by_pane": [sum(edit["pane"] == pane for edit in world["interventions"]) for pane in range(3)],
                    "law_ledger": expected["law_ledger"], "negative_controls_rejected": negatives,
                    "scope": "Complete declared two-state family and all length-at-most-two observation targets; infinite-language comparison reported separately."})
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
