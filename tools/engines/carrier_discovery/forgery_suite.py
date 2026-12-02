#!/usr/bin/env python3
"""Adversarial Q97 certificate checks through isolated checker subprocesses.

Each case starts from a bundled valid certificate and makes a documented
mutation.  The suite never imports the engine or checker, never changes a
probe, and runs every checker invocation with -I in a temporary directory.
Its JSON receipt records the exact subprocess outputs and aggregate counts.
"""

import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def operation_slot(certificate, profile=None, kind=None, arity=None):
    arities = {operation["symbol"]: operation["arity"] for operation in certificate["spec"]["operations"]}
    for observation in certificate["observations"]:
        if profile is not None and observation["profile"] != profile:
            continue
        for symbol, program in observation["operations"].items():
            if kind is not None and program["kind"] != kind:
                continue
            if arity is not None and arities[symbol] != arity:
                continue
            return observation, symbol, program
    raise ValueError("test fixture has no requested native operation")


def replace_program(certificate, program, profile=None, kind=None, arity=None):
    observation, symbol, unused = operation_slot(certificate, profile, kind, arity)
    observation["operations"][symbol] = program


def first_relation(certificate, profile=None):
    for observation in certificate["observations"]:
        if profile is not None and observation["profile"] != profile:
            continue
        for symbol, atoms in observation["relations"].items():
            return observation, symbol, atoms
    raise ValueError("test fixture has no requested native relation")


def remove_obligation(certificate):
    target = next(index for index, obligation in enumerate(certificate["obligations"]) if obligation["kind"] == "nonrelation")
    del certificate["obligations"][target]

    def remap(indices):
        return [index - (1 if index > target else 0) for index in indices if index != target]

    for observation in certificate["observations"]:
        observation["covers"] = remap(observation["covers"])
    for result in list(certificate["profiles"].values()) + [certificate["combined"]]:
        result["uncovered"] = remap(result["uncovered"])
        result["status"] = "impossible" if result["uncovered"] else "realizable"


def remove_redundant_observation(certificate):
    removed = certificate["observations"].pop()
    identifier = removed["id"]
    for result in list(certificate["profiles"].values()) + [certificate["combined"]]:
        result["observation_ids"] = [value for value in result["observation_ids"] if value != identifier]
    if any(identifier in entry["observation_ids"] for entry in certificate["pareto"]):
        raise ValueError("fixture's last observation is used by a canonical Pareto witness")


def remove_equation_consistently(certificate):
    removed = certificate["spec"]["equations"].pop()["id"]
    certificate["spec_sha256"] = digest(certificate["spec"])
    for observation in certificate["observations"]:
        observation["absorption"] = [identifier for identifier in observation["absorption"] if identifier != removed]
    for entry in certificate["pareto"]:
        entry["absorption"] = [identifier for identifier in entry["absorption"] if identifier != removed]


def build_cases(directory):
    fixture_names = {
        "rectangular": "01_rectangular",
        "parity": "03_parity_group",
        "lattice": "05_distributive",
        "incidence": "09_incidence_parity",
        "split": "10_split",
        "none": "11_none",
        "negative_relations": "13_negative_relations",
        "nullary": "14_nullary_compatibility",
        "majority": "15_ternary_majority",
    }
    fixtures = {}
    source_paths = {}
    for key, name in fixture_names.items():
        certificate_path = directory.joinpath("probes", name + ".certificate.json")
        source_paths[key] = directory.joinpath("probes", name + ".spec.json")
        fixtures[key] = json.loads(certificate_path.read_text(encoding="utf-8"))
        if not source_paths[key].is_file():
            raise ValueError("missing source fixture: " + str(source_paths[key]))
    cases = []

    def add_case(name, key, mutation=None, accept=False, bound=True, binding_key=None, raw_mutation=None):
        document = copy.deepcopy(fixtures[key])
        original = canonical(document)
        if mutation is not None:
            mutation(document)
        payload = canonical(document)
        if raw_mutation is not None:
            payload = raw_mutation(payload)
        if not accept and binding_key is None and payload == original:
            raise ValueError("forgery mutation did not change its fixture: " + name)
        cases.append({
            "name": name,
            "payload": payload,
            "accept": accept,
            "source": source_paths[binding_key or key] if bound else None,
        })

    for key in fixture_names:
        add_case("control_" + key, key, accept=True)

    def table_opcode(document):
        observation, symbol, unused = operation_slot(document, "affine")
        source_operation = next(operation for operation in document["spec"]["operations"] if operation["symbol"] == symbol)
        observation["operations"][symbol] = {"kind": "table", "arity": source_operation["arity"], "table": source_operation["table"]}

    add_case("source_table_opcode", "rectangular", table_opcode)

    def hidden_table(document):
        unused_observation, unused_symbol, program = operation_slot(document, "affine")
        program["table"] = document["spec"]["operations"][0]["table"]

    add_case("hidden_table_in_literal", "rectangular", hidden_table)
    add_case("piecewise_lookup_opcode", "split", lambda document: replace_program(document, {"kind": "piecewise", "branches": [{"at": [0], "value": 1}, {"at": [1], "value": 0}]}, "affine"))
    add_case("interpolation_polynomial_opcode", "split", lambda document: replace_program(document, {"kind": "polynomial", "coefficients": [1, -1]}, "affine"))
    add_case("cross_coordinate_read_opcode", "split", lambda document: replace_program(document, {"kind": "coordinate", "coordinate": 1, "index": 0}, "affine"))

    def hidden_coordinate(document):
        operation_slot(document, "affine")[2]["coordinate"] = 1

    add_case("hidden_cross_coordinate_read", "split", hidden_coordinate)

    def false_impossibility(document):
        document["combined"]["status"] = "impossible"
        document["combined"]["uncovered"] = [0]

    add_case("false_combined_impossibility", "split", false_impossibility)

    def false_profile_impossibility(document):
        document["profiles"]["affine"]["status"] = "impossible"
        document["profiles"]["affine"]["uncovered"] = [0]

    add_case("false_profile_impossibility", "split", false_profile_impossibility)

    def false_possibility(document):
        document["combined"]["status"] = "realizable"
        document["combined"]["uncovered"] = []

    add_case("false_combined_realizability", "none", false_possibility)
    add_case("missing_observation_with_consistent_id_lists", "split", remove_redundant_observation)

    def repeated_observation(document):
        document["observations"].append(copy.deepcopy(document["observations"][-1]))

    add_case("duplicate_observation_record", "split", repeated_observation)

    def constant_coordinate(document):
        document["observations"][0]["map"] = [0] * len(document["spec"]["elements"])

    add_case("constant_coordinate_collision", "rectangular", constant_coordinate)

    def colliding_interpretation(document):
        observation = document["observations"][0]
        document["pareto"] = [{"cost": observation["cost"], "observation_ids": [observation["id"]], "absorption": observation["absorption"]}]

    add_case("colliding_four_state_interpretation", "rectangular", colliding_interpretation)

    def positive_relation_false(document):
        unused_observation, unused_symbol, atoms = first_relation(document, "order")
        atoms.append({"kind": "false"})
        atoms.sort(key=canonical)

    add_case("false_atom_on_positive_relation", "lattice", positive_relation_false)

    def weakened_relation(document):
        observation, symbol, unused = first_relation(document, "order")
        observation["relations"][symbol] = []

    add_case("omitted_strongest_relation_atom", "lattice", weakened_relation)
    add_case("omitted_negative_relation_obligation", "negative_relations", remove_obligation)

    def forged_negative_coverage(document):
        observation = next(entry for entry in document["observations"] if entry["profile"] == "affine")
        target = next(index for index, obligation in enumerate(document["obligations"]) if obligation["kind"] == "nonrelation" and index not in observation["covers"])
        observation["covers"].append(target)
        observation["covers"].sort()

    add_case("invented_negative_tuple_coverage", "incidence", forged_negative_coverage)

    def drop_equation_stale_hash(document):
        document["spec"]["equations"].pop()

    add_case("dropped_equation_with_stale_source_hash", "split", drop_equation_stale_hash)

    def drop_coordinate_ledger(document):
        document["observations"][0]["absorption"].pop()

    add_case("dropped_coordinate_absorption_law", "split", drop_coordinate_ledger)

    def drop_frontier_ledger(document):
        document["pareto"][0]["absorption"].pop()

    add_case("dropped_frontier_absorption_law", "split", drop_frontier_ledger)

    def false_source_equation(document):
        equation = document["spec"]["equations"][0]
        equation["variables"] = 1
        equation["left"] = {"var": 0}
        equation["right"] = {"element": 0}
        document["spec_sha256"] = digest(document["spec"])

    add_case("false_source_equation_after_rehash", "split", false_source_equation)

    def incorrect_pareto_cost(document):
        document["pareto"][0]["cost"][0] += 1

    add_case("incorrect_pareto_resource_cost", "split", incorrect_pareto_cost)
    add_case("missing_pareto_vector", "split", lambda document: document["pareto"].pop())
    add_case("entire_frontier_removed", "split", lambda document: document.update({"pareto": []}))

    def dominated_frontier_entry(document):
        observations = [entry for entry in document["observations"] if entry["profile"] == "affine"]
        document["pareto"].append({"cost": [2, 0, 0], "observation_ids": [entry["id"] for entry in observations], "absorption": observations[0]["absorption"]})
        document["pareto"].sort(key=lambda entry: entry["cost"])

    add_case("dominated_feasible_frontier_entry", "split", dominated_frontier_entry)

    def noncanonical_witness(document):
        entry = next(entry for entry in document["pareto"] if entry["cost"] == [1, 0, 0])
        entry["observation_ids"] = [observation["id"] for observation in document["observations"] if observation["profile"] == "affine"][-1:]

    add_case("noncanonical_equal_cost_witness", "split", noncanonical_witness)
    add_case("literal_index_out_of_range", "split", lambda document: replace_program(document, {"kind": "literal", "index": 1, "flip": 1}, "affine"))
    add_case("literal_negative_index", "split", lambda document: replace_program(document, {"kind": "literal", "index": -1, "flip": 1}, "affine"))
    add_case("lattice_index_out_of_range", "lattice", lambda document: replace_program(document, {"kind": "lattice", "antichain": [[2]]}, "order"))
    add_case("lattice_duplicate_antichain_set", "lattice", lambda document: replace_program(document, {"kind": "lattice", "antichain": [[0], [0]]}, "order"))
    add_case("lattice_nonminimal_antichain", "lattice", lambda document: replace_program(document, {"kind": "lattice", "antichain": [[0], [0, 1]]}, "order"))
    add_case("parity_index_out_of_range", "parity", lambda document: replace_program(document, {"kind": "parity", "constant": 0, "variables": [2]}, "wiring", arity=2))
    add_case("parity_repeated_variable", "parity", lambda document: replace_program(document, {"kind": "parity", "constant": 0, "variables": [0, 0]}, "wiring", arity=2))
    add_case("endpoint_out_of_range", "split", lambda document: replace_program(document, {"kind": "constant", "value": 2}, "affine"))
    add_case("valid_native_program_wrong_source_semantics", "split", lambda document: replace_program(document, {"kind": "literal", "index": 0, "flip": 0}, "affine"))

    def replace_cost_token(payload, replacement):
        needle = '"cost":[1,0,0]'
        if needle not in payload:
            raise ValueError("float-token fixture has no expected cost")
        return payload.replace(needle, '"cost":[' + replacement + ',0,0]', 1)

    add_case("floating_point_json_token", "split", raw_mutation=lambda payload: replace_cost_token(payload, "1.0"))
    add_case("exponential_json_token", "split", raw_mutation=lambda payload: replace_cost_token(payload, "1e0"))
    add_case("nan_json_token", "split", raw_mutation=lambda payload: replace_cost_token(payload, "NaN"))
    add_case("infinity_json_token", "split", raw_mutation=lambda payload: replace_cost_token(payload, "Infinity"))

    def boolean_coordinate_bit(document):
        document["observations"][0]["map"][0] = False

    add_case("boolean_coordinate_bit", "split", boolean_coordinate_bit)

    def boolean_native_scalar(document):
        operation_slot(document, "affine")[2]["flip"] = True

    add_case("boolean_native_flip", "split", boolean_native_scalar)

    def boolean_source_arity(document):
        document["spec"]["operations"][0]["arity"] = True
        document["spec_sha256"] = digest(document["spec"])

    add_case("boolean_source_arity_after_rehash", "split", boolean_source_arity)

    def duplicate_root_key(payload):
        needle = '"schema":"q97.certificate/1"'
        return payload.replace(needle, needle + "," + needle, 1)

    add_case("duplicate_certificate_json_key", "split", raw_mutation=duplicate_root_key)

    def duplicate_native_key(payload):
        needle = '"kind":"literal"'
        return payload.replace(needle, needle + "," + needle, 1)

    add_case("duplicate_native_json_key", "split", raw_mutation=duplicate_native_key)

    def duplicate_source_key(payload):
        needle = '"schema":"q97.spec/1"'
        return payload.replace(needle, needle + "," + needle, 1)

    add_case("duplicate_source_json_key", "split", raw_mutation=duplicate_source_key)
    add_case("unknown_certificate_field", "split", lambda document: document.update({"trusted": True}))

    def unknown_source_field(document):
        document["spec"]["domain"] = "arbitrary"
        document["spec_sha256"] = digest(document["spec"])

    add_case("unknown_source_field_after_rehash", "split", unknown_source_field)

    def unknown_observation_field(document):
        document["observations"][0]["proof_override"] = True

    add_case("unknown_observation_field", "split", unknown_observation_field)

    def missing_operation_reference(document):
        observation, symbol, program = operation_slot(document, "affine")
        del observation["operations"][symbol]
        observation["operations"][symbol + "?"] = program

    add_case("undefined_native_operation_reference", "split", missing_operation_reference)
    add_case("forged_source_digest", "split", lambda document: document.update({"spec_sha256": "0" * 64}))

    def later_commutative_witness(document):
        operation = document["spec"]["operations"][0]
        result = document["invariants"]["operations"][operation["symbol"]]["commutative"]
        witness = result["witness"]
        if result["holds"] or witness[0] >= witness[1]:
            raise ValueError("fixture lacks the expected first asymmetric pair")
        result["witness"] = list(reversed(witness))

    add_case("valid_but_not_first_invariant_counterexample", "rectangular", later_commutative_witness)

    def entropic_false_claim(document):
        entry = document["invariants"]["entropic_pairs"][0]
        entry["holds"] = not entry["holds"]
        entry["witness"] = [] if not entry["holds"] else None

    add_case("false_entropic_invariant", "rectangular", entropic_false_claim)

    def incorrect_coordinate_cost(document):
        document["observations"][0]["cost"][0] += 1

    add_case("incorrect_coordinate_cost", "split", incorrect_coordinate_cost)

    # These paired controls demonstrate the explicit input-authentication
    # boundary: a valid certificate for a different model remains valid by
    # itself, but cannot certify the original externally supplied source.
    add_case("control_consistent_dropped_law_unbound", "split", remove_equation_consistently, accept=True, bound=False)
    add_case("consistent_dropped_law_bound_to_original", "split", remove_equation_consistently)
    add_case("control_substituted_source_unbound", "nullary", accept=True, bound=False)
    add_case("substituted_source_bound_to_original", "nullary", binding_key="split")
    return cases


def run_suite(directory):
    checker = directory.joinpath("checker.py")
    if not checker.is_file():
        raise ValueError("missing standalone checker")
    cases = build_cases(directory)
    results = []
    with tempfile.TemporaryDirectory(prefix="q97-forgeries-") as temporary:
        temporary_path = Path(temporary)
        for index, case in enumerate(cases):
            certificate_path = temporary_path.joinpath(str(index).zfill(3) + ".json")
            certificate_path.write_text(case["payload"] + "\n", encoding="utf-8")
            command = [sys.executable, "-I", str(checker), str(certificate_path)]
            if case["source"] is not None:
                command += ["--spec", str(case["source"])]
            result = subprocess.run(command, cwd=temporary_path, capture_output=True, text=True, check=False)
            if case["accept"]:
                passed = result.returncode == 0 and result.stderr == ""
                try:
                    reported = json.loads(result.stdout)
                    passed = passed and type(reported) is dict and reported.get("ok") is True
                except (ValueError, TypeError):
                    passed = False
            else:
                passed = result.returncode == 2 and result.stderr == ""
                try:
                    reported = json.loads(result.stdout)
                    passed = passed and type(reported) is dict and reported.get("ok") is False and type(reported.get("error")) is str and bool(reported["error"])
                except (ValueError, TypeError):
                    passed = False
            results.append({
                "name": case["name"],
                "expected": "accept" if case["accept"] else "reject",
                "bound_to_source": case["source"] is not None,
                "certificate_sha256": hashlib.sha256((case["payload"] + "\n").encode("utf-8")).hexdigest(),
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "passed": passed,
            })
    passed_count = sum(1 for result in results if result["passed"])
    return {
        "schema": "q97.forgery-receipt/1",
        "ok": passed_count == len(results),
        "counts": {
            "total": len(results),
            "passed": passed_count,
            "failed": len(results) - passed_count,
            "accepted_controls": sum(1 for result in results if result["passed"] and result["expected"] == "accept"),
            "rejected_forgeries": sum(1 for result in results if result["passed"] and result["expected"] == "reject"),
        },
        "cases": results,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", help="also write the exact stdout JSON receipt to this path")
    arguments = parser.parse_args(argv)
    try:
        receipt = run_suite(Path(__file__).resolve().parent)
        output = canonical(receipt) + "\n"
        if arguments.receipt is not None:
            Path(arguments.receipt).write_text(output, encoding="utf-8")
        sys.stdout.write(output)
        return 0 if receipt["ok"] else 1
    except (OSError, ValueError, KeyError, StopIteration) as error:
        sys.stderr.write("forgery_suite: " + (str(error) or type(error).__name__) + "\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
