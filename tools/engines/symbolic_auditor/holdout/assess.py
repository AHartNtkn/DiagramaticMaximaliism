#!/usr/bin/env python3
"""Post-output adapter for immutable, independently committed expectations.

--write-receipt writes FIRST_RUN.json once. --replay reads recorded data only,
recomputes exact assertion comparisons, and checks the original receipt. This
script never imports, runs, or edits engine.py or checker.py. It is an assertion
adapter and an exact witness/identity evaluator, not another complete CAD kernel.
"""
import argparse
from datetime import datetime, timezone
from fractions import Fraction as F
import hashlib
from itertools import combinations
import json
from math import isqrt, lcm
from pathlib import Path
import sys


DEST = Path(__file__).resolve().parent
PACKAGE = DEST.parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def json_hash(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def load(name):
    return json.loads((DEST / name).read_text(encoding="utf-8"))


def trim(p):
    p = list(p)
    while p and not p[-1]:
        p.pop()
    return p


def dense_add(a, b):
    out = [F(0)] * max(len(a), len(b))
    for i, c in enumerate(a):
        out[i] += c
    for i, c in enumerate(b):
        out[i] += c
    return trim(out)


def dense_mul(a, b):
    if not a or not b:
        return []
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, c in enumerate(a):
        for j, d in enumerate(b):
            out[i+j] += c*d
    return trim(out)


def dense_divmod(a, b):
    a, b = trim(a), trim(b)
    if not b:
        raise ZeroDivisionError("zero polynomial")
    quotient = [F(0)] * max(0, len(a)-len(b)+1)
    while a and len(a) >= len(b):
        degree = len(a)-len(b)
        coefficient = a[-1]/b[-1]
        quotient[degree] = coefficient
        for i, c in enumerate(b):
            a[i+degree] -= coefficient*c
        a = trim(a)
    return trim(quotient), a


def dense_value(p, x):
    result = F(0)
    for c in reversed(p):
        result = result*x+c
    return result


def sturm(p):
    p = trim(p)
    derivative = trim([F(i)*p[i] for i in range(1, len(p))])
    chain = [p]
    if derivative:
        chain.append(derivative)
    while len(chain) >= 2 and chain[-1]:
        remainder = dense_divmod(chain[-2], chain[-1])[1]
        if not remainder:
            break
        chain.append([-c for c in remainder])
    return chain


def variations(values):
    signs = [(x > 0)-(x < 0) for x in values if x]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def root_count(p, lo, hi):
    if dense_value(p, lo) == 0 or dense_value(p, hi) == 0:
        raise ValueError("The assessment expects strict isolating interval endpoints")
    chain = sturm(p)
    return variations([dense_value(s, lo) for s in chain])-variations([dense_value(s, hi) for s in chain])


def divisors(n):
    n = abs(n)
    found = set()
    for i in range(1, isqrt(n)+1):
        if n % i == 0:
            found.update([i, n//i])
    return found


def rational_roots(p):
    p = trim(p)
    found = set()
    while p and p[0] == 0:
        found.add(F(0))
        p = p[1:]
    if len(p) <= 1:
        return found
    denominator = lcm(*(v.denominator for v in p))
    coefficients = [int(v*denominator) for v in p]
    for numerator in divisors(coefficients[0]):
        for denominator in divisors(coefficients[-1]):
            for sign in [1, -1]:
                x = F(sign*numerator, denominator)
                if dense_value(p, x) == 0:
                    found.add(x)
    return found


def scalar(value):
    """Return a Fraction or a certified one-generator algebraic description."""
    if isinstance(value, str):
        return F(value)
    if not isinstance(value, dict) or value.get("type") != "real_algebraic":
        raise ValueError("Unsupported scalar in this holdout assessment")
    p = [F(c) for c in value["defining_polynomial"]]
    expression = [F(c) for c in value["expression"]]
    lo, hi = map(F, value["isolating_interval"])
    if root_count(p, lo, hi) != 1:
        raise ValueError("An algebraic descriptor does not isolate exactly one root")
    rational = [r for r in rational_roots(p) if lo < r < hi]
    if rational:
        if len(rational) != 1:
            raise ValueError("Nonunique selected rational root")
        return dense_value(expression, rational[0])
    remainder = dense_divmod(expression, p)[1]
    if len(remainder) <= 1:
        return remainder[0] if remainder else F(0)
    return {"p": tuple(p), "interval": (lo, hi), "expression": tuple(remainder)}


def rational_string(value):
    number = scalar(value)
    if not isinstance(number, F):
        raise ValueError("Expected an exactly rational denotation")
    return str(number)


def state_strings(state):
    return [rational_string(v) for v in state]


def sparse(polynomial):
    return {tuple(term[1:]): F(term[0]) for term in polynomial}


def encode(polynomial):
    return [[str(c), *e] for e, c in sorted(polynomial.items()) if c]


def padd(a, b):
    out = dict(a)
    for e, c in b.items():
        out[e] = out.get(e, F(0))+c
        if not out[e]:
            del out[e]
    return out


def pneg(a):
    return {e: -c for e, c in a.items()}


def pmul(a, b):
    out = {}
    for ea, ca in a.items():
        for eb, cb in b.items():
            e = tuple(i+j for i, j in zip(ea, eb))
            out[e] = out.get(e, F(0))+ca*cb
    return {e: c for e, c in out.items() if c}


def ppow(a, exponent, dimension):
    out = {(0,)*dimension: F(1)}
    for _ in range(exponent):
        out = pmul(out, a)
    return out


def compose(polynomial, coordinates, result_dimension):
    out = {}
    for term in polynomial:
        value = {(0,)*result_dimension: F(term[0])}
        for coordinate, exponent in zip(coordinates, term[1:]):
            value = pmul(value, ppow(coordinate, exponent, result_dimension))
        out = padd(out, value)
    return out


def evaluate(polynomial, sample):
    """Evaluate exactly; this holdout needs at most one irrational generator."""
    values = [scalar(x) for x in sample]
    roots = [v for v in values if isinstance(v, dict)]
    if not roots:
        total = F(0)
        for term in polynomial:
            value = F(term[0])
            for coordinate, exponent in zip(values, term[1:]):
                value *= coordinate**exponent
            total += value
        return total
    first = roots[0]
    if any((r["p"], r["interval"]) != (first["p"], first["interval"]) for r in roots):
        raise ValueError("This assertion adapter does not implement multigenerator fields")
    modulus = list(first["p"])
    total = []
    for term in polynomial:
        value = [F(term[0])]
        for coordinate, exponent in zip(values, term[1:]):
            coordinate_poly = [coordinate] if isinstance(coordinate, F) else list(coordinate["expression"])
            for _ in range(exponent):
                value = dense_divmod(dense_mul(value, coordinate_poly), modulus)[1]
        total = dense_divmod(dense_add(total, value), modulus)[1]
    if len(total) > 1:
        raise ValueError("The particular assertion did not reduce to a rational value")
    return total[0] if total else F(0)


def formula_truth(formula, sample):
    if isinstance(formula, bool):
        return formula
    op = formula["op"]
    if "poly" in formula:
        value = evaluate(formula["poly"], sample)
        return {"=": value == 0, "!=": value != 0, ">": value > 0, ">=": value >= 0,
                "<": value < 0, "<=": value <= 0}[op]
    args = [formula_truth(arg, sample) for arg in formula["args"]]
    if op == "and":
        return all(args)
    if op == "or":
        return any(args)
    if op == "not":
        return not args[0]
    if op == "implies":
        return not args[0] or args[1]
    if op == "iff":
        return args[0] == args[1]
    raise ValueError(op)


def rational_expression_value(expression, sample):
    if isinstance(expression, list):
        return evaluate(expression, sample)
    denominator = evaluate(expression["denominator"], sample)
    if denominator == 0:
        raise ValueError("Zero rational-map denominator")
    return evaluate(expression["numerator"], sample)/denominator


def expand_program(program, specification):
    n = len(specification["parameters"])+len(specification["layout"])
    policy = specification["policy"]
    parameter_count = len(specification["parameters"])

    def coordinate(expr):
        if expr["op"] != "affine" or len(expr["coefficients"]) != parameter_count:
            raise ValueError("Non-native coordinate")
        grammar = policy["coordinate_grammar"]
        if expr["constant"] not in grammar["constants"] or any(c not in grammar["coefficients"] for c in expr["coefficients"]):
            raise ValueError("Coordinate outside the finite constructor alphabet")
        if sum(F(c) != 0 for c in expr["coefficients"]) > grammar["max_terms"]:
            raise ValueError("Coordinate exceeds its constructor term bound")
        result = {(0,)*n: F(expr["constant"])} if F(expr["constant"]) else {}
        for i, c in enumerate(expr["coefficients"]):
            powers = [0]*n
            powers[i] = 1
            if F(c):
                result[tuple(powers)] = F(c)
        return result

    def point(expr):
        if expr["op"] != "point" or len(expr["coordinates"]) != 2:
            raise ValueError("Non-native point")
        return [coordinate(c) for c in expr["coordinates"]]

    def expand(expr, depth=0):
        op = expr["op"]
        if op in ["square", "neg"]:
            if op not in policy["wrappers"]["operations"] or depth >= policy["wrappers"]["max_depth"]:
                raise ValueError("Wrapper outside the finite policy")
            result = expand(expr["arg"], depth+1)
            return pmul(result, result) if op == "square" else pneg(result)
        if op not in policy["observations"]:
            raise ValueError("Observation outside the native policy")
        if op == "orient":
            left, right = [point(p) for p in expr["points"]]
            return padd(pmul(left[0], right[1]), pneg(pmul(left[1], right[0])))
        if op == "quadrance":
            value = point(expr["point"])
            result = {}
            for i in range(2):
                for j in range(2):
                    result = padd(result, pmul(pmul(value[i], sparse(policy["gram"][i][j])), value[j]))
            return result
        raise ValueError("Unused native observation in this holdout: " + op)
    return encode(expand(program))


def referenced_queries(value):
    found = set()
    if isinstance(value, dict):
        for k, v in value.items():
            if k in ["query", "time_query", "control_query", "event_query", "legal_query", "commutation_query"] and type(v) is int:
                found.add(v)
            found.update(referenced_queries(v))
    elif isinstance(value, list):
        for v in value:
            found.update(referenced_queries(v))
    return found


def assess():
    generation = load("GENERATION.json")
    expected = load("expected.json")
    started = load("ATTEMPT1_STARTED.json")
    executions = load("execution-records.json")
    inputs = {label: load("input-"+label+".json") for label in ["candidates", "claims"]}
    certificates = {label: load("certificate-"+label+".json") for label in ["candidates", "claims"]}
    assertions = []

    def check(name, actual, wanted, label=None, references=None, explanation=None):
        actual = json.loads(canonical(actual))
        wanted = json.loads(canonical(wanted))
        row = {"assertion": name, "expected": wanted, "actual": actual, "passed": actual == wanted}
        if label:
            row["certificate"] = "certificate-"+label+".json"
        if references is not None:
            row["complete_evidence_queries"] = sorted(referenced_queries(references))
        if explanation:
            row["explanation"] = explanation
        assertions.append(row)

    committed_now = {name: sha(DEST / name) for name in generation["committed_file_sha256"]}
    frozen_now = {name: sha(PACKAGE / name) for name in generation["before_generation_frozen_hashes"]}
    check("committed inputs and expectations unchanged", committed_now, generation["committed_file_sha256"])
    check("generation receipt unchanged", sha(DEST / "GENERATION.json"), started["generation_sha256"])
    check("author unchanged since generation", sha(DEST / "author.py"), generation["author_sha256"])
    check("all 26 frozen sources unchanged", frozen_now, generation["before_generation_frozen_hashes"])
    check("frozen source count", len(frozen_now), 26)
    check("freeze manifest unchanged", sha(PACKAGE / "FREEZE.json"), generation["freeze_manifest_sha256"])
    for field, wanted in [("frozen_hashes_before", frozen_now), ("frozen_hashes_after", frozen_now),
                          ("committed_file_hashes_before", committed_now), ("committed_file_hashes_after", committed_now)]:
        check("execution record " + field, executions[field], wanted)
    check("first-run command count", len(executions["commands"]), 6)
    check("no command was repeated", len(set(r["id"] for r in executions["commands"])), 6)
    check("generation preceded attempt 1", generation["chronology"][-1]["utc"] < started["started_utc"], True)
    check("attempt number", executions["attempt"], 1)
    for record, plan in zip(executions["commands"], started["commands"]):
        check(record["id"]+" exact command", record["argv"], plan["argv"])
        check(record["id"]+" process result", {"exit_code": record.get("exit_code"), "timed_out": record.get("timed_out")},
              {"exit_code": 0, "timed_out": False})
        for stream in ["stdout", "stderr"]:
            artifact = record[stream]
            check(record["id"]+" "+stream+" preserved", {"sha256": sha(DEST / artifact["path"]), "bytes": (DEST / artifact["path"]).stat().st_size},
                  {"sha256": artifact["sha256"], "bytes": artifact["bytes"]})
        if record["id"].startswith("checker-"):
            actual = json.loads((DEST / record["stdout"]["path"]).read_text())
            check(record["id"]+" certificate verdict", actual["status"], "ACCEPTED_CERTIFICATE")

    inventory = {}
    for label, certificate in certificates.items():
        check(label+" certificate input exact", certificate["input"], inputs[label])
        check(label+" canonical input digest", certificate["input_sha256"], json_hash(inputs[label]))
        check(label+" certificate retained exact engine stdout", sha(DEST / ("certificate-"+label+".json")),
              sha(DEST / ("engine-"+label+".stdout.txt")))
        inventory[label] = []
        for index, query in enumerate(certificate["evidence"]):
            cells = query["cad"]["cells"]
            terminals = [c for c in cells if c["level"] == query["dimension"]]
            inventory[label].append({"query": index, "dimension": query["dimension"], "kind": query.get("kind", "ordinary"),
                                     "query_sha256": json_hash(query), "cell_count": len(cells),
                                     "terminal_cell_ids": [c["id"] for c in terminals],
                                     "complete_record": "certificate-"+label+".json#/evidence/"+str(index)})
        refs = referenced_queries(certificate["result"])
        check(label+" all result query references resolve", all(0 <= q < len(certificate["evidence"]) for q in refs), True)

    audits = {r["id"]: r for r in certificates["candidates"]["result"]["audits"]}
    candidate_specs = {r["id"]: r for r in inputs["candidates"]["candidates"]}
    for identifier, exp in expected["candidates"].items():
        actual = audits[identifier]
        specification = candidate_specs[identifier]
        prefix = identifier+" / "
        basic = {"table_free": actual["table_free"], "legal_nonempty": actual["legal_nonempty"]["exists"],
                 "repair_valid": actual["repair"]["valid"], "ambient_dimension": actual["quality"]["ambient_dimension"]}
        check(prefix+"basic guarantees", basic, {k: exp[k] for k in basic}, "candidates", actual["repair"])
        a, b = F(expected["constants"]["a"]), F(expected["constants"]["b"])
        declared_graph_y = sparse(specification["repair"][0]["value"][1])
        expected_graph_y = {(2, 0): a} if exp["curved"] else {(0, 0): b}
        check(prefix+"committed continuous graph geometry", encode(declared_graph_y), encode(expected_graph_y), "candidates", actual["repair"])
        check(prefix+"all repair obligations", [actual["repair"][k]["holds"] for k in ["continuous_map", "maps_to_legal", "fixes_legal"]],
              [True, True, True], "candidates", actual["repair"])
        check(prefix+"task value is exactly zero on the legal equation", specification["semantics"], [specification["legal"]["poly"]], "candidates", actual["legal_nonempty"])
        check(prefix+"task values on all legal states", ["0"], exp["task_values_on_all_legal_states"], "candidates", actual["legal_nonempty"],
              "The sole task polynomial equals the polynomial in the legal equality; no finite sample inference is used.")
        legal_query = certificates["candidates"]["evidence"][actual["legal_nonempty"]["query"]]
        legal_dimension = max(c["dimension"] for c in legal_query["cad"]["cells"]
                              if c["level"] == 2 and c["values"][0])
        check(prefix+"legal dimension from all CAD cells", legal_dimension, exp["legal_dimension"], "candidates", actual["legal_nonempty"])
        cues = {c["id"]: c for c in actual["cues"]}
        for cue_id, cue_exp in exp["cues"].items():
            cue = cues[cue_id]
            check(prefix+cue_id+" / truth and reachability", {"universal": cue["universal_on_legal"]["holds"],
                  "warrant": cue["warrant"]["holds"], "status": cue["reachability_status"]},
                  {k: cue_exp[k] for k in ["universal", "warrant", "status"]}, "candidates", cue)
            boundary = cue["relative_boundary"]
            boundary_states = []
            if boundary["method"] == "graph_homeomorphism":
                for stratum in boundary["strata"]:
                    boundary_states.append([str(rational_expression_value(v, stratum["sample"])) for v in boundary["parametrization"]])
            elif boundary["strata"]:
                boundary_states = [state_strings(s["sample"]) for s in boundary["strata"]]
            check(prefix+cue_id+" / complete relative boundary", {"complete": boundary["complete"], "states": boundary_states,
                  "dimension": max((s["dimension"] for s in boundary["strata"]), default=-1)},
                  {"complete": True, "states": cue_exp["complete_relative_boundary"], "dimension": cue_exp["boundary_dimension"]},
                  "candidates", boundary)
            drag = cue["drag"]
            if "drag_kind" in cue_exp:
                drag_actual = {"drag_kind": drag["kind"], "first_rational_drag_start": state_strings(drag["start"]),
                               "first_rational_drag_end": state_strings(drag["end"]),
                               "event_times": [rational_string(e["time"]) for e in drag["events"]],
                               "endpoint_cue": drag["endpoint_cue"],
                               "all_time_obligations": [drag[k]["holds"] for k in ["ambient_input", "continuous", "legality", "task_preservation"]]}
                check(prefix+cue_id+" / exact rational drag", drag_actual,
                      {"drag_kind": cue_exp["drag_kind"], "first_rational_drag_start": cue_exp["first_rational_drag_start"],
                       "first_rational_drag_end": cue_exp["first_rational_drag_end"], "event_times": [cue_exp["drag_event_time"]],
                       "endpoint_cue": [True, False], "all_time_obligations": [True]*4}, "candidates", drag)
        view_exp = exp["view"]
        view = next(v for v in actual["views"] if v["id"] == view_exp["id"])
        view_actual = {"id": view["id"], "continuous": view["view_map"]["holds"], "commutes": view["commutes"],
                       "projected_legal_retraction": view["projected_legal_retraction"]["holds"],
                       "first_rational_counterexample": state_strings(view["witness"]["state"]) if view["witness"] else None,
                       "counterexample_left": state_strings(view["witness"]["left"]) if view["witness"] else None,
                       "counterexample_right": state_strings(view["witness"]["right"]) if view["witness"] else None}
        check(prefix+"genuine projected repair and commutation", view_actual, view_exp, "candidates", view)
        margin = next(m for m in actual["margins"] if m["id"] == exp["margin"]["id"])
        margin_actual = {"id": margin["id"], "nonnegative": margin["nonnegative"]["holds"],
                         "pointwise_positive": margin["pointwise_positive"]["holds"], "zero_attainment": margin["zero_attainment"]["exists"],
                         "lower_bound_valid": margin["lower_bound_proof"]["holds"], "gradient_bound_valid": margin["gradient_bound_proof"]["holds"],
                         "lower_bound": margin["lower_bound"], "gradient_bound_squared": margin["gradient_bound_squared"],
                         "quantization_safe": margin["quantization_safe"]}
        check(prefix+"clearance and perturbation guarantees", margin_actual, exp["margin"], "candidates", margin)
        exact_safety_inequality = F(margin["lower_bound"]) > 0 and F(margin["gradient_bound_squared"])*F(margin["perturbation"])**2 < F(margin["lower_bound"])**2
        check(prefix+"independent exact quantization inequality", exact_safety_inequality, exp["margin"]["quantization_safe"], "candidates", margin)
        infimum = next(i for i in actual["slack_infima"] if i["id"] == exp["slack_infimum"]["id"])
        check(prefix+"exact infimum audit", {"id": infimum["id"], "status": infimum["status"],
              "value": rational_string(infimum["infimum"]["value"]), "attained": infimum["infimum"]["attainment"]["exists"],
              "uniform_positive_bound_exists": infimum["uniform_positive_bound"]["exists"]}, exp["slack_infimum"], "candidates", infimum)

        family_exp = exp["family"]
        family = next(f for f in actual["gesture_families"] if f["id"] == family_exp["id"])
        family_spec = next(f for f in specification["gesture_families"] if f["id"] == family_exp["id"])
        check(prefix+"family validity", {"status": family["status"], "task_preservation": family["validation"]["task_preservation"]["holds"],
              "geometric_obligations": [family["validation"][k]["holds"] for k in ["continuous_map", "ambient", "legality"]]},
              {"status": family_exp["status"], "task_preservation": family_exp["task_preservation"], "geometric_obligations": [True]*3}, "candidates", family["validation"])
        check(prefix+"family cue refutation existence", {r["cue"]: r["exists"] for r in family["refutations"]}, family_exp["refutation_exists"], "candidates", family["refutations"])
        instance = next(r["rational_instance"] for r in family["refutations"] if r["exists"])
        check(prefix+"family exact rational command", {"start": state_strings(instance["start"]), "end": state_strings(instance["end"]),
              "controls": instance["controls"], "task_preservation": instance["task_preservation"]["holds"]},
              {"start": family_exp["start"], "end": family_exp["end"], "controls": [], "task_preservation": True}, "candidates", instance)
        for event in family["commanded_events"]:
            event_exp = family_exp["events"][event["cue"]]
            time_locus, state_locus = event["parameter_time_locus"], event["state_locus"]
            event_actual = {"times": [rational_string(s["sample"][-1]) for s in time_locus["strata"]],
                            "states": [state_strings(s["sample"]) for s in state_locus["strata"]],
                            "state_dimension": state_locus["dimension"], "legal_dimension": state_locus["legal_dimension"],
                            "complete": state_locus["complete"], "method": state_locus["method"]}
            check(prefix+event["cue"]+" / exact commanded event image", event_actual, event_exp, "candidates", event)
            check(prefix+event["cue"]+" / complete event-time and codimension evidence",
                  {"time_complete": time_locus["complete"], "codimension_one_count": len(state_locus["codimension_one_strata"]),
                   "stratum_dimensions": [s["dimension"] for s in state_locus["strata"]]},
                  {"time_complete": True, "codimension_one_count": len(event_exp["states"]), "stratum_dimensions": [0]*len(event_exp["states"])}, "candidates", event)
        memory = family["memory"]
        mem_instance = memory["rational_instance"]
        path_coordinates = [sparse(p) for p in family_spec["path"][0]["value"]]
        base_polynomial = compose(family_spec["base"][0], path_coordinates, 1)
        task_polynomial = compose(specification["semantics"][0], path_coordinates, 1)
        memory_actual = {"status": memory["status"], "task_preserving_return": memory["task_preserving_return"]["exists"],
                         **{k: state_strings(mem_instance[k]) for k in ["base_start", "base_end", "observation_start", "observation_end"]},
                         "base_is_nonconstant": any(e[0] > 0 and coefficient != 0 for e, coefficient in base_polynomial.items())}
        check(prefix+"observable nonconstant-base return", memory_actual, family_exp["memory"], "candidates", memory)
        check(prefix+"independent all-time task identity", encode(task_polynomial), [], "candidates", family["validation"])

    comparison = certificates["candidates"]["result"]["comparisons"][0]
    comp_exp = expected["comparison"]
    check("exact Pareto comparison", {"left": comparison["left"], "right": comparison["right"], "verdict": comparison["verdict"],
          "strict_advantages": comparison["right_advantages"],
          "all_other_declared_coordinates_equal": all(c["order"] == "equal" for c in comparison["coordinates"] if c["name"] not in comp_exp["strict_advantages"])},
          comp_exp, "candidates", certificates["candidates"]["result"]["audits"])
    check("no Pareto opposing advantage", comparison["left_advantages"], [], "candidates")

    proofs = {p["id"]: p for p in certificates["claims"]["result"]["proofs"]}
    claim_specs = {p["id"]: p for p in inputs["claims"]["claims"]}
    claim_details = {}
    for identifier, exp in expected["claims"].items():
        actual, specification = proofs[identifier], claim_specs[identifier]
        prefix = identifier+" / "
        coverage = actual["coverage"]
        query = certificates["claims"]["evidence"][coverage["query"]]
        terminal_cells = [cell for cell in query["cad"]["cells"] if cell["level"] == query["dimension"]]
        cell_by_id = {cell["id"]: cell for cell in terminal_cells}
        strata = coverage["strata"]
        check(prefix+"status", actual["status"], exp["status"], "claims", coverage)
        check(prefix+"construction exists", actual["construction"] is not None, exp["construction_exists"], "claims", coverage)
        construction = actual["construction"]
        check(prefix+"independent native program expansion", expand_program(construction["program"], specification), specification["claim"]["target"]["poly"], "claims", coverage,
              exp["native_derivation"])
        check(prefix+"target-independent finite construction evidence", {"exhaustive": actual["search"]["exhaustive"],
              "target_used_in_constructors": actual["search"]["target_used_in_constructors"], "layout_constructor_dependencies": construction["constructor_layout_dependencies"]},
              {"exhaustive": True, "target_used_in_constructors": False, "layout_constructor_dependencies": []}, "claims", coverage)
        check(prefix+"minimal supports", actual["minimal_supports"], exp["minimal_supports"], "claims", actual["support_table"])
        check(prefix+"complete terminal CAD coverage", coverage["all_cell_ids"], [c["id"] for c in terminal_cells], "claims", coverage)
        check(prefix+"all coverage strata retained", [s["cell"] for s in strata], coverage["all_cell_ids"], "claims", coverage)
        terminal_polynomials = next(level["polynomials"] for level in query["cad"]["levels"] if level["level"] == query["dimension"])
        independent_rows = []
        for row in strata:
            sample = row["sample"]
            domain = formula_truth(specification["claim"]["domain"], sample)
            target = formula_truth(specification["claim"]["target"], sample)
            axiom_truth = {a["id"]: formula_truth(a["formula"], sample) for a in specification["policy"]["axioms"]}
            active = domain and all(axiom_truth[a] for a in specification["policy"]["active_axioms"])
            signs = []
            for polynomial in terminal_polynomials:
                value = evaluate(polynomial, sample)
                signs.append((value > 0)-(value < 0))
            cell = cell_by_id[row["cell"]]
            independent_rows.append({"cell": row["cell"], "dimension": row["dimension"], "sample": sample,
                                     "domain_holds": domain, "target_holds": target, "axiom_truth": axiom_truth,
                                     "active_admissible": active, "target_value": str(evaluate(specification["claim"]["target"]["poly"], sample))})
            check(prefix+"cell "+str(row["cell"])+" exact formula/sign evaluation",
                  {"domain": row["domain_holds"], "target": row["target_holds"], "axioms": row["axiom_truth"],
                   "active": row["active_admissible"], "signs": row["signs"], "cad_values": cell["values"],
                   "sample": cell["sample"], "dimension": cell["dimension"]},
                  {"domain": domain, "target": target, "axioms": axiom_truth, "active": active, "signs": signs,
                   "cad_values": [formula_truth(f, sample) for f in query["formulas"]], "sample": sample, "dimension": row["dimension"]}, "claims", coverage)
        active_rows = [r for r in independent_rows if r["active_admissible"]]
        false_rows = [r for r in active_rows if not r["target_holds"]]
        zero_rows = [r for r in active_rows if F(r["target_value"]) == 0]
        check(prefix+"active, domain and counterexample cell selections",
              {"active": coverage["active_cell_ids"], "domain": coverage["domain_cell_ids"], "false": coverage["counterexample_cell_ids"]},
              {"active": [r["cell"] for r in active_rows], "domain": [r["cell"] for r in independent_rows if r["domain_holds"]], "false": [r["cell"] for r in false_rows]}, "claims", coverage)
        axiom_ids = sorted(a["id"] for a in specification["policy"]["axioms"])
        subsets = [list(s) for size in range(len(axiom_ids)+1) for s in combinations(axiom_ids, size)]
        table = {tuple(r["axioms"]): r for r in actual["support_table"]}
        check(prefix+"full ambient support powerset", sorted(table), sorted(tuple(s) for s in subsets), "claims", actual["support_table"])
        for subset in subsets:
            row = table[tuple(subset)]
            admissible = [r for r in independent_rows if r["domain_holds"] and all(r["axiom_truth"][a] for a in subset)]
            failing = [r for r in admissible if not r["target_holds"]]
            status = "VACUOUS" if not admissible else ("COUNTERMODEL" if failing else "PROVES")
            check(prefix+"support "+repr(subset), {"status": row["status"], "admissible": row["legal_cell_ids"], "false": row["counterexample_cell_ids"]},
                  {"status": status, "admissible": [r["cell"] for r in admissible], "false": [r["cell"] for r in failing]}, "claims", row)
            if failing:
                countermodel = row["countermodel"]
                check(prefix+"countermodel retains "+repr(subset), {"retained": countermodel["retained_axioms"],
                      "target": formula_truth(specification["claim"]["target"], countermodel["sample"]),
                      "retained_truths": [formula_truth(next(a["formula"] for a in specification["policy"]["axioms"] if a["id"] == name), countermodel["sample"]) for name in subset],
                      "sample_matches_complete_CAD": countermodel["sample"] == cell_by_id[countermodel["cell"]]["sample"]},
                      {"retained": subset, "target": False, "retained_truths": [True]*len(subset), "sample_matches_complete_CAD": True}, "claims", row)
        if "active_domain_dimension" in exp:
            check(prefix+"active dimension", coverage["active_domain_dimension"], exp["active_domain_dimension"], "claims", coverage)
        if "all_active_target_values" in exp:
            check(prefix+"truth on every active stratum", all(r["target_holds"] for r in active_rows), exp["all_active_target_values"], "claims", coverage)
        if "zero_stratum_dimensions_include" in exp:
            check(prefix+"all specified zero-stratum dimensions", sorted(set(r["dimension"] for r in zero_rows)), exp["zero_stratum_dimensions_include"], "claims", coverage)
        if "zero_locus" in exp or "falsifying_locus" in exp:
            c = F(expected["constants"]["curve_offset"])
            equation = [[str(c), 0, 0], ["1", 0, 1], ["-1", 2, 0]]
            check(prefix+"committed curved zero locus on the complete CAD", all(evaluate(equation, r["sample"]) == 0 and F(r["sample"][1]) >= 0 for r in zero_rows), True,
                  "claims", coverage, exp.get("zero_locus", exp.get("falsifying_locus")))
            one_dimensional_branches = [r for r in zero_rows if r["dimension"] == 1]
            check(prefix+"both one-dimensional curved branches retained", sorted(set((F(r["sample"][0]) > 0)-(F(r["sample"][0]) < 0) for r in one_dimensional_branches)), [-1, 1], "claims", coverage)
        if "boundary_only" in exp:
            check(prefix+"lower-dimensional strict failure", {"boundary_only": actual["boundary_only"],
                  "falsifying_dimensions_include": sorted(set(r["dimension"] for r in false_rows)), "maximum_falsifying_dimension": max(r["dimension"] for r in false_rows)},
                  {k: exp[k] for k in ["boundary_only", "falsifying_dimensions_include", "maximum_falsifying_dimension"]}, "claims", coverage)
            rational_counterexample = exp["independent_rational_counterexample"]
            check(prefix+"committed independent rational counterexample", {"domain": formula_truth(specification["claim"]["domain"], rational_counterexample),
                  "target_value": str(evaluate(specification["claim"]["target"]["poly"], rational_counterexample))},
                  {"domain": True, "target_value": exp["target_value"]}, "claims", coverage,
                  "This precommitted witness need not equal the engine's first CAD sample.")
            endpoints = [r for r in false_rows if r["dimension"] == 0]
            endpoint_signs = []
            endpoint_checks = []
            equation = exp["irrational_endpoint_equation"]["polynomial_in_v"]
            c = F(expected["constants"]["curve_offset"])
            for endpoint in endpoints:
                v = scalar(endpoint["sample"][0])
                interval = v["interval"] if isinstance(v, dict) else (v, v)
                endpoint_signs.append(-1 if interval[1] <= 0 else (1 if interval[0] >= 0 else 0))
                endpoint_checks.append(evaluate(equation, [endpoint["sample"][0]]) == 0 and rational_string(endpoint["sample"][1]) == exp["irrational_endpoint_equation"]["u"])
            check(prefix+"both exact irrational endpoint states", {"equations_hold": all(endpoint_checks), "signs": sorted(endpoint_signs),
                  "positive_nonsquare_integer": c.denominator == 1 and c > 0 and isqrt(c.numerator)**2 != c.numerator},
                  {"equations_hold": True, "signs": [-1, 1], "positive_nonsquare_integer": True}, "claims", coverage)
        if "support_lattice" in exp:
            check(prefix+"committed support statuses", sorted([{"axioms": r["axioms"], "status": r["status"]} for r in actual["support_table"]], key=lambda r:r["axioms"]),
                  sorted(exp["support_lattice"], key=lambda r:r["axioms"]), "claims", actual["support_table"])
            check(prefix+"full theory and active subset", {"full_catalogue_proves": table[tuple(axiom_ids)]["status"] == "PROVES",
                  "active_axioms": actual["active_axioms"], "active_countermodel_exists": bool(false_rows)},
                  {k: exp[k] for k in ["full_catalogue_proves", "active_axioms", "active_countermodel_exists"]}, "claims", coverage)
            witness = exp["independent_countermodel"]
            model = witness["state"]
            floor = exp["minimal_supports"][0][0]
            cap = exp["active_axioms"][0]
            axiom_formulas = {a["id"]: a["formula"] for a in specification["policy"]["axioms"]}
            check(prefix+"precommitted substrate-preserving countermodel", {"target_value": str(evaluate(specification["claim"]["target"]["poly"], model)),
                  "retained_cap_true": formula_truth(axiom_formulas[cap], model), "dropped_floor_false": not formula_truth(axiom_formulas[floor], model)},
                  {k: witness[k] for k in ["target_value", "retained_cap_true", "dropped_floor_false"]}, "claims", coverage)
            d = F(expected["constants"]["gram_shift"])
            cap_gap = F(expected["constants"]["cap_gap"])
            check(prefix+"every active countermodel satisfies the committed locus", all(F(r["sample"][0]) >= 0 and F(r["sample"][1]) < d and F(r["sample"][1]) <= d+cap_gap for r in false_rows), True, "claims", coverage)
        claim_details[identifier] = {"coverage_query": coverage["query"], "all_terminal_cell_ids": coverage["all_cell_ids"],
                                     "active_cell_ids": coverage["active_cell_ids"], "counterexample_cell_ids": coverage["counterexample_cell_ids"],
                                     "exact_zero_strata": zero_rows, "exact_falsifying_strata": false_rows,
                                     "emitted_counterexample": actual["counterexample"],
                                     "native_derivation_from_expectation": exp["native_derivation"]}

    return {"status": "PASS" if all(a["passed"] for a in assertions) else "FAIL", "assertions": assertions,
            "complete_evidence_inventory": inventory, "claim_stratum_assessment": claim_details,
            "current_committed_hashes": committed_now, "current_frozen_hashes": frozen_now,
            "executions": executions, "generation": generation, "started": started,
            "independent_derivations": expected["independent_derivations"]}


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write-receipt", action="store_true")
    mode.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    result = assess()
    receipt_path = DEST / "FIRST_RUN.json"
    if args.write_receipt:
        if receipt_path.exists():
            raise RuntimeError("FIRST_RUN.json already exists; preserving its first assessment")
        generation = result["generation"]
        receipt = {"schema": "q102.blind_first_run/1", "attempt": 1, "status": result["status"],
                   "assessment_written_utc": datetime.now(timezone.utc).isoformat(),
                   "assertion_count": len(result["assertions"]), "assertions": result["assertions"],
                   "failures": [a for a in result["assertions"] if not a["passed"]],
                   "complete_execution_records": result["executions"],
                   "complete_evidence_inventory": result["complete_evidence_inventory"],
                   "claim_stratum_assessment": result["claim_stratum_assessment"],
                   "frozen_hashes_before": generation["before_generation_frozen_hashes"],
                   "frozen_hashes_after": result["current_frozen_hashes"],
                   "changed_frozen_files": [name for name, digest in generation["before_generation_frozen_hashes"].items() if result["current_frozen_hashes"][name] != digest],
                   "freeze_manifest_sha256_before": generation["freeze_manifest_sha256"],
                   "freeze_manifest_sha256_after": sha(PACKAGE / "FREEZE.json"),
                   "input_and_expectation_hashes_before": generation["committed_file_sha256"],
                   "input_and_expectation_hashes_after": result["current_committed_hashes"],
                   "generation_sha256": sha(DEST / "GENERATION.json"),
                   "attempt_start_sha256": sha(DEST / "ATTEMPT1_STARTED.json"),
                   "execution_records_sha256": sha(DEST / "execution-records.json"),
                   "author_sha256": sha(DEST / "author.py"), "runner_sha256": sha(DEST / "run_first.py"),
                   "assessor_sha256": sha(Path(__file__)),
                   "assessment_adapter_timing": "Written after engine/checker execution; inputs and independent expectations were not revised.",
                   "replay_command": "python3 -B -I holdout/assess.py --replay",
                   "replay_scope": "Reads recorded inputs, expectations, certificates, receipts, and execution logs; hashes frozen sources opaquely; never runs engine/checker.",
                   "independent_derivations": result["independent_derivations"],
                   "provenance_limits": generation["provenance_limits"]}
        receipt_path.write_text(json.dumps(receipt, indent=2, sort_keys=True)+"\n", encoding="utf-8")
        print(json.dumps({"attempt": 1, "status": receipt["status"], "assertions": receipt["assertion_count"],
                          "failures": len(receipt["failures"]), "FIRST_RUN_sha256": sha(receipt_path)}, sort_keys=True))
    else:
        receipt = load("FIRST_RUN.json")
        if receipt["assessor_sha256"] != sha(Path(__file__)) or receipt["assertions"] != result["assertions"] or receipt["status"] != result["status"]:
            raise RuntimeError("Recorded assessment does not replay exactly")
        if receipt["complete_evidence_inventory"] != result["complete_evidence_inventory"] or receipt["claim_stratum_assessment"] != result["claim_stratum_assessment"]:
            raise RuntimeError("Recorded complete-evidence references changed")
        print(json.dumps({"attempt": 1, "status": result["status"], "assertions": len(result["assertions"]),
                          "receipt_replayed_exactly": True, "engine_or_checker_executions": 0}, sort_keys=True))
    if result["status"] != "PASS":
        sys.exit(1)


if __name__ == "__main__":
    main()
