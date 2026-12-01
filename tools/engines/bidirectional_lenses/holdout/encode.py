"""Post-freeze declarative encoder for two-state deterministic automata.

The compiler, browser, symmetry analysis, provenance and checker are unchanged.
This file produces only source data and generic SVG scenes.
"""

from datetime import datetime
import hashlib
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FREEZE_SHA = "53f6fc74123e944b99dc4c6fe0b9b8a234572c49748a798aa89d93a481ee1d59"
WORDS = ["", "a", "b", "aa", "ab", "ba", "bb"]
TRANSITIONS = [(0, "a"), (0, "b"), (1, "a"), (1, "b")]
MARKS = [f"transition:{state}:{letter}" for state, letter in TRANSITIONS] + ["accept:0", "accept:1"]
OBS_MARKS = ["word:" + (word or "epsilon") for word in WORDS]
ROUTES = {
    (0, "a", 0): ("M 92 114 C 5 15 5 120 85 130", 37, 62, "85,130 75,124 75,134"),
    (0, "b", 0): ("M 92 146 C 5 245 5 140 85 130", 37, 205, "85,130 75,124 75,134"),
    (0, "a", 1): ("M 121 118 Q 180 45 239 118", 178, 76, "239,118 230,114 236,109"),
    (0, "b", 1): ("M 124 126 Q 180 85 236 126", 178, 110, "236,126 226,122 231,117"),
    (1, "a", 0): ("M 239 142 Q 180 215 121 142", 178, 191, "121,142 130,146 124,151"),
    (1, "b", 0): ("M 236 134 Q 180 175 124 134", 178, 160, "124,134 134,138 129,143"),
    (1, "a", 1): ("M 268 114 C 355 15 355 120 275 130", 315, 62, "275,130 285,124 285,134"),
    (1, "b", 1): ("M 268 146 C 355 245 355 140 275 130", 315, 205, "275,130 285,124 285,134"),
}


def verify_freeze():
    raw = (ROOT / "freeze-manifest.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != FREEZE_SHA:
        raise ValueError("The attempt-2 freeze manifest changed")
    manifest = json.loads(raw)
    for relative, expected in manifest["files"].items():
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise ValueError("Frozen file changed: " + relative)
    selection = json.loads((ROOT / "holdout/selection.json").read_text())
    if selection["freeze_manifest_sha256"] != FREEZE_SHA or datetime.fromisoformat(selection["selected_utc"]) <= datetime.fromisoformat(manifest["created_utc"]):
        raise ValueError("Selection must follow this freeze")
    return len(manifest["files"])


def sid(bits):
    return "dfa_" + "".join(str(bit) for bit in bits)


def syntax(bits):
    delta = dict(zip(TRANSITIONS, bits[:4]))
    accepting = {q for q in (0, 1) if bits[4 + q]}
    run = {"": 0}
    for word in WORDS[1:]:
        run[word] = delta[run[word[:-1]], word[-1]]
    acceptance = [run[word] in accepting for word in WORDS]
    values = [
        {"start": 0, "transitions": [[q, letter, delta[q, letter]] for q, letter in TRANSITIONS], "accepting": sorted(accepting)},
        {"rows": [[delta[0, "a"], delta[0, "b"], 0 in accepting], [delta[1, "a"], delta[1, "b"], 1 in accepting]]},
        {"accepted": [word for word, accepted in zip(WORDS, acceptance) if accepted]},
    ]
    fields = {f"transition:{q}:{letter}": delta[q, letter] for q, letter in TRANSITIONS}
    fields.update({f"accept:{q}": q in accepting for q in (0, 1)})
    observations = [fields, dict(fields), dict(zip(OBS_MARKS, acceptance))]
    return values, observations, acceptance


def text_node(text, x, y, mark=None, **extra):
    node = {"tag": "text", "text": text,
            "attrs": {"x": x, "y": y, "fill": "#334155", "font-size": "13"}, **extra}
    if mark is not None:
        node["mark"] = mark
    return node


def automaton_scene(bits):
    nodes = [text_node("Two states, start q0; letters a and b", 16, 24),
             {"tag": "line", "attrs": {"x1": 55, "y1": 130, "x2": 83, "y2": 130, "stroke": "#64748b", "stroke-width": "2"}},
             {"tag": "polygon", "attrs": {"points": "83,130 75,125 75,135", "fill": "#64748b"}}]
    for i, (source, letter) in enumerate(TRANSITIONS):
        target = bits[i]
        mark = f"transition:{source}:{letter}"
        route, x, y, arrow = ROUTES[source, letter, target]
        nodes.extend([
            {"tag": "path", "role": "transition", "source": source, "letter": letter, "target": target, "mark": mark,
             "attrs": {"d": route, "fill": "none", "stroke": "#2563eb" if letter == "a" else "#0f766e", "stroke-width": "2.2"}},
            {"tag": "polygon", "mark": mark, "attrs": {"points": arrow, "fill": "#2563eb" if letter == "a" else "#0f766e"}},
            text_node(letter, x, y, mark),
        ])
    for state in (0, 1):
        nodes.append({"tag": "circle", "role": "acceptance", "state": state, "mark": f"accept:{state}",
                      "attrs": {"cx": 105 + 150 * state, "cy": 130, "r": 21, "fill": "#dbeafe" if bits[4 + state] else "#f8fafc", "stroke": "#0f172a", "stroke-width": "2"}})
        if bits[4 + state]:
            nodes.append({"tag": "circle", "role": "acceptance_ring", "state": state, "mark": f"accept:{state}",
                          "attrs": {"cx": 105 + 150 * state, "cy": 130, "r": 16, "fill": "none", "stroke": "#0f172a", "stroke-width": "1.3"}})
        nodes.append(text_node("q" + str(state), 97 + 150 * state, 135, f"accept:{state}"))
    nodes.extend([text_node("Double ring = accepting state", 16, 260),
                  text_node("Hover a transition or accepting-state mark", 16, 281)])
    return {"width": 360, "height": 300, "nodes": nodes}


def table_scene(bits):
    nodes = [text_node("Deterministic transition and acceptance table", 10, 27)]
    for j, label in enumerate(("state", "a", "b", "accept?")):
        nodes.append(text_node(label, 26 + 82 * j, 73))
    for state in (0, 1):
        y = 112 + 66 * state
        nodes.append(text_node("q" + str(state), 27, y + 16))
        for column in range(3):
            i = 2 * state + column if column < 2 else 4 + state
            mark = MARKS[i]
            x = 96 + 82 * column
            value = "q" + str(bits[i]) if column < 2 else "yes" if bits[i] else "no"
            nodes.extend([
                {"tag": "rect", "mark": mark, "attrs": {"x": x, "y": y - 7, "width": 68, "height": 37, "rx": 5, "fill": "#eff6ff", "stroke": "#cbd5e1"}},
                text_node(value, x + 18, y + 16, mark, role="table_value"),
            ])
    nodes.extend([text_node("A cell edit changes one transition or flag.", 12, 257),
                  text_node("The graph and table identify the same machine.", 12, 280)])
    return {"width": 360, "height": 300, "nodes": nodes}


def observation_scene(target):
    accepted = set(target["accepted"])
    nodes = [text_node("Accepted words: length at most 2", 12, 25)]
    for i, word in enumerate(WORDS):
        y, mark = 57 + 28 * i, OBS_MARKS[i]
        nodes.extend([
            {"tag": "rect", "mark": mark, "attrs": {"x": 14, "y": y - 17, "width": 330, "height": 25, "rx": 4,
                                                       "fill": "#dbeafe" if word in accepted else "#f1f5f9", "stroke": "none"}},
            text_node(word or "epsilon", 25, y, mark, role="word_label"),
            text_node("accepted" if word in accepted else "rejected", 198, y, mark, role="word_value"),
        ])
    nodes.extend([text_node("Finite observations, not an assumed full language.", 12, 269),
                  text_node("Some local vectors need more than two states.", 12, 289)])
    return {"width": 360, "height": 300, "nodes": nodes}


def build_source():
    assignments = list(product((0, 1), repeat=6))
    states = []
    accepted = {}
    by_bits = {}
    for bits in assignments:
        values, observations, signature = syntax(bits)
        record = {"id": sid(bits), "label": "delta=" + "".join(map(str, bits[:4])) + "; accept=" + "".join(map(str, bits[4:])),
                  "views": values, "features": observations, "metric": list(bits)}
        states.append(record)
        by_bits[bits] = record
        accepted[bits] = signature
    targets = [[s["views"][i] for s in states] for i in (0, 1)]
    targets.append([{"accepted": [word for word, bit in zip(WORDS, pattern) if bit]} for pattern in product((False, True), repeat=7)])
    panes = [
        {"id": "automaton", "label": "Labeled two-state automaton", "kind": "automaton", "marks": MARKS,
         "targets": targets[0], "scenes": [automaton_scene(bits) for bits in assignments]},
        {"id": "table", "label": "Transition / acceptance table", "kind": "automaton_table", "marks": list(MARKS),
         "targets": targets[1], "scenes": [table_scene(bits) for bits in assignments]},
        {"id": "observations", "label": "Accepted words through length 2", "kind": "word_observations", "marks": OBS_MARKS,
         "targets": targets[2], "scenes": [observation_scene(target) for target in targets[2]]},
    ]
    actions = []
    for interchange in (False, True):
        name = "swap_alphabet" if interchange else "identity"
        transformed = {bits: (bits[1], bits[0], bits[3], bits[2], bits[4], bits[5]) if interchange else bits for bits in assignments}
        view_action = [[[by_bits[bits]["views"][pane], by_bits[transformed[bits]]["views"][pane]] for bits in assignments] for pane in (0, 1)]
        pairs = []
        for target in targets[2]:
            renamed = {"".join("b" if ch == "a" else "a" for ch in word) if interchange else word for word in target["accepted"]}
            pairs.append([target, {"accepted": [word for word in WORDS if word in renamed]}])
        view_action.append(pairs)
        fields = {mark: mark for mark in MARKS}
        word_fields = {mark: mark for mark in OBS_MARKS}
        if interchange:
            for state, letter in TRANSITIONS:
                fields[f"transition:{state}:{letter}"] = f"transition:{state}:{'b' if letter == 'a' else 'a'}"
            for word, mark in zip(WORDS, OBS_MARKS):
                renamed = "".join("b" if ch == "a" else "a" for ch in word)
                word_fields[mark] = "word:" + (renamed or "epsilon")
        actions.append({"id": name, "stateAction": {sid(bits): sid(transformed[bits]) for bits in assignments},
                        "viewAction": view_action, "markAction": [fields, dict(fields), word_fields]})
    interventions = []
    for pane in range(3):
        for before in assignments:
            if pane < 2:
                neighbors = []
                for coordinate in range(6):
                    changed = list(before)
                    changed[coordinate] = 1 - changed[coordinate]
                    neighbors.append(tuple(changed))
                neighbors.sort()
            else:
                neighbors = [after for after in assignments if sum(x != y for x, y in zip(accepted[before], accepted[after])) == 1]
            interventions.extend({"pane": pane, "from": sid(before), "to": sid(after)} for after in neighbors)
    realized = {tuple(signature) for signature in accepted.values()}
    diagnostics = []
    for target in targets[2]:
        requested = [word in target["accepted"] for word in WORDS]
        if tuple(requested) in realized:
            continue
        rejection_indices = []
        for bits in assignments:
            index = next(i for i, (actual, desired) in enumerate(zip(accepted[bits], requested)) if actual != desired)
            rejection_indices.append(index)
        diagnostics.append({"pane": 2, "target": target, "law": "two_state_observation_realizability",
                            "witness": {"kind": "exhaustive_transition_acceptance_assignments", "automata": 64,
                                        "assignment_order": "000000..111111", "first_mismatch_word_indices": rejection_indices}})
    laws = [
        {"id": "native_dfa_grammar", "kind": "pane_grammar", "pane": 0, "description": "A total binary-letter transition function on two labeled states with start q0 and arbitrary accepting flags."},
        {"id": "native_transition_table_grammar", "kind": "pane_grammar", "pane": 1, "description": "Each transition cell names q0 or q1; each accepting-state cell is Boolean."},
        {"id": "finite_word_observation_grammar", "kind": "pane_grammar", "pane": 2, "description": "Any subset of the seven words of length at most two is locally legal."},
        {"id": "dfa_table_identity", "kind": "projection_membership", "panes": [0, 1], "description": "Graph and table specify exactly the same transition function and accepting flags."},
        {"id": "table_observation_consistency", "kind": "projection_membership", "panes": [1, 2], "description": "The seven displayed acceptance bits equal evaluation of those words in the displayed machine."},
        {"id": "two_state_observation_realizability", "kind": "projection_membership", "panes": [2], "description": "At least one machine in the complete declared two-state family realizes the requested finite observations."},
    ]
    world = {"id": "holdout_dfa2_observations", "title": "Blind holdout: two-state automata / tables / finite word observations",
             "domain": "All 64 deterministic two-state automata over {a,b}, start q0; 128 locally legal accepted-word vectors through length 2. Full-language comparison is a separate verified property of this exact finite family.",
             "panes": panes, "states": states, "distance": {"kind": "hamming"}, "group": actions,
             "interventions": interventions, "diagnostics": diagnostics, "laws": laws,
             "mathematics": {"kind": "dfa2_binary_observation_v1", "states": [0, 1], "alphabet": ["a", "b"], "start": 0,
                             "observed_words": WORDS, "maximum_observed_length": 2,
                             "selection_record_sha256": hashlib.sha256((ROOT / "holdout/selection.json").read_bytes()).hexdigest()}}
    return {"schema": "q73-source-v1", "worlds": [world], "lp_models": []}


if __name__ == "__main__":
    verified = verify_freeze()
    source = build_source()
    path = ROOT / "fixtures/holdout.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(source, sort_keys=True, indent=2) + "\n")
    if verify_freeze() != verified:
        raise ValueError("Freeze changed during encoding")
    world = source["worlds"][0]
    print(json.dumps({"status": "encoded", "fixture": str(path), "states": len(world["states"]),
                      "target_counts": [len(p["targets"]) for p in world["panes"]],
                      "diagnostics": len(world["diagnostics"]), "frozen_files_unchanged": verified}))
