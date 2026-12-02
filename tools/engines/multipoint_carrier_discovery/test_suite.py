#!/usr/bin/env python3
"""Replay opaque probes without changing any file in the delivered bundle."""

import argparse
import ast
import hashlib
import itertools
import json
import pathlib
import random
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
FAMILIES = {"affine", "euclidean", "order", "mixed", "permutation",
            "householder", "projective_q", "projective_fp"}


def fail(message):
    raise ValueError(message)


def read_json(path):
    def reject_number(value):
        fail("noninteger JSON number: " + value)
    return json.loads(path.read_text(encoding="utf-8"), parse_float=reject_number,
                      parse_constant=reject_number)


def write_json(path, value):
    path.write_text(json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n",
                    encoding="utf-8")


def tree_digest():
    return {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in ROOT.rglob("*") if path.is_file()}


def source_term(term, assignment, operations, n):
    if type(term) is not list or not term:
        fail("malformed source term")
    if term[0] == "v":
        if (len(term) != 2 or type(term[1]) is not int
                or not 0 <= term[1] < len(assignment)):
            fail("malformed source variable")
        return assignment[term[1]]
    if len(term) < 2 or term[0] != "op" or term[1] not in operations:
        fail("malformed source operation term")
    operation = operations[term[1]]
    if len(term) != operation["arity"] + 2:
        fail("source term arity mismatch")
    index = 0
    for child in term[2:]:
        index = index * n + source_term(child, assignment, operations, n)
    return operation["table"][index]


def validate_source(spec):
    if type(spec) is not dict or set(spec) != {
            "schema", "elements", "operations", "relations", "equations"}:
        fail("source has missing or additional fields")
    if spec["schema"] != "q101.spec/1":
        fail("unexpected source schema")
    elements = spec["elements"]
    if (type(elements) is not list or len(elements) < 2
            or any(type(x) is not str or not x for x in elements)
            or len(set(elements)) != len(elements)):
        fail("invalid source element list")
    n = len(elements)
    symbols = set()
    for field, allowed_arity in (("operations", {0, 1, 2}),
                                 ("relations", {1, 2, 3})):
        if type(spec[field]) is not list:
            fail("invalid source symbol list")
        for record in spec[field]:
            if type(record) is not dict or set(record) != {"symbol", "arity", "table"}:
                fail("invalid source symbol record")
            symbol, arity, table = record["symbol"], record["arity"], record["table"]
            if type(symbol) is not str or not symbol or symbol in symbols:
                fail("invalid or duplicate source symbol")
            symbols.add(symbol)
            if type(arity) is not int or arity not in allowed_arity:
                fail("invalid source arity")
            if type(table) is not list or len(table) != n ** arity:
                fail("source table length mismatch")
            bound = n if field == "operations" else 2
            if any(type(x) is not int or not 0 <= x < bound for x in table):
                fail("invalid source table entry")
    operations = {op["symbol"]: op for op in spec["operations"]}
    if type(spec["equations"]) is not list:
        fail("invalid source equation list")
    for equation in spec["equations"]:
        if type(equation) is not dict or set(equation) != {"variables", "left", "right"}:
            fail("invalid source equation record")
        count = equation["variables"]
        if type(count) is not int or count < 0:
            fail("invalid equation variable count")
        for assignment in itertools.product(range(n), repeat=count):
            if source_term(equation["left"], assignment, operations, n) != source_term(
                    equation["right"], assignment, operations, n):
                fail("a supplied source equation is false")


def hostile_rename(spec, seed):
    rng = random.Random(seed)
    n = len(spec["elements"])
    old_to_new = list(range(n))
    rng.shuffle(old_to_new)
    new_to_old = [old_to_new.index(i) for i in range(n)]
    symbols = [record["symbol"] for field in ("operations", "relations")
               for record in spec[field]]
    renamed = {symbol: "z" + format(rng.getrandbits(96), "024x") for symbol in symbols}

    def term(t):
        return list(t) if t[0] == "v" else ["op", renamed[t[1]]] + [term(x) for x in t[2:]]

    result = {"schema": spec["schema"],
              "elements": ["u" + format(rng.getrandbits(96), "024x") for _ in range(n)],
              "operations": [], "relations": [], "equations": []}
    for field in ("operations", "relations"):
        for record in spec[field]:
            table = []
            for arguments in itertools.product(range(n), repeat=record["arity"]):
                index = 0
                for argument in arguments:
                    index = index * n + new_to_old[argument]
                value = record["table"][index]
                table.append(old_to_new[value] if field == "operations" else value)
            result[field].append({"symbol": renamed[record["symbol"]],
                                  "arity": record["arity"], "table": table})
        rng.shuffle(result[field])
    for equation in spec["equations"]:
        result["equations"].append({"variables": equation["variables"],
                                    "left": term(equation["left"]),
                                    "right": term(equation["right"])})
    rng.shuffle(result["equations"])
    return result


def static_audit(path, source_names):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assert):
            fail(path.name + " has an assert statement")
        if isinstance(node, ast.Constant):
            if type(node.value) is float:
                fail(path.name + " has a floating-point constant")
            if type(node.value) is str and node.value in source_names:
                fail(path.name + " mentions an opaque source name")
        if isinstance(node, ast.Import):
            modules = [name.name.split(".")[0] for name in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                fail(path.name + " uses a relative import")
            modules = [node.module.split(".")[0]]
        else:
            modules = []
        for module in modules:
            if module not in sys.stdlib_module_names:
                fail(path.name + " imports a non-stdlib or sibling module " + module)


def call(command, cwd, timeout):
    completed = subprocess.run(command, cwd=cwd, text=True, capture_output=True,
                               timeout=timeout, check=False)
    if completed.returncode:
        fail("command failed: " + " ".join(command) + "\n" + completed.stdout[-3000:]
             + completed.stderr[-3000:])
    try:
        return json.loads(completed.stdout)
    except (ValueError, TypeError) as error:
        fail("command did not return JSON: " + str(error) + "\n" + completed.stdout[-1000:])


def inspect_certificate(cert, expected):
    if type(cert) is not dict or cert.get("schema") != "q101.certificate/1":
        fail("unexpected certificate schema")
    profiles = cert.get("profiles")
    if type(profiles) is not list or not profiles:
        fail("certificate has no profile results")
    keys = set()
    by_family = {family: [] for family in FAMILIES}
    realized = []
    invariant = []
    for profile in profiles:
        key, family = profile.get("key"), profile.get("family")
        status = profile.get("status")
        if type(key) is not str or key in keys or family not in FAMILIES:
            fail("invalid or duplicate profile identity")
        if status not in {"realized", "impossible"}:
            fail("unknown profile status")
        keys.add(key)
        by_family[family].append(status)
        cost = profile.get("cost")
        if status == "realized":
            if (type(cost) is not list or len(cost) != 4
                    or any(type(x) is not int or x < 0 for x in cost)):
                fail("invalid realized profile cost")
            if type(profile.get("witness")) is not dict:
                fail("realized profile lacks witness")
            realized.append((key, cost))
        invariant.append((key, family, status, tuple(cost) if cost is not None else None))
    if any(not statuses for statuses in by_family.values()):
        fail("at least one declared family was omitted")
    for family in expected.get("realized", []):
        if "realized" not in by_family[family]:
            fail("expected realization is missing for " + family)
    for family in expected.get("impossible", []):
        if "realized" in by_family[family]:
            fail("expected obstruction was not reported for " + family)
    if expected.get("all_impossible") and realized:
        fail("hard theory was incorrectly realized")

    def dominates(a, b):
        return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))

    frontier = sorted(key for key, cost in realized
                      if not any(dominates(other, cost) for other_key, other in realized))
    actual = cert.get("frontier")
    if type(actual) is not list or sorted(actual) != frontier:
        fail("certificate frontier is not the exact componentwise Pareto frontier")
    return sorted(invariant)


def replay(spec, expected, directory, serial, timeout, checker):
    validate_source(spec)
    if expected.get("nonmedial"):
        binary = [operation for operation in spec["operations"] if operation["arity"] == 2]
        if len(binary) != 1:
            fail("nonmedial probe must have exactly one binary operation")
        n = len(spec["elements"])
        table = binary[0]["table"]

        def operation(a, b):
            return table[a * n + b]

        if not any(operation(operation(a, b), operation(c, d)) !=
                   operation(operation(a, c), operation(b, d))
                   for a, b, c, d in itertools.product(range(n), repeat=4)):
            fail("the matrix-affine probe unexpectedly satisfies mediality")
    source_path = directory / ("source-" + str(serial) + ".json")
    certificate_path = directory / ("certificate-" + str(serial) + ".json")
    write_json(source_path, spec)
    certificate = call([sys.executable, "-I", str(ROOT / "engine.py"), str(source_path)],
                       directory, timeout)
    invariant = inspect_certificate(certificate, expected)
    write_json(certificate_path, certificate)
    for mode in ([], ["-O"]):
        call([sys.executable, "-I"] + mode +
             [str(checker), str(source_path), str(certificate_path)], directory, timeout)
    return invariant


def check_freeze(required):
    manifest_path=ROOT / "FREEZE.json"
    if not manifest_path.is_file():
        if required:
            fail("freeze manifest is required")
        return
    manifest=read_json(manifest_path)
    if manifest.get("schema") != "q101.freeze/1" or type(manifest.get("files")) is not dict:
        fail("malformed freeze manifest")
    for name,wanted in manifest["files"].items():
        relative=pathlib.PurePosixPath(name)
        if relative.is_absolute() or ".." in relative.parts:
            fail("unsafe freeze path")
        path=ROOT / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != wanted:
            fail("frozen file changed: " + name)
    if not {"engine.py","checker.py","PROOFS.md","SCHEMA.md"} <= set(manifest["files"]):
        fail("required core file omitted from freeze")
    if required:
        pre=read_json(ROOT / "holdout" / "pre-execution.json")
        if pre.get("schema") != "q101.holdout-pre-execution/1":
            fail("invalid holdout pre-execution schema")
        if pre.get("freeze_sha256") != hashlib.sha256(manifest_path.read_bytes()).hexdigest():
            fail("holdouts bind a different freeze")
        sources=sorted((ROOT / "holdout").glob("*.spec.json"))
        wanted={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
        if pre.get("specs") != wanted:
            fail("holdout pre-execution hashes differ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", action="append", default=[], help="probe stem, e.g. p001")
    parser.add_argument("--skip-renamings", action="store_true", help="omit secondary opaque relabelings")
    parser.add_argument("--require-holdout", action="store_true")
    parser.add_argument("--timeout", type=int, default=240)
    arguments = parser.parse_args()
    if arguments.timeout < 1:
        fail("timeout must be a positive integer")
    for filename in ("engine.py", "checker.py"):
        if not (ROOT / filename).is_file():
            fail(filename + " has not been implemented")
    expectation_path = ROOT / "probes" / "EXPECTATIONS.json"
    if not expectation_path.is_file():
        fail("initial opaque probes have not been generated")
    check_freeze(arguments.require_holdout)
    expectations = read_json(expectation_path)
    paths = sorted((ROOT / "probes").glob("p*.json"))
    if arguments.only:
        paths = [path for path in paths if path.stem in arguments.only]
        if set(arguments.only) != {path.stem for path in paths}:
            fail("unknown --only probe")
    holdouts = sorted((ROOT / "holdout").glob("*.spec.json"))
    if arguments.require_holdout and len(holdouts) < 2:
        fail("two post-freeze holdout specifications are required")
    sources = [(path, read_json(path), expectations.get(path.stem, {})) for path in paths]
    sources.extend((path, read_json(path), {}) for path in holdouts)
    names = set()
    for path, spec, expected in sources:
        names.update(spec["elements"])
        names.update(record["symbol"] for field in ("operations", "relations")
                     for record in spec[field])
    static_audit(ROOT / "engine.py", names)
    static_audit(ROOT / "checker.py", names)
    baseline = tree_digest()
    count = 0
    with tempfile.TemporaryDirectory(prefix="q101-replay-") as temporary:
        directory = pathlib.Path(temporary)
        checker = directory / "checker.py"
        shutil.copyfile(ROOT / "checker.py", checker)
        for index, (path, spec, expected) in enumerate(sources):
            first = replay(spec, expected, directory, count, arguments.timeout, checker)
            if path.parent == ROOT / "holdout":
                saved=path.with_name(path.name.replace(".spec.json",".certificate.json"))
                if arguments.require_holdout and not saved.is_file():
                    fail("missing saved holdout certificate")
            else:
                saved=ROOT / "certificates" / (path.stem + ".certificate.json")
            if saved.is_file():
                replayed=read_json(directory / ("certificate-" + str(count) + ".json"))
                if json.dumps(read_json(saved),sort_keys=True) != json.dumps(replayed,sort_keys=True):
                    fail("saved certificate differs from deterministic replay: " + saved.name)
            count += 1
            if not arguments.skip_renamings:
                renamed = hostile_rename(spec, 918273 + index)
                second = replay(renamed, expected, directory, count, arguments.timeout, checker)
                count += 1
                if first != second:
                    fail(path.name + " changes profile statuses or costs under opaque relabeling")
            print("PASS " + path.name)
    after = tree_digest()
    if baseline != after:
        changed = sorted(key for key in set(baseline) | set(after) if baseline.get(key) != after.get(key))
        fail("test command mutated bundle files: " + ", ".join(changed))
    print("PASS: " + str(count) + " compiler replays; " + str(2 * count)
          + " standalone checker replays; bundle unchanged")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.TimeoutExpired) as problem:
        print("FAIL: " + str(problem), file=sys.stderr)
        raise SystemExit(1)
