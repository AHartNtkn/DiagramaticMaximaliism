"""Develop a finite command subject before the designer chooses a reading."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

if __package__:
    from .engines.action_views.discover import discover, load_json, verify
else:
    from engines.action_views.discover import discover, load_json, verify


ENGINE = Path(__file__).resolve().parent / "engines" / "action_views"


def _save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _native(script, *args):
    run = subprocess.run([sys.executable, str(ENGINE / script), *map(str, args)],
                         capture_output=True, text=True)
    if run.returncode:
        raise ValueError(run.stderr.strip() or f"{script} failed")
    return run.stdout


def _observed_image(certificate):
    """Show an ambiguous image if there is one, otherwise a moving image if possible."""
    samples = ((profile["coordinates"][0], row) for profile in certificate["profiles"]
               if len(profile["coordinates"]) == 1 for row in profile["classes"])
    total = len(certificate["effects"])
    return max(samples, key=lambda sample: (1 < len(sample[1]["effects"]) < total,
                                            len(sample[1]["effects"]) > 1,
                                            sample[0] != sample[1]["values"][0],
                                            -len(sample[1]["effects"])))


def _histories(source, cert):
    """Find two words with the same effect via a non-tree append edge."""
    best = None
    for effect in cert["effects"]:
        for i, command in enumerate(source["commands"]):
            target = cert["append_command"][effect["id"]][i]
            extended = effect["shortest_word"] + [command["name"]]
            shortest = cert["effects"][target]["shortest_word"]
            length = len(shortest) + len(extended)
            if shortest and shortest[:-1] == extended[:-1]:
                continue
            if best is None or length < best[0]:
                best = length, target, (shortest, extended)
    if best is None:
        return {"effect": cert["identity"], "examples": [{"history": [], "undo_prefix": None}]}
    _, target, words = best
    return {"effect": target, "examples": [
        {"history": w, "undo_prefix": w[:-1] if w else None} for w in words
    ]}


def build(brief_path: Path, directory: Path, previous: Path | None = None) -> dict:
    source = load_json(brief_path)
    cert = discover(source)
    checked = verify(source, cert)
    states = source["states"]
    snapshot = directory / "action-source.json"
    certificate = directory / "action-certificate.json"
    _save(snapshot, source)
    _save(certificate, cert)
    _native("render.py", snapshot, certificate, directory / "views.md")

    start, observation = _observed_image(cert)
    output = observation["values"][0]
    compatible = observation["effects"]
    svg = directory / "selection.svg"
    selected = json.loads(_native("selection.py", snapshot, certificate,
                                  f"--start={states[start]}", f"--output-state={states[output]}",
                                  "--svg", svg))
    if [r["effect"] for r in selected["execution_rows"]] != compatible:
        raise ValueError("Selected image disagrees with verified profile")
    whole = cert["effects"][compatible[0]]
    reading = {"start": states[start], "output": states[output], "compatible_effects": compatible}
    if len(compatible) > 1:
        other = cert["effects"][compatible[1]]
        x = next(i for i, (a, b) in enumerate(zip(whole["table"], other["table"])) if a != b)
        reading["separation"] = {"start": states[x], "effects": [whole["id"], other["id"]],
                                 "outputs": [states[whole["table"][x]], states[other["table"][x]]]}
        observation_detail = (f"Starting at {states[start]!r} and seeing {states[output]!r} leaves "
                              f"{len(compatible)} possible effects. At {states[x]!r} two of them give "
                              f"{states[whole['table'][x]]!r} and {states[other['table'][x]]!r}.")
    else:
        observation_detail = (f"From {states[start]!r}, observing {states[output]!r} identifies effect "
                              f"e{whole['id']}. On this source every attainable single-state reading "
                              "identifies its whole effect.")
    histories = _histories(source, cert)
    history_examples = histories["examples"]
    if len(history_examples) == 2:
        a, b = history_examples
        history_detail = (f"The example streams {a['history']!r} and {b['history']!r} have the "
                          f"same effect e{histories['effect']}. Undo of an actual last command "
                          "needs the recorded stream or an equivalent prefix reference.")
    else:
        history_detail = "The empty stream is the only history, so there is no last command to undo."
    _save(directory / "action-readings.json",
          {"verification": checked, "selected_image": reading, "whole_effect": {
              "effect": whole["id"], "example_history": whole["shortest_word"],
              "images": [{"start": state, "output": states[y]} for state, y in zip(states, whole["table"])]
          }, "illustrative_histories": histories})

    claims = [
        {"id": "whole-effects", "label": "Predict the result from every starting state", "status": "covered",
         "detail": f"{checked['effects']} distinct whole effects are reachable. The table and arrow views "
                   "give every output and a shortest realizing stream for each effect.",
         "evidence": "views.md"},
        {"id": "selected-image", "label": "Read the outcome at one starting state", "status": "covered",
         "detail": observation_detail, "evidence": "selection.svg"},
        {"id": "actual-history", "label": "Recover the prefix before the last command",
         "status": "partial" if source["commands"] else "covered",
         "detail": history_detail, "evidence": "action-readings.json"},
        {"id": "reading-choice", "label": "Choose the question the display should answer", "status": "choice",
         "detail": ("Predict every starting state's endpoint, inspect one selected state, or supply a real "
                    "command stream to resume or undo its last step." if source["commands"] else
                    "Inspect all identity arrows or select the self-image of one named state."),
         "evidence": "action-readings.json"},
    ]
    if previous is not None and (previous / "action-source.json").is_file():
        old = load_json(previous / "action-source.json")
        same_source = old == source
        detail = ("The source is unchanged; the current choices were independently recomputed." if same_source
                  else "The command subject changed. The current effects, selection and history examples "
                       "were recomputed from the new tables.")
        claims.append({"id": "source-review", "label": "Check the current source", "status": "covered",
                       "detail": detail + " " + observation_detail, "evidence": "action-readings.json"})
    return {"claims": claims, "artifacts": ["selection.svg", "views.md", "action-readings.json"]}
