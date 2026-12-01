#!/usr/bin/env python3
"""Replay named baseline mutations against an isolated copy of the checker."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def named(rows, key):
    return next(row for row in rows if row["id"] == key)


def forged_pair(source, certificate, name):
    spec, cert = deepcopy(source), deepcopy(certificate)
    a2 = named(cert["roots"], "A2")
    adj = named(a2["weights"], "8")
    product = named(a2["tensors"], "8x8")
    b2 = named(cert["invariants"], "B2_cartesian")
    if name == "wrong-coxeter-order":
        matrix = named(cert["roots"], "G2")["coxeter"]
        matrix[0][1] = matrix[1][0] = 12
    elif name == "missing-zero-weight":
        adj["character"] = [t for t in adj["character"] if t["weight"] != [0, 0]]
        adj["dimension"] = sum(t["mult"] for t in adj["character"])
    elif name == "balanced-wrong-support":
        next(t for t in adj["character"] if t["weight"] == [0, 0])["mult"] -= 1
        adj["character"].append({"weight": [1, 0], "mult": 1})
        adj["character"].sort(key=lambda t: t["weight"])
    elif name == "wrong-tensor-convolution":
        product["character"][0]["mult"] += 1
        product["dimension"] += 1
    elif name == "wrong-tensor-coefficient":
        next(s for s in product["summands"] if s["highest"] == [1, 1])["multiplicity"] = 1
    elif name == "wrong-intermediate-residual":
        product["peel"][0]["remaining"][0]["mult"] += 1
    elif name == "omitted-root":
        a2["positive_roots"].pop()
    elif name == "wrong-oriented-mirror":
        a2["positive_roots"][0]["wall"] = [0, 0]
    elif name == "wrong-chamber-sign":
        a2["group"][0]["signs"][0] *= -1
    elif name == "wrong-fold-word":
        next(f for f in a2["folds"] if f["word"])["word"] = []
    elif name == "wrong-polytope-bound":
        adj["polytope"]["inequalities"][0]["bound"] = 17
    elif name == "wrong-jacobian":
        b2["jacobian"]["terms"][0]["c"] *= -1
    elif name == "extra-jacobian-zero":
        named(spec["invariants"], "B2_cartesian")["polynomials"][1]["terms"][0]["e"] = [4, 4]
        b2["degrees"] = [2, 8]
        for term in b2["jacobian"]["terms"]:
            term["e"] = [a + 2 for a in term["e"]]
            term["c"] *= 2
    elif name == "wrong-molien":
        named(cert["invariants"], "C4")["molien"]["numerator"][0] += 1
    elif name in ("fake-free-C2", "fake-free-C4"):
        group = name.rsplit("-", 1)[1]
        presentation = named(spec["invariants"], group)
        claim = named(cert["invariants"], group)
        presentation.update(free=True, relations=[])
        presentation.pop("parity_matrix")
        presentation["polynomials"].pop()
        claim.update(free=True, relations=[], relation_degrees=[], degrees=claim["degrees"][:-1])
    elif name == "wrong-C4-factor-four":
        for data in (spec, cert):
            relation = named(data["invariants"], "C4")["relations"][0]
            next(t for t in relation["terms"] if t["e"] == [0, 0, 2])["c"] = 4
    else:
        raise ValueError(f"unknown forgery {name}")
    cert["input_sha256"] = hashlib.sha256(json.dumps(spec, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return spec, cert


CASES = {
    "wrong-coxeter-order": "exact Coxeter orders",
    "missing-zero-weight": "Weyl alternant",
    "balanced-wrong-support": "Weyl alternant",
    "wrong-tensor-convolution": "tensor character convolution",
    "wrong-tensor-coefficient": "peel multiplicity",
    "wrong-intermediate-residual": "intermediate peel residual",
    "omitted-root": "incomplete positive root list",
    "wrong-oriented-mirror": "incorrect oriented wall",
    "wrong-chamber-sign": "chamber signs",
    "wrong-fold-word": "fold word does not reach",
    "wrong-polytope-bound": "polytope inequalities",
    "wrong-jacobian": "invalid symbolic base Jacobian",
    "extra-jacobian-zero": "product of distinct mirror",
    "wrong-molien": "Molien",
    "fake-free-C2": "reflection generation",
    "fake-free-C4": "reflection generation",
    "wrong-C4-factor-four": "syzygy does not vanish",
}


def reject_one(checker, spec, cert, required_reason):
    with tempfile.TemporaryDirectory() as tmp:
        cwd = Path(tmp)
        shutil.copyfile(checker, cwd / "checker.py")
        (cwd / "input.json").write_text(json.dumps(spec))
        (cwd / "certificate.json").write_text(json.dumps(cert))
        process = subprocess.run([sys.executable, "-I", "-O", "checker.py", "input.json", "certificate.json"],
                                 cwd=cwd, capture_output=True, text=True)
    reply = json.loads(process.stdout)
    if (process.returncode != 1 or reply.get("valid") is not False or
            required_reason not in reply.get("error", "")):
        raise ValueError(f"expected rejection for {required_reason!r}, got exit {process.returncode}: {reply}")
    return reply["error"]


def run_suite(root):
    source = json.loads((root / "fixtures/baseline.json").read_text())
    certificate = json.loads((root / "baseline.cert.json").read_text())
    rejections = {}
    for name, reason in CASES.items():
        spec, cert = forged_pair(source, certificate, name)
        rejections[name] = reject_one(root / "checker.py", spec, cert, reason)
    return {"ok": True, "rejected": len(rejections), "reasons": rejections}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    try:
        result = run_suite(args.root.resolve())
    except (KeyError, StopIteration, OSError, ValueError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
