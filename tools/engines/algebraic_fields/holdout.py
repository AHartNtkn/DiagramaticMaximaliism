"""One post-freeze selection/attempt; --audit reconstructs it without selecting again."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from math import isqrt
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def canonical(data):
    return (json.dumps(data, sort_keys=True, indent=2) + "\n").encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    def pairs(entries):
        result = dict(entries)
        if len(result) != len(entries):
            raise ValueError("duplicate receipt key")
        return result

    def reject(token):
        raise ValueError("non-integral receipt number: " + token)

    return json.loads(path.read_text(), object_pairs_hook=pairs,
                      parse_float=reject, parse_constant=reject)


def seal():
    spec = importlib.util.spec_from_file_location("q93_frozen_manifest", ROOT / "freeze.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.verify(ROOT)


def construct(entropy):
    """Pure deterministic mapping; this function is first invoked after source freeze."""
    if type(entropy) is not bytes or len(entropy) != 32:
        raise ValueError("selector entropy must have 32 bytes")
    counter = 0

    def draw(bound):
        nonlocal counter
        digest = hashlib.sha256(entropy + counter.to_bytes(8, "big")).digest()
        counter += 1
        return int.from_bytes(digest, "big") % bound

    d = 101 + draw(800)
    while any(d % q == 0 for q in range(2, isqrt(d) + 1)):
        d += 1
    shift = draw(19) - 9
    rhs = [-1 - draw(9), -1 - draw(9)]
    r = [[int(i == j) for j in range(4)] for i in range(4)]
    shears = []
    for _ in range(12):
        i = draw(4)
        j = (i + 1 + draw(3)) % 4
        multiplier = (1 + draw(3)) * (1 if draw(2) else -1)
        r[i] = [x + multiplier * y for x, y in zip(r[i], r[j])]
        shears.append([i, j, multiplier])

    def congruence(matrix):
        return [[sum(r[i][a] * matrix[a][b] * r[j][b] for a in range(4) for b in range(4))
                 for j in range(4)] for i in range(4)]

    t = congruence([[0,d,0,0],[d,0,0,0],[0,0,1,0],[0,0,0,d]])
    s = congruence([[1,0,0,0],[0,d,0,0],[0,0,0,1],[0,0,1,0]])

    def strings(matrix):
        return [[str(x) for x in row] for row in matrix]

    l = isqrt(d)
    field = {"polynomial": [str(-d), "0", "1"], "interval": [str(l), str(l + 1)]}
    cases = []

    def add(identifier, kind, data):
        cases.append({"id": identifier, "kind": kind, "field": field, "input": data})

    constant = [[t[i][j] - shift * s[i][j] for j in range(4)] for i in range(4)]
    add("w4_primal", "lmi", {"A": [strings(constant), strings(s)], "point": [[str(shift), "1"]]})
    add("w4_dual", "dual", {"B": [strings(t), strings(s)], "b": [str(x) for x in rhs],
                            "multipliers": ["1", ["0", "1"]]})
    add("w4_face", "facial", {"B": [strings(t), strings(s)], "b": ["0", "0"],
                              "steps": [["1", ["0", "1"]]]})
    origin = [draw(17) - 8, draw(17) - 8]
    points = [[str(origin[0]), str(origin[1])], [str(origin[0] + 1), str(origin[1])],
              [str(origin[0]), [str(origin[1]), "1"]]]
    if draw(2):
        points = [point[::-1] for point in points]
    add("w4_metric", "edm", {"points": points, "distances": strings([[0,1,d],[1,0,d+1],[d,d+1,0]])})
    add("w4_degree", "degree", {"element": ["0", "1"], "polynomial": field["polynomial"],
                                "quadratic_tower_obstruction": False})
    add("w4_arithmetic", "field", {"a": [str(-l), "1"], "b": [str(shift), "1"]})
    add("w4_two_by_two_pivot", "matrix", {"matrix": [["0", ["0", "1"], "0"],
         [["0", "1"], "0", "0"], ["0", "0", "0"]]})
    parameters = {"prime": d, "shift": shift, "right_hand_sides": rhs,
                  "shears": shears, "congruence": r, "metric_origin": origin,
                  "draws": counter, "cases": len(cases)}
    return {"schema": "q93-input-v1", "cases": cases}, parameters


def audit():
    frozen = seal()
    selection = read_json(ROOT / "BLIND-SELECTION.json")
    receipt = read_json(ROOT / "BLIND-RECEIPT.json")
    if selection.get("schema") != "q93-selection-v1" or receipt.get("schema") != "q93-blind-v1":
        raise ValueError("invalid holdout schema")
    entropy_hex = selection["selector_entropy"]
    entropy = bytes.fromhex(entropy_hex)
    if entropy.hex() != entropy_hex:
        raise ValueError("noncanonical selector entropy")
    document, parameters = construct(entropy)
    raw = canonical(document)
    if (raw != (ROOT / "data/blind-input.json").read_bytes() or
            canonical(parameters) != canonical(selection["parameters"])):
        raise ValueError("entropy does not regenerate the selected input")
    for name in ("freeze_sha256", "input_sha256", "selector_entropy"):
        if selection[name] != receipt[name]:
            raise ValueError("selection and receipt disagree: " + name)
    if selection["freeze_sha256"] != frozen["freeze_sha256"] or selection["input_sha256"] != sha(raw):
        raise ValueError("selection digest mismatch")
    manifest = read_json(ROOT / "FREEZE-SHA256.json")
    created = datetime.fromisoformat(manifest["created_utc"])
    selected = datetime.fromisoformat(selection["selected_utc"])
    finished = datetime.fromisoformat(receipt["finished_utc"])
    if (any(t.tzinfo is None or t.utcoffset() is None for t in (created, selected, finished)) or
            not created <= selected <= finished):
        raise ValueError("invalid freeze/selection/completion timestamp order")
    if (type(receipt.get("attempt")) is not int or receipt["attempt"] != 1 or
            receipt.get("accepted") is not True or receipt.get("hashes_unchanged") is not True):
        raise ValueError("first attempt did not pass")
    if sha((ROOT / "data/blind.json").read_bytes()) != receipt["certificate_sha256"]:
        raise ValueError("blind certificate digest mismatch")
    if receipt["commands"] != [["python3", "-I", "synth.py", "input.json", "bundle.json"],
                               ["python3", "-I", "checker.py", "bundle.json", "--input", "input.json"],
                               ["python3", "-I", "-O", "checker.py", "bundle.json", "--input", "input.json"]]:
        raise ValueError("unexpected recorded command sequence")
    if len(receipt["results"]) != 3 or any(type(result["returncode"]) is not int or
            result["returncode"] != 0 for result in receipt["results"]):
        raise ValueError("failed recorded pipeline command")
    return {"audited": True, "cases": len(document["cases"]), "prime": parameters["prime"], **frozen}


def select_once():
    frozen = seal()
    for path in ("BLIND-SELECTION.json", "BLIND-RECEIPT.json", "data/blind-input.json", "data/blind.json"):
        if (ROOT / path).exists():
            raise ValueError("refusing a second selection or attempt")
    with (ROOT / "BLIND-SELECTION.json").open("xb") as stream:
        stream.write(canonical({"schema": "q93-selection-pending-v1", "freeze_sha256": frozen["freeze_sha256"]}))
    entropy = secrets.token_bytes(32)
    document, parameters = construct(entropy)
    raw = canonical(document)
    selection = {"schema": "q93-selection-v1", "selected_utc": datetime.now(timezone.utc).isoformat(),
                 "selector_entropy": entropy.hex(), "freeze_sha256": frozen["freeze_sha256"],
                 "input_sha256": sha(raw), "parameters": parameters}
    (ROOT / "BLIND-SELECTION.json").write_bytes(canonical(selection))
    (ROOT / "data/blind-input.json").write_bytes(raw)
    commands = [["python3", "-I", "synth.py", "input.json", "bundle.json"],
                ["python3", "-I", "checker.py", "bundle.json", "--input", "input.json"],
                ["python3", "-I", "-O", "checker.py", "bundle.json", "--input", "input.json"]]
    receipt = {"schema": "q93-blind-v1", "attempt": 1, "accepted": False, "hashes_unchanged": False,
               "selector_entropy": entropy.hex(), "freeze_sha256": frozen["freeze_sha256"],
               "input_sha256": sha(raw), "commands": commands, "results": [],
               "certificate_sha256": None, "python_version": sys.version.split()[0]}
    destination = ROOT / "BLIND-RECEIPT.json"
    destination.write_bytes(canonical(receipt))
    with tempfile.TemporaryDirectory(prefix="q93-first-attempt-") as directory:
        temporary = Path(directory)
        for name in ("synth.py", "checker.py"):
            shutil.copy2(ROOT / name, temporary / name)
        (temporary / "input.json").write_bytes(raw)
        for command in commands:
            completed = subprocess.run([sys.executable] + command[1:], cwd=temporary,
                                       capture_output=True, text=True)
            receipt["results"].append({"returncode": completed.returncode,
                                      "stdout": completed.stdout, "stderr": completed.stderr})
            destination.write_bytes(canonical(receipt))
            if completed.returncode:
                raise ValueError("first holdout attempt failed; failure receipt retained")
        bundle = (temporary / "bundle.json").read_bytes()
        (ROOT / "data/blind.json").write_bytes(bundle)
    after = seal()
    receipt["certificate_sha256"] = sha(bundle)
    receipt["hashes_unchanged"] = after == frozen
    receipt["accepted"] = receipt["hashes_unchanged"]
    receipt["finished_utc"] = datetime.now(timezone.utc).isoformat()
    destination.write_bytes(canonical(receipt))
    return audit()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(audit() if args.audit else select_once(), sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print("holdout rejected: " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
