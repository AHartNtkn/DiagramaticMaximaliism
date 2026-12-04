"""Develop a finite symmetric relation into decision and shared-witness views."""

from __future__ import annotations

from html import escape
import importlib
from itertools import combinations
import math
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
layouts = importlib.import_module("docs.domain-problems.witness_layouts")

SIGNATURE = "symmetric_irreflexive_relation"
WITNESS = "derive_auxiliary_objects"
DECISION = "decide_adjacency"


def _normalize(path):
    raw = layouts.read_source(path)
    if not isinstance(raw, dict):
        raise ValueError("Supply a named finite symmetric relation.")
    if "subject" in raw:
        if raw.get("schema") != "dm.design/1" or set(raw) - {"schema", "subject", "task"}:
            raise ValueError("Expected a dm.design/1 relation brief with an optional task.")
        source, task = raw["subject"], raw.get("task")
    else:
        source = {k: v for k, v in raw.items() if k != "task"}
        task = raw.get("task")
    if not isinstance(source, dict):
        raise ValueError("The subject must specify states and a relation table.")
    source = dict(source)
    if "signature" in source:
        if "kind" in source:
            raise ValueError("Give one subject kind.")
        source["kind"] = source.pop("signature")
    if "unique_evidence" in source:
        unique = source.pop("unique_evidence")
        if type(unique) is not bool:
            raise ValueError("unique_evidence must be Boolean.")
        if task is None:
            task = {"kind": WITNESS, "unique_evidence": unique}
        elif (not isinstance(task, dict) or task.get("kind") != WITNESS
              or unique != task.get("unique_evidence", unique)):
            raise ValueError("The native witness requirement and the supplied task disagree.")
        else:
            task = {**task, "unique_evidence": unique}
    if task is not None:
        if not isinstance(task, dict) or task.get("kind") not in {WITNESS, DECISION}:
            raise ValueError("Choose derive_auxiliary_objects or decide_adjacency, or omit the task.")
        allowed = {"kind", "pair", "unique_evidence"} if task["kind"] == WITNESS else {"kind", "pair"}
        if set(task) - allowed:
            raise ValueError("Unrecognized relation task options: " + str(sorted(set(task) - allowed)))
    if source.get("kind") != SIGNATURE:
        raise ValueError("This relation route requires a symmetric irreflexive Boolean relation.")
    source.setdefault("name", "Finite relation")
    engine_task = {"kind": WITNESS}
    if task and "unique_evidence" in task:
        engine_task["unique_evidence"] = task["unique_evidence"]
    engine_brief = {"schema": "dm.design/1", "subject": source, "task": engine_task}
    spec = layouts.subject(engine_brief)
    layouts.validate_spec(spec)
    if task and "pair" in task:
        pair = task["pair"]
        if (not isinstance(pair, list) or len(pair) != 2
                or any(not isinstance(x, str) or x not in source["states"] for x in pair)):
            raise ValueError("Choose a named pair of states in this relation.")
    return engine_brief, task


def _pairs(source):
    states = source["states"]
    return {tuple(sorted((states[i], states[j]))): bool(source["matrix"][i][j])
            for i, j in combinations(range(len(states)), 2)}


def _source_table(source, path):
    names = [escape(s) for s in source["states"]]
    header = "".join(f'<th scope="col">{s}</th>' for s in names)
    rows = []
    for name, row in zip(names, source["matrix"]):
        cells = "".join(f"<td>{'yes' if answer else 'no'}</td>" for answer in row)
        rows.append(f'<tr><th scope="row">{name}</th>{cells}</tr>')
    path.write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>Adjacency table</title>'
        '<style>body{font:1rem system-ui;margin:2rem}table{border-collapse:collapse}'
        'th,td{border:1px solid #aaa;padding:.45rem;text-align:center}</style>'
        '<h1>Read adjacency</h1><p>Choose the row and column named by the two states.</p>'
        f'<table><caption>{escape(source["name"])}</caption><thead><tr><th>State</th>{header}'
        f'</tr></thead><tbody>{"".join(rows)}</tbody></table></html>\n', encoding="utf-8")


def _relation_review(previous, source, stats):
    present = _pairs(source)
    previous_pairs = _pairs(previous) if previous else {}
    compared = present.keys() & previous_pairs.keys()
    changed = [{"states": list(pair), "previous": previous_pairs[pair], "current": present[pair]}
               for pair in sorted(compared) if present[pair] != previous_pairs[pair]]
    stable = [list(pair) for pair in sorted(compared) if present[pair] == previous_pairs[pair]]
    return {"current": [{"states": list(pair), "related": value} for pair, value in sorted(present.items())],
            "unchanged": stable, "changed": changed,
            "new_pairs": [list(pair) for pair in sorted(present.keys() - previous_pairs.keys())],
            "removed_pairs": [list(pair) for pair in sorted(previous_pairs.keys() - present.keys())],
            "added_states": sorted(set(source["states"]) - set(previous["states"] if previous else [])),
            "removed_states": sorted(set(previous["states"] if previous else []) - set(source["states"])),
            "previous_resolution": stats.get("resolution")}


def _review_families(old_certificate, current):
    """Return the first failed clique edge of each previously used mark, in source names."""
    pairs = _pairs(current)
    old_states = old_certificate["source"]["states"]
    indices = {i for family in old_certificate["minimum_records"]["families"] for i in family}
    checked = []
    for index in sorted(indices):
        names = [old_states[p] for p in old_certificate["candidates"][index]["support"]]
        missing = [name for name in names if name not in current["states"]]
        failed = next((sorted(pair) for pair in combinations(names, 2)
                       if not pairs.get(tuple(sorted(pair)))), None)
        checked.append({"states": names, "still_a_clique": not missing and failed is None,
                        "absent_states": missing, "first_failed_pair": failed})
    return checked


def _galleries(bundle, certificate, resolution, previous_bundle):
    states = certificate["source"]["states"]
    result = {"state_legend": {f"s{i + 1}": s for i, s in enumerate(states)},
              "diagonal_rule": "A state is never related to itself.", "families": []}
    for i, family in enumerate(certificate["minimum_records"]["families"], 1):
        if not family:
            continue
        base = bundle / f"family-{i}"
        base.mkdir()
        expected = layouts.incidence(states, certificate["candidates"], family)
        incidence = {**expected, "resolution": resolution}
        layouts.write(base / "incidence.json", incidence)
        gallery = base / "gallery"
        if previous_bundle is None:
            layouts.dm("compare", base / "incidence.json", "--out", gallery)
        else:
            old_gallery = previous_bundle / base.name / "gallery"
            replay = layouts.read(old_gallery / "replay.json")
            if any(replay.get(key) != value for key, value in expected.items()):
                raise ValueError("The previous gallery does not depict the checked witness incidence.")
            # Carry the actual painted SVGs and port bindings into the current reader.
            # A change of resolution requires a new audit, even on identical geometry.
            imports = {label: str((old_gallery / svg).resolve()) for label, svg in replay["designs"].items()}
            with TemporaryDirectory() as tmp:
                source = Path(tmp) / "source.json"
                layouts.write(source, {**replay, "resolution": resolution, "designs": imports})
                layouts.dm("compare", source, "--out", gallery)
        views = layouts.read(gallery / "report.json")["designs"]
        result["families"].append({
            "gallery": f"family-{i}/gallery/index.html", "resolution": resolution,
            "designs": {name: layouts.native_readings(view, expected, certificate["source"]["matrix"])
                        for name, view in views.items()}})
    layouts.write(bundle / "readings.json", result)
    return result


def _claim(key, label, status, detail, evidence):
    return {"id": key, "label": label, "status": status, "detail": detail, "evidence": evidence}


def _selected_pair(directory, pair, purpose, comparison, facts):
    x, y = pair
    related = x != y and facts[tuple(sorted(pair))]
    readings = {}
    for name, design in comparison["designs"].items():
        for row in design["source_pairs"]:
            if sorted(comparison["states"][s] for s in row["states"]) != sorted(pair):
                continue
            if row["related"] is None:
                continue
            if row["related"] != related:
                raise ValueError("The selected reading disagrees with the named source pair.")
            representation = comparison["representations"][design["representation"]]
            if purpose == WITNESS and (representation["category"] == "direct"
                                       or related and not row["visible_common_marks"]):
                continue
            supports = representation["witness_supports"]
            readings[name] = {"reading": row, "gallery": "comparison/" + representation["gallery"],
                              "common_supports": [supports[int(mark[1:])-1] for mark in row["visible_common_marks"]]}
    answer = f"The native relation for {x!r} and {y!r} is {str(related).lower()}."
    if x == y:
        reason = "The false diagonal follows from irreflexivity."
    elif readings:
        reason = f"{len(readings)} rendered designs establish the requested reading at this resolution."
        first = next(iter(readings.values()))
        if purpose == WITNESS and first["common_supports"]:
            reason += f" One visible mark has source support {first['common_supports'][0]!r}."
    else:
        reason = "No compared drawing establishes this requested reading at the selected resolution."
    layouts.write(directory / "selected-pair.json", {"states": pair, "related": related, "purpose": purpose,
                                                      "reason": reason, "designs": readings})
    return _claim("selected-pair", "Read the selected pair", "covered" if readings or x == y else "missing",
                  f"{answer} {reason}", "selected-pair.json")


def build(brief_path: Path, directory: Path, previous: Path | None = None, *, resolution=2) -> dict:
    if type(resolution) not in (float, int) or not math.isfinite(resolution) or resolution <= 0:
        raise ValueError("Resolution must be a finite positive number of SVG units.")
    brief_path, directory = brief_path.resolve(), directory.resolve()
    brief, task = _normalize(brief_path)
    current = brief["subject"]
    purpose = task["kind"] if task else None
    new_brief = directory / "witness-brief.json"
    layouts.write(new_brief, brief)
    _source_table(current, directory / "adjacency.html")
    bundle = directory / "witness"
    bundle.mkdir()
    old = previous.resolve() if previous and (previous / "witness-brief.json").is_file() else None
    old_brief = layouts.read(old / "witness-brief.json") if old else None
    stats = layouts.read(old / "choices.json") if old else {}
    review = _relation_review(old_brief["subject"] if old_brief else None, current, stats)
    reusable = bool(old and not any(review[k] for k in ("changed", "added_states", "removed_states"))
                    and old_brief["task"].get("unique_evidence", False) == brief["task"].get("unique_evidence", False))
    old_bundle = old / "witness" if old else None
    if old_bundle:
        old_cert = layouts.read(old_bundle / "design/certificate.json")
        review["previous_marks"] = _review_families(old_cert, current)
    if reusable:
        layouts.check_current_subject(old_cert["source"], new_brief)
        shutil.copytree(old_bundle / "design", bundle / "design")
    else:
        layouts.dm("design", new_brief, "--portable", "--out", bundle / "design")
    design = bundle / "design"
    layouts.dm("check", "auxiliary_objects", design / "brief.json", design)
    cert = layouts.read(design / "certificate.json")
    layouts.check_current_subject(cert["source"], new_brief)
    result = _galleries(bundle, cert, resolution, old_bundle if reusable else None)
    review["structure"] = ("reused after checking the named relation and witness requirement"
                           if reusable else "derived and checked from the current relation")
    review["display"] = ("existing painted figures audited at the current resolution" if reusable
                         else "drawn from the current checked witness supports and audited")
    layouts.write(directory / "relation-review.json", review)
    decisions = [
        {"kind": DECISION, "reading": "Return the truth of adjacency between two named states.",
         "status": "chosen" if purpose == DECISION else "proposed", "evidence": "adjacency.html"},
        {"kind": WITNESS, "reading": "Explain a positive adjacency by pointing to a shared mark.",
         "status": "chosen" if purpose == WITNESS else "proposed", "evidence": "witness/design/diagram.html"},
    ]
    choices = {"chosen": purpose, "purposes": decisions, "selected_pair": (task or {}).get("pair"),
               "resolution": resolution, "unique_witness_required": brief["task"].get("unique_evidence", False)}
    layouts.write(directory / "choices.json", choices)
    facts = _pairs(current)
    edges = sum(facts.values())
    minimum = cert["minimum_records"]["value"]
    claims = [
        _claim("reading-choice", "Choose a decision or an explanation",
               "covered" if purpose else "choice",
               ("The supplied task selects " + next(d["reading"] for d in decisions if d["kind"] == purpose)
                if purpose else "The source fixes adjacency. The designer can request a yes/no answer or a common mark that explains a positive answer."),
               "choices.json"),
        _claim("adjacency", "Decide adjacency for each named pair", "covered",
               f"The named table gives {edges} positive and {len(facts)-edges} negative distinct pairs. Every diagonal entry is false.",
               "adjacency.html"),
        _claim("witness-family", "Explain adjacency by shared marks", "covered",
               f"Minimum number of marks in the admitted common-mark language: {minimum}. "
               f"Number of minimum families listed by the certificate: {len(cert['minimum_records']['families'])}.",
               "witness/design/diagram.html"),
    ]
    if result["families"]:
        counts = {}
        for family in result["families"]:
            for name, data in family["designs"].items():
                n = sum(row["related"] is not None for row in data["source_pairs"])
                counts.setdefault(name, []).append(n)
        by_layout = ", ".join(f"{name}: {min(ns)}–{max(ns)} of {len(facts)} distinct pairs"
                              if min(ns) != max(ns) else f"{name}: {ns[0]} of {len(facts)} distinct pairs"
                              for name, ns in counts.items())
        all_visible = all(n == len(facts) for ns in counts.values() for n in ns)
        claims.append(_claim("layout-readings", "Recover the source answers from each rendered layout",
                             "covered" if all_visible else "partial",
                             f"At {resolution:g} SVG units, {by_layout}.",
                             "witness/readings.json"))
    else:
        claims.append(_claim("layout-readings", "Compare witness layouts", "missing",
                             "Zero marks suffice. The renderer needs a nonempty witness axis. The named table still decides every pair.",
                             "witness/readings.json"))
    artifacts = ["adjacency.html", "witness/design/diagram.html"]
    if current["states"]:
        comparison = layouts.compare_existing(bundle, directory / "comparison", resolution=resolution,
                                              order_by_support=True)
        artifacts.extend("comparison/" + data["gallery"] for data in comparison["representations"].values())
        claims.append(_claim("design-comparison", "Compare complete designs for the two purposes", "covered",
                             f"Of {len(comparison['designs'])} rendered designs, "
                             f"{len(comparison['frontiers']['decision']['adequate_designs'])} decide every pair and "
                             f"{len(comparison['frontiers']['shared_witness']['adequate_designs'])} also explain every positive pair. "
                             "The frontiers compare inspection sites, incidental events and the largest reading premise count.",
                             "comparison/comparison.json"))
        if choices["selected_pair"]:
            pair = choices["selected_pair"]
            claim = _selected_pair(directory, pair, purpose, comparison, facts)
            claims.append(claim)
    if old:
        changed = review["changed"]
        example = (f" For {changed[0]['states']!r}, {changed[0]['previous']} became {changed[0]['current']}."
                   if changed else "")
        claims.append(_claim("source-review", "Check what transfers to the current relation", "covered",
                             f"{len(review['unchanged'])} named pair values are unchanged and {len(changed)} changed."
                             f"{example} Witness structure {review['structure']}. Display {review['display']}.",
                             "relation-review.json"))
    return {"claims": claims, "artifacts": artifacts}
