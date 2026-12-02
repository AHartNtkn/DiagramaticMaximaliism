#!/usr/bin/env python3
"""Adversarial standalone verification; all generated files are temporary."""

import argparse
import copy
import hashlib
import itertools
import json
import pathlib
import runpy
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def canon(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def source_hash(source):
    return hashlib.sha256(canon(source).encode()).hexdigest()


def digest_tree():
    return {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in ROOT.rglob("*") if path.is_file()}


def profile_index(certificate, family=None, key=None, status="realized", kind=None):
    for index, record in enumerate(certificate["profiles"]):
        if key is not None and record["key"] != key:
            continue
        if family is not None and record["family"] != family:
            continue
        if status is not None and record["status"] != status:
            continue
        if kind is not None and not any(op["kind"] == kind for op in record["witness"]["operations"]):
            continue
        return index
    raise ValueError("required baseline profile was not discovered: " + str((family, key, kind)))


def set_path(value, path, replacement):
    target = value
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = replacement


def repair_frontier(certificate):
    realized = [record for record in certificate["profiles"] if record["status"] == "realized"]

    def dominates(a, b):
        return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))

    certificate["frontier"] = sorted(record["key"] for record in realized
                                    if not any(dominates(other["cost"], record["cost"])
                                               for other in realized))


def compile_source(source, label, directory, timeout):
    path = directory / (label + ".source.json")
    path.write_text(canon(source) + "\n", encoding="utf-8")
    completed = subprocess.run([sys.executable, "-I", str(ROOT / "engine.py"), str(path)],
                               cwd=directory, capture_output=True, text=True,
                               timeout=timeout, check=False)
    require(completed.returncode == 0, "baseline compilation failed: " + label + "\n" + completed.stderr)
    result = json.loads(completed.stdout)
    require(result.get("schema") == "q101.certificate/1", "baseline returned the wrong certificate schema")
    return result


def invoke_checker(source_text, certificate_text, label, directory, checker, optimize, timeout):
    source = directory / (label + ".input.json")
    certificate = directory / (label + ".certificate.json")
    source.write_text(source_text + "\n", encoding="utf-8")
    certificate.write_text(certificate_text + "\n", encoding="utf-8")
    command = [sys.executable, "-I"] + (["-O"] if optimize else [])
    command += [str(checker), str(source), str(certificate)]
    return subprocess.run(command, cwd=directory, capture_output=True, text=True,
                          timeout=timeout, check=False)


def build_cases(baselines, helpers):
    cases = []

    def add(label, baseline, mutation=None, source_text=None, certificate_text=None, reason=None):
        source, certificate = copy.deepcopy(baselines[baseline])
        if mutation is not None:
            mutation(source, certificate)
        cases.append((label, canon(source) if source_text is None else source_text,
                      canon(certificate) if certificate_text is None else certificate_text, reason))

    c1 = baselines["p001"][1]
    c3 = baselines["p003"][1]
    c6 = baselines["p006"][1]
    c8 = baselines["p008"][1]
    a1 = profile_index(c1, family="affine", kind="aff")
    e1 = profile_index(c1, family="euclidean", kind="iso")
    h3 = profile_index(c3, family="householder")
    o6 = profile_index(c6, family="order")
    m8 = profile_index(c8, family="mixed")

    def corrupt_quotient(source, certificate):
        entry = certificate["universal_affine"]["quotient_matrix"][0][0]
        entry[0] += entry[1]

    add("invalid_matrix_quotient", "p001", corrupt_quotient)

    def corrupt_kernel(source, certificate):
        certificate["universal_affine"]["kernel_rref"][0][0] = [0, 1]

    add("invalid_stable_affine_kernel", "p003", corrupt_kernel)

    def corrupt_affine_operation(source, certificate):
        entry = certificate["universal_affine"]["native_operations"][0]["matrices"][0][0][0]
        entry[0] += entry[1]

    add("invalid_universal_native_matrix", "p001", corrupt_affine_operation)

    def nonorthogonal(source, certificate):
        matrix = certificate["profiles"][e1]["witness"]["operations"][0]["matrix"]
        matrix[0][0] = 2

    add("nonorthogonal_euclidean_program", "p001", nonorthogonal)
    add("nonPSD_Householder_Gram", "p003",
        lambda s, c: set_path(c, ["profiles", h3, "witness", "gram", 0, 0], [-1, 1]), reason="Gram")
    add("false_PSD_euclidean_Gram", "p001",
        lambda s, c: set_path(c, ["profiles", e1, "witness", "gram"],
                             [[[0, 1] for _ in s["elements"]] for _ in s["elements"]]), reason="Gram")
    add("Gram_zero_denominator", "p003",
        lambda s, c: set_path(c, ["profiles", h3, "witness", "gram", 0, 0], [1, 0]))
    add("dropped_native_relation", "p006",
        lambda s, c: set_path(c, ["profiles", o6, "witness", "relations"], []))
    add("dropped_universal_relation", "p006",
        lambda s, c: set_path(c, ["universal_affine", "relation_forcing"], []))

    def false_relation(source, certificate):
        record = certificate["profiles"][o6]
        descriptor = helpers["profile_by_key"](record["key"])
        points = helpers["points_for"](record["key"])
        embedding = record["witness"]["embedding"]
        declaration = source["relations"][0]
        n = len(embedding)
        for predicate, table in helpers["relation_programs"](record["key"], declaration["arity"]):
            values = [int(helpers["eval_relation"](predicate,
                      [points[embedding[i]] for i in args], descriptor))
                      for args in itertools.product(range(n), repeat=declaration["arity"])]
            if values != declaration["table"]:
                record["witness"]["relations"][0] = predicate
                return
        raise ValueError("no alternate allowed predicate for relation forgery")

    add("allowed_but_false_relation", "p006", false_relation, reason="relation truth")
    add("dropped_source_relation_binding", "p006", lambda s, c: s.update(relations=[]), reason="source hash")
    add("dropped_source_equation_binding", "p001", lambda s, c: s.update(equations=[]), reason="source hash")
    add("dropped_absorbed_equation", "p001",
        lambda s, c: set_path(c, ["profiles", a1, "absorbed"], []))

    def false_exhaustion(index):
        def change(source, certificate):
            record = certificate["profiles"][index]
            descriptor = helpers["profile_by_key"](record["key"])
            opdata, reldata = helpers["prepared"](source, descriptor)
            certificate["profiles"][index] = {
                "key": record["key"], "family": record["family"], "status": "impossible",
                "obstruction": {"kind": "exhausted-frozen-grammar", "scope": certificate["policy"],
                                "operation_candidates": [len(group) for group in opdata],
                                "relation_candidates": [len(group) for group in reldata]}}
            repair_frontier(certificate)
        return change

    add("false_affine_exhaustion_exact_counts", "p001", false_exhaustion(a1), reason="false impossibility")
    add("false_reflection_exhaustion_exact_counts", "p003", false_exhaustion(h3), reason="false impossibility")

    def false_collapse(source, certificate):
        certificate["universal_affine"]["collapse_pairs"] = [[0, 1]]
        for index, record in enumerate(certificate["profiles"]):
            if record["family"] in {"affine", "euclidean"}:
                certificate["profiles"][index] = {
                    "key": record["key"], "family": record["family"], "status": "impossible",
                    "obstruction": {"kind": "universal-affine-collapse", "pair": [0, 1]}}
        repair_frontier(certificate)

    add("false_universal_collapse_obstruction", "p001", false_collapse)

    def collision(source, certificate):
        embedding = certificate["profiles"][a1]["witness"]["embedding"]
        embedding[1] = embedding[0]

    add("coordinate_collision", "p001", collision)

    def one_hot(source, certificate):
        key = "euclidean:3:2"
        index = profile_index(certificate, key=key, status=None)
        descriptor = helpers["profile_by_key"](key)
        points = helpers["points_for"](key)
        embedding = [points.index(tuple(int(i == j) for j in range(3))) for i in range(3)]
        operation = source["operations"][0]
        matrix = [[int(operation["table"][j] == i) for j in range(3)] for i in range(3)]
        program = {"kind": "iso", "matrix": matrix, "offset": [0, 0, 0]}
        certificate["profiles"][index] = {
            "key": key, "family": "euclidean", "status": "realized",
            "cost": helpers["cost"](descriptor, [program]),
            "absorbed": list(range(len(source["equations"]))),
            "witness": {"embedding": embedding, "operations": [program], "relations": [],
                        "gram": [[[int(i == j), 1] for j in range(3)] for i in range(3)]}}
        repair_frontier(certificate)

    add("genuine_one_hot_isometric_embedding", "p001", one_hot, reason="indicator")
    add("Kronecker_delta_program", "p008",
        lambda s, c: set_path(c, ["profiles", m8, "witness", "operations", 0],
                             {"kind": "delta", "source_element": s["elements"][0]}))
    add("lookup_table_program", "p008",
        lambda s, c: set_path(c, ["profiles", m8, "witness", "operations", 0],
                             {"kind": "lookup", "table": list(s["operations"][0]["table"])}))

    def smuggled_coefficients(source, certificate):
        certificate["profiles"][a1]["witness"]["operations"][0]["coefficient_payload"] = source["operations"][0]["table"]

    add("smuggled_source_indexed_coefficients", "p001", smuggled_coefficients)
    add("source_domain_hint", "p001", lambda s, c: s.update(domain="affine"))
    add("source_supplied_coordinates", "p001", lambda s, c: s.update(coordinates=[[1, 0], [0, 1], [1, 1]]))

    def extra_witness(source, certificate):
        certificate["profiles"][a1]["witness"]["coordinate_pool"] = [[1, 0], [0, 1]]

    add("witness_supplied_coordinate_pool", "p001", extra_witness)
    add("unknown_certificate_field", "p001", lambda s, c: c.update(trusted=True))

    def extra_profile(source, certificate):
        certificate["profiles"][a1]["trusted"] = True

    add("unknown_profile_field", "p001", extra_profile)
    add("source_boolean_as_arity", "p001",
        lambda s, c: set_path(s, ["operations", 0, "arity"], True))
    add("boolean_as_embedding_index", "p001",
        lambda s, c: set_path(c, ["profiles", a1, "witness", "embedding", 0], False))
    add("boolean_as_cost", "p001",
        lambda s, c: set_path(c, ["profiles", a1, "cost", 0], True))
    add("boolean_as_absorbed_index", "p001",
        lambda s, c: set_path(c, ["profiles", a1, "absorbed", 0], False))

    def boolean_exhaustion(source, certificate):
        for record in certificate["profiles"]:
            if record["status"] == "impossible" and record["obstruction"]["kind"] == "exhausted-frozen-grammar":
                counts = record["obstruction"]["operation_candidates"]
                for index, value in enumerate(counts):
                    if value in (0, 1):
                        counts[index] = bool(value)
                        return
        raise ValueError("no zero/one exhaustion count for type forgery")

    add("boolean_as_exhaustion_count", "p003", boolean_exhaustion)

    def boolean_collapsed_pair(source, certificate):
        for record in certificate["profiles"]:
            if record["status"] == "impossible" and record["obstruction"]["kind"] == "universal-affine-collapse":
                record["obstruction"]["pair"] = [False, True]
                return
        raise ValueError("no universal-collapse profile for type forgery")

    add("boolean_as_collapse_pair", "p003", boolean_collapsed_pair)

    def changed_cost(source, certificate):
        certificate["profiles"][a1]["cost"][2] += 1

    add("tampered_arithmetic_cost", "p001", changed_cost)
    add("dropped_frontier", "p001", lambda s, c: c.update(frontier=[]))
    add("added_false_frontier_member", "p001",
        lambda s, c: c["frontier"].append(c["profiles"][0]["key"]))
    add("dropped_profile", "p001", lambda s, c: c["profiles"].pop())
    add("dropped_native_operation", "p001",
        lambda s, c: set_path(c, ["profiles", a1, "witness", "operations"], []))
    add("changed_frozen_policy", "p001", lambda s, c: c.update(policy="q101.unrestricted/1"))
    add("wrong_source_digest", "p001", lambda s, c: c.update(source_sha256="0" * 64))

    source_text = canon(baselines["p001"][0])
    certificate_text = canon(c1)
    add("lone_surrogate_element_label", "p001",
        source_text=source_text.replace(json.dumps(baselines["p001"][0]["elements"][0]), json.dumps(chr(0xD800)), 1),
        reason="invalid element label")
    add("lone_surrogate_operation_label", "p001",
        source_text=source_text.replace(json.dumps(baselines["p001"][0]["operations"][0]["symbol"]), json.dumps(chr(0xDFFF))),
        reason="invalid or duplicate symbol")
    add("duplicate_source_JSON_key", "p001",
        source_text='{"schema":"q101.spec/1",' + source_text[1:])
    add("duplicate_certificate_JSON_key", "p001",
        certificate_text='{"schema":"q101.certificate/1",' + certificate_text[1:])
    require('"arity":1' in source_text, "unary source token missing")
    add("floating_point_source_number", "p001",
        source_text=source_text.replace('"arity":1', '"arity":1.0', 1))
    add("exponential_source_number", "p001",
        source_text=source_text.replace('"arity":1', '"arity":1e0', 1))
    add("NaN_certificate_number", "p001",
        certificate_text='{"unexpected":NaN,' + certificate_text[1:])
    add("infinite_certificate_number", "p001",
        certificate_text='{"unexpected":Infinity,' + certificate_text[1:])

    def finite_only_mediality(source, certificate):
        old = copy.deepcopy(c3["profiles"][h3])
        old["absorbed"] = list(range(len(source["equations"])))
        index = profile_index(certificate, key=old["key"], status=None)
        certificate["profiles"][index] = old
        certificate["source_sha256"] = source_hash(source)
        repair_frontier(certificate)

    add("finite_medial_law_forged_as_ambient_Householder_law", "p003-medial",
        finite_only_mediality, reason="full ambient")

    def hard_realization(source, certificate):
        record = copy.deepcopy(c8["profiles"][m8])
        index = profile_index(certificate, key=record["key"], status=None)
        record["witness"]["embedding"] = [0, 1, 0]
        record["absorbed"] = list(range(len(source["equations"])))
        certificate["profiles"][index] = record
        repair_frontier(certificate)

    add("forged_hard_theory_realization", "p009", hard_realization)
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=int, default=240)
    args = parser.parse_args()
    require(args.timeout > 0, "timeout must be positive")
    require((ROOT / "engine.py").is_file() and (ROOT / "checker.py").is_file(),
            "engine.py and checker.py must exist")
    initial_digest = digest_tree()
    failures = []
    with tempfile.TemporaryDirectory(prefix="q101-forgeries-") as temporary:
        directory = pathlib.Path(temporary)
        checker = directory / "checker.py"
        shutil.copyfile(ROOT / "checker.py", checker)
        helpers = runpy.run_path(str(checker))
        baselines = {}
        for key in ("p001", "p003", "p006", "p008", "p009"):
            source = json.loads((ROOT / "probes" / (key + ".json")).read_text(encoding="utf-8"))
            baselines[key] = (source, compile_source(source, key, directory, args.timeout))
        medial = copy.deepcopy(baselines["p003"][0])
        symbol = medial["operations"][0]["symbol"]
        x, y, z, w = (["v", i] for i in range(4))

        def op(a, b):
            return ["op", symbol, a, b]

        medial["equations"].append({"variables": 4, "left": op(op(x, y), op(z, w)),
                                     "right": op(op(x, z), op(y, w))})
        baselines["p003-medial"] = (medial, compile_source(medial, "p003-medial", directory, args.timeout))
        for key, (source, certificate) in baselines.items():
            for optimized in (False, True):
                result = invoke_checker(canon(source), canon(certificate), "control-" + key,
                                        directory, checker, optimized, args.timeout)
                require(result.returncode == 0, "valid control rejected: " + key + "\n" + result.stderr)
                require(json.loads(result.stdout).get("valid") is True, "valid control lacks a true verdict")
            print("PASS valid control " + key)
        cases = build_cases(baselines, helpers)
        for label, source_text, certificate_text, reason in cases:
            rejected = True
            for optimized in (False, True):
                result = invoke_checker(source_text, certificate_text, label, directory,
                                        checker, optimized, args.timeout)
                mode = "-I -O" if optimized else "-I"
                if result.returncode == 0:
                    failures.append(label + " accepted under " + mode)
                    rejected = False
                    continue
                try:
                    verdict = json.loads(result.stderr)
                except ValueError:
                    failures.append(label + " crashed without a rejection verdict under " + mode
                                    + ": " + result.stderr[-500:])
                    rejected = False
                    continue
                if verdict.get("valid") is not False:
                    failures.append(label + " lacks an explicit false verdict under " + mode)
                    rejected = False
                elif reason is not None and reason not in verdict.get("error", ""):
                    failures.append(label + " rejected for an unintended reason under " + mode
                                    + ": " + str(verdict.get("error")))
                    rejected = False
            if rejected:
                print("PASS " + label + " (both isolated modes)")
        if digest_tree() != initial_digest:
            failures.append("the forgery run changed files in the delivered bundle")
        for failure in failures:
            print("FAIL: " + failure, file=sys.stderr)
        require(not failures, str(len(failures)) + " adversarial checks failed")
        print("PASS: " + str(len(cases)) + " forgeries rejected in each of two isolated modes; "
              + str(2 * len(baselines)) + " valid controls accepted; bundle unchanged")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        print("FAIL: " + str(error), file=sys.stderr)
        raise SystemExit(1)
