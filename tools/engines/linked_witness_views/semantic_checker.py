#!/usr/bin/env python3
"""Check finite linked views and uniform local-history certificates.

Only Python standard-library modules are used. This module never imports the
generator. Finite executions and the bounded uniform oracle replay original
sources directly, retaining origin identity after non-injective edits.
"""

import argparse
import itertools
import json
import math
import pathlib
import sys
from collections import Counter

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


QUOTIENT_SCOPE = "declared readings and deterministic edits; lift decisions use original witnesses"


def conventions():
    return {'chosen': ['input-list order for fixed addresses', 'rectangular value cells',
                       'labelled projection groups', 'visible named edit ports',
                       'crossed disabled ports', 'separate actual and possible trace marks',
                       'first input-order example for existential certificates only'],
            'forced': ['projection incidence', 'declared reading values', 'partial-edit edges',
                       'whole-source trace compatibility', 'authorized lift set',
                       'retention losses'],
            'not_claimed': ['human preference', 'unique geometry',
                            'equivariant deterministic ambiguous-lift selection'],
            'sample_policy': 'input-order exhibit; never a retained choice or implicit update policy'}


def uniform_conventions():
    return {**conventions(),
                            'failure_partition': 'unconditional first-disabled outcomes; requested targets constrain success only',
                            'family_paths': 'one initial local state per position, with initial histogram quotas',
                            'retained': 'full selected word when supplied; no selected word in target-only state'}


def _mismatch(targets, requested):
    if requested is None:
        return None
    for step, actual in enumerate(targets):
        if actual != requested[step]:
            return {"step": step, "expected": requested[step], "actual": actual}
    return None


def finite_oracle(brief, start, script, requested=None):
    """Replay all original sources, without consulting generated marks."""
    if "selected" in start:
        origins = [start["selected"]]
    else:
        origins = [w for w in brief["W"] if brief["p"][w] == start["target"]]
    result = []
    for origin in origins:
        states = [origin]
        failure = None
        for step, edit in enumerate(script, 1):
            current = states[-1]
            if current not in brief["edits"][edit]:
                failure = {"step": step, "edit": edit, "state": current}
                break
            states.append(brief["edits"][edit][current])
        targets = [brief["p"][w] for w in states]
        result.append({"origin": origin, "states": states, "targets": targets,
                       "failure": failure, "mismatch": _mismatch(targets, requested)})
    return result


def histogram(seed, word):
    """Count projected values in the explicitly supplied order of B."""
    counts = {b: 0 for b in seed["B"]}
    for local in word:
        counts[seed["q"][local]] += 1
    return [counts[b] for b in seed["B"]]


def run_word(seed, origin, script, requested=None):
    """Replay one word; a failure record names the first disabled event."""
    states = [list(origin)]
    failure = None
    for step, (position, edit) in enumerate(script, 1):
        current = states[-1][position]
        if current not in seed["edits"][edit]:
            failure = {"step": step, "edit": edit, "state": current, "position": position}
            break
        successor = states[-1].copy()
        successor[position] = seed["edits"][edit][current]
        states.append(successor)
    targets = [histogram(seed, word) for word in states]
    return {"origin": list(origin), "states": states, "targets": targets,
            "failure": failure, "mismatch": _mismatch(targets, requested)}


def uniform_oracle(seed, n, start_hist, script, requested=None, max_words=100000):
    """Small-case reference oracle: enumerate A^n, then filter its fibre."""
    if len(seed["A"]) ** n > max_words:
        raise ValueError("word oracle limit exceeded")
    return [run_word(seed, word, script, requested)
            for word in itertools.product(seed["A"], repeat=n)
            if histogram(seed, word) == start_hist]


def _key(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


class _CheckFailure(Exception):
    pass


class _Audit:
    def __init__(self):
        self.checks = 0

    def require(self, condition, path, message):
        self.checks += 1
        if not condition:
            raise _CheckFailure(f"{path}: {message}")

    def equal(self, actual, expected, path):
        self.require(_key(actual) == _key(expected), path,
                     f"expected {_key(expected)}, received {_key(actual)}")

    def names(self, values, path, nonempty=False):
        self.require(isinstance(values, list), path, "expected a list")
        self.require(all(isinstance(x, str) for x in values), path, "names must be strings")
        self.require(len(values) == len(set(values)), path, "duplicate names")
        if nonempty:
            self.require(bool(values), path, "must be nonempty")


def _set_equal(audit, actual, expected, path):
    audit.require(isinstance(actual, list), path, "expected a list")
    actual_keys = [_key(v) for v in actual]
    expected_keys = {_key(v) for v in expected}
    audit.require(len(actual_keys) == len(set(actual_keys)), path, "duplicate values")
    audit.require(set(actual_keys) == expected_keys, path,
                  f"expected set {sorted(expected_keys)}, received {sorted(actual_keys)}")


def _total_map(audit, mapping, domain, codomain, path):
    audit.require(isinstance(mapping, dict), path, "expected a mapping")
    audit.require(set(mapping) == set(domain), path, "map domain is not the declared set")
    audit.require(all(value in codomain for value in mapping.values()), path, "map value outside declared set")


def _readings(audit, readings, domain, path):
    audit.require(isinstance(readings, dict), path, "expected named reading tables")
    for name, table in readings.items():
        audit.require(isinstance(name, str), path, "reading name must be a string")
        audit.require(isinstance(table, dict) and set(table) == set(domain), f"{path}.{name}", "reading must be total")
        for value in table.values():
            audit.require(value is None or type(value) in (str, bool, int), f"{path}.{name}", "expected null, Boolean, integer or string")


def _edits(audit, edits, domain, path):
    audit.require(isinstance(edits, dict), path, "expected named partial maps")
    for name, table in edits.items():
        audit.require(isinstance(name, str) and isinstance(table, dict), path, "invalid named edit")
        audit.require(set(table) <= set(domain), f"{path}.{name}", "edit source outside declared set")
        audit.require(all(w in domain for w in table.values()), f"{path}.{name}", "edit successor outside declared set")


def _validate_finite(audit, brief):
    W, V = brief["W"], brief["V"]
    audit.names(W, "brief.W", True)
    audit.names(V, "brief.V", True)
    _total_map(audit, brief["p"], W, V, "brief.p")
    audit.require(set(brief["p"].values()) == set(V), "brief.p", "projection is not surjective")
    _edits(audit, brief["edits"], W, "brief.edits")
    _readings(audit, brief["source_readings"], W, "brief.source_readings")
    _readings(audit, brief["target_readings"], V, "brief.target_readings")
    for field in ("source", "target", "retain"):
        audit.names(brief["tasks"][field], f"brief.tasks.{field}")
        audit.require(set(brief["tasks"][field]) <= set(brief["source_readings"]), f"brief.tasks.{field}", "unknown source reading")
    audit.require(isinstance(brief["tasks"]["exact"], bool), "brief.tasks.exact", "must be Boolean")
    for name, relation in brief.get("lifts", {}).items():
        audit.require(isinstance(relation, list), f"brief.lifts.{name}", "expected a relation list")
        for pair in relation:
            audit.require(isinstance(pair, list) and len(pair) == 2 and all(w in W for w in pair), f"brief.lifts.{name}", "ill-typed lift pair")
        audit.require(len({_key(pair) for pair in relation}) == len(relation), f"brief.lifts.{name}", "duplicate relation pair")
    for name, policy in brief.get("policies", {}).items():
        audit.require(isinstance(policy, dict) and set(policy) <= set(brief.get("lifts", {})), f"brief.policies.{name}", "ill-typed policy lift")
        for lift, sources in policy.items():
            audit.require(isinstance(sources, dict) and set(sources) <= set(W), f"brief.policies.{name}.{lift}", "ill-typed policy source")
            for w, table in sources.items():
                audit.require(isinstance(table, dict) and set(table) <= set(V) and all(x in W for x in table.values()), f"brief.policies.{name}.{lift}.{w}", "ill-typed policy decision")
                for v, selected in table.items():
                    audit.require([w, selected] in brief["lifts"][lift] and brief["p"][selected] == v, f"brief.policies.{name}.{lift}.{w}.{v}", "policy chooses an unauthorized lift")
    for index, relabelling in enumerate(brief.get("relabellings", [])):
        _check_relabelling(audit, brief, relabelling, f"brief.relabellings[{index}]")


def _value_table(audit, declaration, values, path):
    by_type = {_key(v): v for v in values}
    if isinstance(declaration, dict):
        by_label = {}
        for value in by_type.values():
            by_label.setdefault(str(value), []).append(value)
        pairs = []
        for label, image in declaration.items():
            audit.require(len(by_label.get(label, [])) == 1, path, "ambiguous or unknown label: use typed pairs")
            pairs.append((by_label[label][0], image))
    else:
        audit.require(isinstance(declaration, list), path, "expected a map or pairs")
        pairs = declaration
    seen = set()
    for pair in pairs:
        audit.require(isinstance(pair, (list, tuple)) and len(pair) == 2, path, "expected a pair of values")
        old, new = pair
        k = _key(old)
        audit.require(k in by_type and k not in seen, path, "unknown or repeated source value")
        audit.require(new is None or type(new) in (str, int, bool), path, "invalid scalar image")
        by_type[k] = new
        seen.add(k)
    return by_type


def _check_relabelling(audit, brief, rename, path):
    domains = {"W": brief["W"], "V": brief["V"], "edits": list(brief["edits"]),
               "source_readings": list(brief["source_readings"]), "target_readings": list(brief["target_readings"]),
               "lifts": list(brief.get("lifts", {}))}
    rename = {**rename, **{field: rename.get(field, {x: x for x in domain}) for field, domain in domains.items()}}
    for field, domain in domains.items():
        _total_map(audit, rename[field], domain, domain, f"{path}.{field}")
        audit.require(len(set(rename[field].values())) == len(domain), f"{path}.{field}", "not a permutation")
    for w in brief["W"]:
        audit.equal(brief["p"][rename["W"][w]], rename["V"][brief["p"][w]], f"{path}.projection[{w}]")
    for e, table in brief["edits"].items():
        renamed = brief["edits"][rename["edits"][e]]
        audit.equal({rename["W"][w]: rename["W"][u] for w, u in table.items()}, renamed, f"{path}.edit[{e}]")
    for kind, objects in (("source_readings", "W"), ("target_readings", "V")):
        for reading, table in brief[kind].items():
            renamed = brief[kind][rename[kind][reading]]
            values = {_key(v) for v in table.values()}
            actions = rename.get("values", {})
            declaration = actions.get(f"{kind}:{reading}", actions.get(reading, {}))
            value_table = _value_table(audit, declaration, table.values(), f"{path}.{kind}[{reading}]")
            renamed_values = {_key(v) for v in value_table.values()}
            audit.require(len(values) == len(renamed_values), f"{path}.{kind}[{reading}]", "reading-value relabelling is not injective")
            for w, value in table.items():
                audit.equal(renamed[rename[objects][w]], value_table[_key(value)], f"{path}.{kind}[{reading},{w}]")
    for name, relation in brief.get("lifts", {}).items():
        renamed = [[rename["W"][w], rename["W"][u]] for w, u in relation]
        _set_equal(audit, brief["lifts"][rename["lifts"][name]], renamed, f"{path}.lift[{name}]")
    for name, policy in brief.get("policies", {}).items():
        entries = {(lift, w, v, selected)
                   for lift, sources in policy.items()
                   for w, targets in sources.items()
                   for v, selected in targets.items()}
        transported = {(rename["lifts"][lift], rename["W"][w], rename["V"][v], rename["W"][selected])
                       for lift, w, v, selected in entries}
        audit.require(entries == transported, f"{path}.policy[{name}]", "named policy is not preserved by this relabelling")
    for field in ("source", "target", "retain"):
        audit.require({rename["source_readings"][r] for r in brief["tasks"][field]} == set(brief["tasks"][field]), f"{path}.tasks.{field}", "relabelling does not preserve the reading requirement")


def _stable_relation(brief):
    """Greatest compatible pair relation, using elimination rather than blocks."""
    W = brief["W"]
    readings = set().union(*(brief["tasks"][field] for field in ("source", "target", "retain")))
    relation = {(w, u) for w in W for u in W
                if brief["p"][w] == brief["p"][u]
                and (not brief["tasks"]["exact"] or w == u)
                and all(_key(brief["source_readings"][r][w]) == _key(brief["source_readings"][r][u]) for r in readings)}
    while True:
        refined = set()
        for w, u in relation:
            good = True
            for table in brief["edits"].values():
                if (w in table) != (u in table) or (w in table and (table[w], table[u]) not in relation):
                    good = False
                    break
            if good:
                refined.add((w, u))
        if refined == relation:
            return relation
        relation = refined


def _check_rows(audit, rows, key, domain, path):
    audit.require(isinstance(rows, list), path, "expected row list")
    labels = [row[key] for row in rows]
    _set_equal(audit, labels, domain, path)
    return {row[key]: row for row in rows}


def _check_finite_view(audit, brief, view):
    sources = _check_rows(audit, view["source_rows"], "w", brief["W"], "view.source_rows")
    for w, row in sources.items():
        audit.equal(row["target"], brief["p"][w], f"view.source[{w}].target")
        audit.equal(row["readings"], {r: table[w] for r, table in brief["source_readings"].items()}, f"view.source[{w}].readings")
        audit.equal(row["ports"], {e: table.get(w) for e, table in brief["edits"].items()}, f"view.source[{w}].ports")
    targets = _check_rows(audit, view["target_rows"], "v", brief["V"], "view.target_rows")
    for v, row in targets.items():
        fibre = [w for w in brief["W"] if brief["p"][w] == v]
        _set_equal(audit, row["fibre"], fibre, f"view.target[{v}].fibre")
        audit.equal(row["readings"], {r: table[v] for r, table in brief["target_readings"].items()}, f"view.target[{v}].readings")
        audit.require(set(row["possible"]) == set(brief["source_readings"]), f"view.target[{v}].possible", "missing or extra source reading")
        audit.require(set(row["inference"]) == set(brief["source_readings"]), f"view.target[{v}].inference", "missing or extra source reading")
        for reading, table in brief["source_readings"].items():
            values = {_key(table[w]): table[w] for w in fibre}
            _set_equal(audit, row["possible"][reading], list(values.values()), f"view.target[{v}].possible[{reading}]")
            claim = row["inference"][reading]
            descends = len(values) == 1
            audit.equal(claim["descends"], descends, f"view.target[{v}].inference[{reading}].descends")
            if descends:
                audit.equal(claim["value"], next(iter(values.values())), f"view.target[{v}].inference[{reading}].value")
                audit.equal(claim["counterexample"], None, f"view.target[{v}].inference[{reading}].counterexample")
            else:
                audit.equal(claim["value"], None, f"view.target[{v}].inference[{reading}].value")
                pair = claim["counterexample"]
                audit.require(isinstance(pair, list) and len(pair) == 2 and all(w in fibre for w in pair), f"view.target[{v}].inference[{reading}].counterexample", "pair is not from the displayed fibre")
                audit.require(_key(table[pair[0]]) != _key(table[pair[1]]), f"view.target[{v}].inference[{reading}].counterexample", "pair does not distinguish the reading")
        if "edit_inference" in row:
            audit.require(set(row["edit_inference"]) == set(brief["edits"]), f"view.target[{v}].edit_inference", "missing or extra edit claim")
            for edit, table in brief["edits"].items():
                outcomes = {w: {"kind": "target", "target": brief["p"][table[w]]} if w in table else {"kind": "disabled"} for w in fibre}
                claim = row["edit_inference"][edit]
                audit.equal(claim["outcomes"], outcomes, f"view.target[{v}].edit_inference[{edit}].outcomes")
                descends = len({_key(x) for x in outcomes.values()}) == 1
                audit.equal(claim["descends"], descends, f"view.target[{v}].edit_inference[{edit}].descends")
                pair = claim["counterexample"]
                if descends:
                    audit.equal(pair, None, f"view.target[{v}].edit_inference[{edit}].counterexample")
                else:
                    audit.require(isinstance(pair, list) and len(pair) == 2 and all(w in fibre for w in pair), f"view.target[{v}].edit_inference[{edit}].counterexample", "pair is not from the displayed fibre")
                    audit.require(_key(outcomes[pair[0]]) != _key(outcomes[pair[1]]), f"view.target[{v}].edit_inference[{edit}].counterexample", "pair does not distinguish definedness or the target successor")
    quotient = view["quotient"]
    audit.require(all(isinstance(block, list) and block for block in quotient), "view.quotient", "partition has an empty or invalid block")
    _set_equal(audit, [w for block in quotient for w in block], brief["W"], "view.quotient")
    displayed = {(w, u) for block in quotient for w in block for u in block}
    audit.require(displayed == _stable_relation(brief), "view.quotient", "not the coarsest stable equivalence for the declared tasks")
    widths = {v: sum(brief["p"][block[0]] == v for block in quotient) for v in brief["V"]}
    if "task_class_counts" in view:
        audit.equal(view["task_class_counts"], widths, "view.task_class_counts")
    if "minimum_fixed_task_bits" in view:
        audit.equal(view["minimum_fixed_task_bits"], (max(widths.values()) - 1).bit_length(), "view.minimum_fixed_task_bits")


def _check_finite_preview(audit, brief, preview, path):
    start, script, requested = preview["start"], preview["script"], preview.get("requested")
    audit.require(set(start) in ({"selected"}, {"target"}), f"{path}.start", "choose exactly one starting condition")
    audit.require(start.get("selected") in brief["W"] if "selected" in start else start.get("target") in brief["V"], f"{path}.start", "unknown initial source or target")
    audit.require(all(e in brief["edits"] for e in script), f"{path}.script", "unknown edit")
    if requested is not None:
        audit.require(len(requested) == len(script) + 1 and all(v in brief["V"] for v in requested), f"{path}.requested", "ill-typed requested trace")
    expected = finite_oracle(brief, start, script, requested)
    result = preview["result"]
    got = _check_rows(audit, result["executions"], "origin", [r["origin"] for r in expected], f"{path}.result.executions")
    for execution in expected:
        for field in ("origin", "states", "targets", "failure", "mismatch"):
            audit.equal(got[execution["origin"]][field], execution[field], f"{path}.execution[{execution['origin']}].{field}")
    compatible = [r["origin"] for r in expected if r["failure"] is None and r["mismatch"] is None]
    _set_equal(audit, result["compatible"], compatible, f"{path}.result.compatible")
    if compatible:
        audit.equal(result["certificate"], None, f"{path}.result.certificate")
    else:
        certificate = result["certificate"]
        audit.equal(certificate["kind"], "incompatible-trace", f"{path}.certificate.kind")
        reasons = _check_rows(audit, certificate["reasons"], "origin", [r["origin"] for r in expected], f"{path}.certificate.reasons")
        for execution in expected:
            failure, mismatch = execution["failure"], execution["mismatch"]
            if mismatch is not None and (failure is None or mismatch["step"] <= failure["step"]):
                reason = {"kind": "projection-mismatch", **mismatch}
            else:
                reason = {"kind": "disabled", **failure}
            audit.equal(reasons[execution["origin"]]["reason"], reason, f"{path}.certificate[{execution['origin']}]")


def _check_lift(audit, brief, request, path):
    source, target, lift = request["source"], request["target"], request["lift"]
    audit.require(source in brief["W"] and target in brief["V"] and lift in brief.get("lifts", {}), path, "ill-typed lift request")
    eligible = [w for w in brief["W"] if [source, w] in brief["lifts"][lift] and brief["p"][w] == target]
    result = request["result"]
    _set_equal(audit, result["eligible"], eligible, f"{path}.eligible")
    choice = request.get("choice")
    audit.require(choice is None or request.get("policy") is None, path, "supply either a choice or a policy")
    if choice is None and request.get("policy") is not None:
        policy_name = request["policy"]
        audit.require(policy_name in brief.get("policies", {}), path, "unknown choice policy")
        choice = brief["policies"][policy_name].get(lift, {}).get(source, {}).get(target)
        audit.require(choice is not None, path, "requested policy is undefined here")
    if choice is not None:
        audit.require(choice in eligible, f"{path}.choice", "choice is not an authorized lift")
        status, selected = "chosen", choice
    elif len(eligible) == 1:
        status, selected = "unique", eligible[0]
    elif eligible:
        status, selected = "ambiguous", None
    else:
        status, selected = "empty", None
    audit.equal(result["status"], status, f"{path}.status")
    audit.equal(result["selected"], selected, f"{path}.selected")
    retained = brief["tasks"]["retain"]
    readings = brief["source_readings"]
    preserves = lambda w, r: _key(readings[r][w]) == _key(readings[r][source])
    forced = [r for r in retained if eligible and not any(preserves(w, r) for w in eligible)]
    _set_equal(audit, result["forced_loss"], forced, f"{path}.forced_loss")
    joint = any(all(preserves(w, r) for r in retained) for w in eligible)
    audit.equal(result["joint_preservable"], joint, f"{path}.joint_preservable")
    if "retention" in result:
        rows = _check_rows(audit, result["retention"], "w", eligible, f"{path}.retention")
        for w, row in rows.items():
            kept = [r for r in retained if preserves(w, r)]
            lost = [r for r in retained if not preserves(w, r)]
            _set_equal(audit, row["preserved"], kept, f"{path}.retention[{w}].preserved")
            _set_equal(audit, row["lost"], lost, f"{path}.retention[{w}].lost")
    _check_symmetry_obstruction(audit, brief, request, eligible, path)


def _check_lift_preview(audit, brief, preview, path):
    start_target, lift, target = preview["start_target"], preview["lift"], preview["target"]
    audit.require(start_target in brief["V"] and target in brief["V"] and lift in brief["lifts"], path, "ill-typed target-only lift request")
    sources = [w for w in brief["W"] if brief["p"][w] == start_target]
    pairs = [[w, z] for w in sources for z in brief["W"]
             if [w, z] in brief["lifts"][lift] and brief["p"][z] == target]
    result = preview["result"]
    _set_equal(audit, result["pairs"], pairs, f"{path}.pairs")
    audit.equal(result.get("selected"), None, f"{path}.selected")
    rows = _check_rows(audit, result["source_results"], "source", sources, f"{path}.source_results")
    for source, row in rows.items():
        request = {"source": source, "lift": lift, "target": target, "choice": None,
                   "result": row["result"]}
        _check_lift(audit, brief, request, f"{path}.source_results[{source}]")


def _generated_actions(brief):
    domains = {"W": brief["W"], "V": brief["V"], "lifts": list(brief.get("lifts", {}))}
    identity = {field: {x: x for x in domain} for field, domain in domains.items()}
    generators = [{field: rename.get(field, identity[field]) for field in domains}
                  for rename in brief.get("relabellings", [])]
    known = {_key(identity): identity}
    frontier = [identity]
    while frontier:
        action = frontier.pop()
        for generator in generators:
            composite = {field: {x: generator[field][action[field][x]] for x in domain}
                         for field, domain in domains.items()}
            key = _key(composite)
            if key not in known:
                known[key] = composite
                frontier.append(composite)
    return list(known.values())


def _check_symmetry_obstruction(audit, brief, request, eligible, path):
    source, target, lift = request["source"], request["target"], request["lift"]
    stabilizer = [g for g in _generated_actions(brief)
                  if g["W"][source] == source and g["V"][target] == target and g["lifts"][lift] == lift]
    fixed = [w for w in eligible if all(g["W"][w] == w for g in stabilizer)]
    claim = request["result"].get("symmetry_obstruction")
    if not eligible or fixed:
        audit.equal(claim, None, f"{path}.symmetry_obstruction")
        return
    audit.require(isinstance(claim, dict), f"{path}.symmetry_obstruction", "missing no-fixed-lift certificate")
    audit.equal(claim["kind"], "no-equivariant-selector", f"{path}.symmetry_obstruction.kind")
    _set_equal(audit, claim["stabilizer"], stabilizer, f"{path}.symmetry_obstruction.stabilizer")
    _set_equal(audit, claim["eligible"], eligible, f"{path}.symmetry_obstruction.eligible")
    audit.equal(claim["fixed"], [], f"{path}.symmetry_obstruction.fixed")


def _valid_hist(audit, hist, n, size, path):
    audit.require(isinstance(hist, list) and len(hist) == size, path, "wrong histogram dimension")
    audit.require(all(type(x) is int and x >= 0 for x in hist), path, "histogram entries must be nonnegative integers")
    audit.require(sum(hist) == n, path, "histogram total differs from word length")


def _validate_uniform(audit, artifact):
    seed = artifact["seed"]
    audit.names(seed["A"], "seed.A", True)
    audit.names(seed["B"], "seed.B", True)
    _total_map(audit, seed["q"], seed["A"], seed["B"], "seed.q")
    audit.require(set(seed["q"].values()) == set(seed["B"]), "seed.q", "local projection is not surjective")
    _edits(audit, seed["edits"], seed["A"], "seed.edits")
    _readings(audit, seed["readings"], seed["A"], "seed.readings")
    n = artifact["n"]
    audit.require(type(n) is int and n >= 1, "n", "word length must be a positive integer")
    _valid_hist(audit, artifact["start_hist"], n, len(seed["B"]), "start_hist")
    script = artifact["script"]
    audit.require(isinstance(script, list), "script", "expected event list")
    for step, event in enumerate(script, 1):
        audit.require(isinstance(event, list) and len(event) == 2, f"script[{step}]", "event must name a position and edit")
        position, edit = event
        audit.require(type(position) is int and 0 <= position < n and edit in seed["edits"], f"script[{step}]", "unknown position or edit")
    requested = artifact.get("requested")
    if requested is not None:
        audit.require(isinstance(requested, list) and len(requested) == len(script) + 1, "requested", "trace must have one histogram per state, including the initial state")
        for step, hist in enumerate(requested):
            _valid_hist(audit, hist, n, len(seed["B"]), f"requested[{step}]")
    selected = artifact.get("selected")
    if selected is not None:
        audit.require(isinstance(selected, list) and len(selected) == n and all(a in seed["A"] for a in selected), "selected", "ill-typed selected word")
        audit.equal(histogram(seed, selected), artifact["start_hist"], "selected.histogram")


def _local_candidates(seed, n, start_hist, script, requested=None, failure_step=None):
    """Direct local replay, followed later by independent initial quota counting."""
    if failure_step is None and requested is not None and requested[0] != start_hist:
        return [[] for _ in range(n)]
    allowed = []
    for position in range(n):
        local_allowed = []
        for initial in seed["A"]:
            current, good = initial, True
            for step, (address, edit) in enumerate(script, 1):
                if failure_step is not None and step > failure_step:
                    break
                if address != position:
                    continue
                table = seed["edits"][edit]
                if step == failure_step:
                    good = current not in table
                    break
                if current not in table:
                    good = False
                    break
                successor = table[current]
                if requested is not None:
                    actual_delta = [int(seed["q"][successor] == b) - int(seed["q"][current] == b) for b in seed["B"]]
                    requested_delta = [after - before for before, after in zip(requested[step - 1], requested[step])]
                    if actual_delta != requested_delta:
                        good = False
                        break
                current = successor
            if good:
                local_allowed.append(initial)
        allowed.append(local_allowed)
    return allowed


def _quota_layers(seed, allowed, cap):
    """Multiply truncated counting polynomials, grouping equal q-values first."""
    indices = {b: i for i, b in enumerate(seed["B"])}
    layers = [{(0,) * len(cap): 1}]
    for choices in allowed:
        multiplicities = Counter(indices[seed["q"][a]] for a in choices)
        next_layer = Counter()
        for degree, coefficient in layers[-1].items():
            for index, multiplicity in multiplicities.items():
                if degree[index] < cap[index]:
                    successor = list(degree)
                    successor[index] += 1
                    next_layer[tuple(successor)] += coefficient * multiplicity
        layers.append(dict(next_layer))
    return layers


def _check_word_execution(audit, seed, execution, script, requested, path):
    audit.require(isinstance(execution, dict), path, "expected a source execution")
    expected = run_word(seed, execution["origin"], script, requested)
    for field in ("origin", "states", "targets", "failure", "mismatch"):
        audit.equal(execution[field], expected[field], f"{path}.{field}")


def _check_uniform_dag(audit, artifact, dag, allowed, path, failure_step=None):
    seed, n, start_hist = artifact["seed"], artifact["n"], artifact["start_hist"]
    audit.require(isinstance(dag["allowed"], list) and len(dag["allowed"]) == n, f"{path}.allowed", "one candidate set is required per position")
    for position, candidates in enumerate(allowed):
        _set_equal(audit, dag["allowed"][position], candidates, f"{path}.allowed[{position}]")
    expected_layers = _quota_layers(seed, allowed, start_hist)
    audit.require(isinstance(dag["layers"], list) and len(dag["layers"]) == n + 1, f"{path}.layers", "one quota layer is required for each prefix length")
    for layer_index, (raw_layer, expected) in enumerate(zip(dag["layers"], expected_layers)):
        audit.require(isinstance(raw_layer, list), f"{path}.layers[{layer_index}]", "expected a list of histogram/count pairs")
        actual = {}
        for entry in raw_layer:
            audit.require(isinstance(entry, list) and len(entry) == 2, f"{path}.layers[{layer_index}]", "invalid quota entry")
            counts, ways = entry
            audit.require(isinstance(counts, list) and len(counts) == len(start_hist) and all(type(x) is int and x >= 0 for x in counts), f"{path}.layers[{layer_index}]", "invalid quota vector")
            audit.require(type(ways) is int and ways > 0, f"{path}.layers[{layer_index}]", "counts must be positive integers")
            audit.require(tuple(counts) not in actual, f"{path}.layers[{layer_index}]", "duplicate quota vector")
            actual[tuple(counts)] = ways
        audit.require(actual == expected, f"{path}.layers[{layer_index}]", "reachable quotas or multiplicities disagree with independently multiplied local counting polynomials")
    count = expected_layers[-1].get(tuple(start_hist), 0)
    audit.equal(dag["count"], count, f"{path}.count")
    sample = dag["sample"]
    if count == 0:
        audit.equal(sample, None, f"{path}.sample")
    else:
        audit.require(isinstance(sample, dict), f"{path}.sample", "a positive count requires a source execution")
        origin = sample["origin"]
        audit.require(isinstance(origin, list) and len(origin) == n, f"{path}.sample.origin", "wrong word length")
        audit.require(all(a in allowed[i] for i, a in enumerate(origin)), f"{path}.sample.origin", "source word uses a rejected local candidate")
        audit.equal(histogram(seed, origin), start_hist, f"{path}.sample.origin.histogram")
        requested = artifact.get("requested")
        _check_word_execution(audit, seed, sample, artifact["script"], requested, f"{path}.sample")
        if failure_step is None:
            audit.equal(sample["failure"], None, f"{path}.sample.failure")
            audit.equal(sample["mismatch"], None, f"{path}.sample.mismatch")
        else:
            audit.require(sample["failure"] is not None and sample["failure"]["step"] == failure_step, f"{path}.sample.failure", "sample does not first fail at this class's step")
    return count


def _check_uniform_view(audit, artifact):
    seed, n, view = artifact["seed"], artifact["n"], artifact["view"]
    positions = _check_rows(audit, view["positions"], "position", list(range(n)), "view.positions")
    selected = artifact.get("selected")
    for position, row in positions.items():
        state = selected[position] if selected is not None else None
        audit.equal(row["state"], state, f"view.positions[{position}].state")
        readings = {r: table[state] for r, table in seed["readings"].items()} if state is not None else {}
        ports = {e: table.get(state) for e, table in seed["edits"].items()} if state is not None else {}
        audit.equal(row["readings"], readings, f"view.positions[{position}].readings")
        audit.equal(row["ports"], ports, f"view.positions[{position}].ports")
        if "possible_states" in row:
            available = {b for b, count in zip(seed["B"], artifact["start_hist"]) if count > 0}
            possible = [a for a in seed["A"] if seed["q"][a] in available]
            _set_equal(audit, row["possible_states"], possible, f"view.positions[{position}].possible_states")
    bins = _check_rows(audit, view["bins"], "label", seed["B"], "view.bins")
    for index, label in enumerate(seed["B"]):
        audit.equal(bins[label]["count"], artifact["start_hist"][index], f"view.bins[{label}].count")
    legend = _check_rows(audit, view["local_legend"], "state", seed["A"], "view.local_legend")
    for state, row in legend.items():
        audit.equal(row["projected"], seed["q"][state], f"view.legend[{state}].projected")
        audit.equal(row["readings"], {r: table[state] for r, table in seed["readings"].items()}, f"view.legend[{state}].readings")
        audit.equal(row["ports"], {e: table.get(state) for e, table in seed["edits"].items()}, f"view.legend[{state}].ports")


def _check_uniform(audit, artifact, max_words):
    _validate_uniform(audit, artifact)
    seed, n, start_hist, script = artifact["seed"], artifact["n"], artifact["start_hist"], artifact["script"]
    requested, result = artifact.get("requested"), artifact["result"]
    allowed = _local_candidates(seed, n, start_hist, script, requested)
    success_count = _check_uniform_dag(audit, artifact, result["success"], allowed, "result.success")
    failures = _check_rows(audit, result["failures"], "step", list(range(1, len(script) + 1)), "result.failures")
    failure_counts = {}
    for step, dag in failures.items():
        allowed = _local_candidates(seed, n, start_hist, script, failure_step=step)
        failure_counts[step] = _check_uniform_dag(audit, artifact, dag, allowed, f"result.failures[{step}]", step)
    selected = artifact.get("selected")
    if selected is None:
        audit.equal(result["selected_trace"], None, "result.selected_trace")
    else:
        audit.equal(result["selected_trace"]["origin"], selected, "result.selected_trace.origin")
        _check_word_execution(audit, seed, result["selected_trace"], script, requested, "result.selected_trace")
    _check_uniform_view(audit, artifact)
    multiplicities = Counter(seed["q"].values())
    fibre_size = math.factorial(n)
    for b, count in zip(seed["B"], start_hist):
        fibre_size //= math.factorial(count)
        fibre_size *= multiplicities[b] ** count
    defined_count = fibre_size - sum(failure_counts.values())
    audit.require(0 <= success_count <= defined_count <= fibre_size, "result", "success and failure classes have inconsistent cardinalities")
    if "defined_count" in result:
        audit.equal(result["defined_count"], defined_count, "result.defined_count")
    if "projection_rejected" in result:
        audit.equal(result["projection_rejected"], defined_count - success_count, "result.projection_rejected")
    if "fibre_count" in result:
        audit.equal(result["fibre_count"], fibre_size, "result.fibre_count")
    if "local_histories" in result:
        histories = result["local_histories"]
        audit.require(isinstance(histories, list) and len(histories) == n, "result.local_histories", "one history table is required per position")
        for position, raw_rows in enumerate(histories):
            rows = _check_rows(audit, raw_rows, "initial", seed["A"], f"result.local_histories[{position}]")
            for initial, row in rows.items():
                changes, current, failure = [[0, initial]], initial, None
                for step, (address, edit) in enumerate(script, 1):
                    if address != position:
                        continue
                    table = seed["edits"][edit]
                    if current not in table:
                        failure = step
                        break
                    current = table[current]
                    changes.append([step, current])
                audit.equal(row["changes"], changes, f"result.local_histories[{position}][{initial}].changes")
                audit.equal(row["failure"], failure, f"result.local_histories[{position}][{initial}].failure")
    total_words = len(seed["A"]) ** n
    metadata = {"exhaustive": total_words <= max_words, "total_words": total_words, "fibre_words": fibre_size}
    if total_words <= max_words:
        runs = uniform_oracle(seed, n, start_hist, script, requested, max_words)
        expected_success = sum(r["failure"] is None and r["mismatch"] is None for r in runs)
        audit.equal(success_count, expected_success, "oracle.success_count")
        expected_failure = Counter(r["failure"]["step"] for r in runs if r["failure"] is not None)
        for step in failures:
            audit.equal(failure_counts[step], expected_failure[step], f"oracle.first_failure[{step}]")
        audit.equal(len(runs), fibre_size, "oracle.fibre_size")
    return metadata


def _fields(audit, record, allowed, path):
    audit.require(isinstance(record, dict), path, "expected an object")
    unexpected = record.keys() - allowed
    audit.require(not unexpected, path, f"unrecognized fields: {sorted(unexpected)}")


def _check_input_fields(audit, subject):
    finite_fields = {"kind", "name", "W", "V", "p", "edits", "source_readings", "target_readings",
                     "tasks", "lifts", "policies", "relabellings"}
    if subject["kind"] == "finite":
        queries = {"previews": {"start", "script", "requested"},
                   "requests": {"source", "lift", "target", "choice", "policy"},
                   "lift_previews": {"start_target", "lift", "target"}}
        if "brief" in subject:
            _fields(audit, subject, {"kind", "brief", *queries}, "input")
            brief = subject["brief"]
            _fields(audit, brief, finite_fields, "brief")
            audit.equal(brief.get("kind", "finite"), "finite", "brief.kind")
        else:
            _fields(audit, subject, finite_fields | queries.keys(), "input")
            brief = subject
        _fields(audit, brief.get("tasks", {}), {"source", "target", "retain", "exact"}, "brief.tasks")
        for index, action in enumerate(brief.get("relabellings", [])):
            _fields(audit, action, {"W", "V", "edits", "lifts", "source_readings", "target_readings", "values"},
                    f"brief.relabellings[{index}]")
        for group, allowed in queries.items():
            items = subject.get(group, [])
            audit.require(isinstance(items, list), group, "expected an array of requests")
            for index, record in enumerate(items):
                _fields(audit, record, allowed, f"{group}[{index}]")
    elif subject["kind"] == "uniform":
        _fields(audit, subject, {"kind", "seed", "n", "start_hist", "script", "requested", "selected"}, "input")
        _fields(audit, subject["seed"], {"A", "B", "q", "edits", "readings"}, "seed")


def _bind_subject(audit, subject, artifact):
    """Verify every task in the original input is represented in the supplied result."""
    _check_input_fields(audit, subject)
    audit.equal(artifact["kind"], subject["kind"], "kind")
    view = artifact["view"]
    if subject["kind"] == "finite":
        audit.equal(artifact["brief"], subject.get("brief", subject), "brief")
        audit.equal(view["quotient_scope"], QUOTIENT_SCOPE, "view.quotient_scope")
        audit.equal(view["conventions"], conventions(), "view.conventions")
        for field in ("previews", "requests", "lift_previews"):
            queries = [{k: v for k, v in record.items() if k != "result"} for record in artifact[field]]
            audit.equal(queries, subject.get(field, []), field)
        for name in ("task_class_counts", "minimum_fixed_task_bits"):
            audit.require(name in view, "view", "missing " + name)
        for row in view["target_rows"]:
            audit.require("edit_inference" in row, "target row", "missing edit outcomes")
        lift_results = [request["result"] for request in artifact["requests"]]
        for preview in artifact["lift_previews"]:
            lift_results.extend(r["result"] for r in preview["result"]["source_results"])
        for result in lift_results:
            audit.require("retention" in result, "lift result", "missing per-successor retention")
            obstruction = result["symmetry_obstruction"]
            if obstruction is not None:
                audit.equal(obstruction["scope"], "source, lift and target before any supplied choice", "selector scope")
    elif subject["kind"] == "uniform":
        audit.equal(artifact["conventions"], uniform_conventions(), "conventions")
        for name in ("seed", "n", "start_hist"):
            audit.equal(artifact[name], subject[name], name)
        for name, default in (("script", []), ("requested", None), ("selected", None)):
            audit.equal(artifact[name], subject.get(name, default), name)
        for name in ("defined_count", "projection_rejected", "fibre_count", "local_histories", "selected_trace"):
            audit.require(name in artifact["result"], "result", "missing " + name)
        for row in view["positions"]:
            audit.require("possible_states" in row, "view.positions", "missing marginal states")


def check_artifact(artifact, max_words=100000, *, subject=None):
    """Return a fail-closed semantic report; additional descriptive fields are allowed."""
    audit = _Audit()
    report = {"ok": False, "checks": 0, "errors": []}
    try:
        if subject is not None:
            _bind_subject(audit, subject, artifact)
        kind = artifact["kind"]
        if kind == "finite":
            raw = artifact["brief"]
            brief = {"edits": {}, "source_readings": {}, "target_readings": {}, "lifts": {}, "relabellings": [], **raw}
            brief["tasks"] = {"source": [], "target": [], "retain": [], "exact": False, **raw.get("tasks", {})}
            _validate_finite(audit, brief)
            _check_finite_view(audit, brief, artifact["view"])
            for index, preview in enumerate(artifact.get("previews", [])):
                _check_finite_preview(audit, brief, preview, f"previews[{index}]")
            for index, request in enumerate(artifact.get("requests", [])):
                _check_lift(audit, brief, request, f"requests[{index}]")
            for index, preview in enumerate(artifact.get("lift_previews", [])):
                _check_lift_preview(audit, brief, preview, f"lift_previews[{index}]")
        elif kind == "uniform":
            artifact = {**artifact, "seed": {"edits": {}, "readings": {}, **artifact["seed"]}}
            report["oracle"] = _check_uniform(audit, artifact, max_words)
        else:
            audit.require(False, "kind", f"unsupported artefact kind {kind!r}")
        report["ok"] = True
    except _CheckFailure as exc:
        report["errors"].append(str(exc))
    except (KeyError, TypeError, ValueError, IndexError, AttributeError) as exc:
        report["errors"].append(f"Malformed artefact: {type(exc).__name__}: {exc}")
    report["checks"] = audit.checks
    return report


def _object(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f"duplicate JSON field {name!r}")
        result[name] = value
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subject", type=pathlib.Path, help="Original finite brief or uniform instance")
    parser.add_argument("artifact", type=pathlib.Path, help="Generated certificate and view")
    parser.add_argument("--max-words", type=int, default=100000, help="Maximum word space for extra exhaustive enumeration")
    args = parser.parse_args(argv)
    try:
        subject = json.loads(args.subject.read_text(encoding="utf-8"), object_pairs_hook=_object)
        artifact = json.loads(args.artifact.read_text(encoding="utf-8"), object_pairs_hook=_object)
        if not isinstance(subject, dict):
            raise ValueError("the subject must be an object")
        if args.max_words < 0:
            raise ValueError("max-words must be nonnegative")
        report = check_artifact(artifact, args.max_words, subject=subject)
    except (OSError, ValueError) as exc:
        report = {"ok": False, "errors": [str(exc)]}
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
