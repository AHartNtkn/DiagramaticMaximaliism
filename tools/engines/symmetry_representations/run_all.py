#!/usr/bin/env python3
"""Rebuild and independently verify each Q85 fixture and the compiled explorer."""
import argparse
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def command(args, cwd):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if p.returncode:
        raise ValueError(f"{Path(args[0]).name} {args[1:]} exited {p.returncode}: {(p.stdout + p.stderr).strip()}")
    return p


def py_command(root, script, *arguments):
    return command([sys.executable, "-I", "-O", "-B", str(root / script), *map(str, arguments)], root)


def freeze_status(root, pre_freeze):
    manifest = root / "freeze-manifest.json"
    if not manifest.exists():
        require(pre_freeze, "missing freeze-manifest.json")
        return {"valid": False, "status": "absent under --pre-freeze"}
    status = json.loads(py_command(root, "freeze.py", "verify", "--root", root).stdout)
    require(status.get("valid") is True and status.get("manifest_sha256") == digest(manifest),
            "freeze verification failed")
    return status


def discover(root):
    return [p for p in sorted((root / "fixtures").glob("*.json"))
            if isinstance(data := read(p), dict) and data.get("schema") == "q85-input-v1"]


def blind_status(root, required):
    if not required:
        return {"required": False}
    files = ["fixtures/blind.json", "holdout-selection.json", "HOLDOUT.md", "freeze-manifest.json"]
    for name in files:
        require((root / name).is_file(), f"blind replay requires {name}")
    require((root / "HOLDOUT.md").read_text(encoding="utf-8").strip(), "empty HOLDOUT.md")
    spec = read(root / files[0])
    require(spec.get("schema") == "q85-input-v1" and (spec.get("roots") or spec.get("invariants")),
            "blind fixture must declare a Q85 root system or invariant presentation")
    selection = read(root / files[1])
    manifest = read(root / files[3])
    require(selection.get("manifest_sha256") == digest(root / files[3]), "blind selection manifest_sha256 mismatch")
    require(selection.get("input_sha256") == digest(root / files[0]), "blind selection input_sha256 mismatch")
    created = datetime.fromisoformat(manifest["created_utc"])
    selected = datetime.fromisoformat(selection["selected_utc"])
    require(created.utcoffset() is not None and selected.utcoffset() is not None and selected >= created,
            "blind selection must have a zoned timestamp at or after the freeze")
    return {"required": True, "verified": True, "selection_sha256": digest(root / files[1]),
            "input_sha256": selection["input_sha256"], "manifest_sha256": selection["manifest_sha256"],
            "created_utc": manifest["created_utc"], "selected_utc": selection["selected_utc"]}


def root_expectation(row):
    fields = ("highest", "multiplicity", "dimension")
    tensors = {t["id"]: sorted(({k: s[k] for k in fields} for s in t["summands"]), key=lambda s: s["highest"])
               for t in row["tensors"]}
    return {"order": len(row["group"]), "mirrors": len(row["positive_roots"]),
            "weights": {w["id"]: w["dimension"] for w in row["weights"]}, "tensors": tensors}


def invariant_expectation(row):
    return {"order": len(row["group"]), **{k: row[k] for k in ("degrees", "relation_degrees", "free")}}


def check_expectations(expected, certificates):
    require(isinstance(expected, dict) and expected and set(expected) <= {"roots", "invariants"},
            "expected roots and/or invariants dictionaries")
    counts = {}
    for kind, projection in (("roots", root_expectation), ("invariants", invariant_expectation)):
        entries = expected.get(kind, {})
        require(isinstance(entries, dict), f"expected {kind} keyed by id")
        rows = [row for c in certificates for row in c[kind]]
        indexed = {row["id"]: row for row in rows}
        require(len(indexed) == len(rows), f"duplicate {kind} ids")
        for name, claim in entries.items():
            require(name in indexed, f"unknown {kind} expectation id {name}")
            actual = projection(indexed[name])
            if kind == "roots":
                claim = dict(claim)
                claim["tensors"] = {key: sorted(sums, key=lambda s: s["highest"])
                                    for key, sums in claim["tensors"].items()}
            require(json.dumps(actual, sort_keys=True) == json.dumps(claim, sort_keys=True),
                    f"{kind}/{name}: expectations differ: expected {claim!r}, got {actual!r}")
        counts[kind] = len(entries)
    return counts


def isolated_checker(root, spec, cert):
    with tempfile.TemporaryDirectory() as tmp:
        sandbox = Path(tmp)
        shutil.copyfile(root / "checker.py", sandbox / "checker.py")
        require(len(list(sandbox.iterdir())) == 1, "checker isolation failed")
        result = json.loads(command([sys.executable, "-I", "-O", "checker.py", str(spec), str(cert)], sandbox).stdout)
    require(result.get("valid") is True, "standalone checker returned no positive verdict")
    return result


def summarize(cert):
    roots = cert["roots"]
    weights = [w for root in roots for w in root["weights"]]
    tensors = [t for root in roots for t in root["tensors"]]
    return {"roots": len(roots), "invariants": len(cert["invariants"]), "weights": len(weights),
            "tensors": len(tensors), "weyl_elements": sum(len(r["group"]) for r in roots),
            "positive_roots": sum(len(r["positive_roots"]) for r in roots),
            "fold_samples": sum(len(r["folds"]) for r in roots),
            "irrep_support_rows": sum(len(w["character"]) for w in weights),
            "tensor_summands": sum(len(t["summands"]) for t in tensors),
            "tensor_peel_steps": sum(len(t["peel"]) for t in tensors),
            "invariant_group_elements": sum(len(i["group"]) for i in cert["invariants"])}


def copy_inputs(root, target):
    files = set(root.glob("*.py")) | set(root.glob("*.js"))
    files.update((root / "tests").rglob("*.py"))
    files.update((root / "tests").rglob("*.js"))
    files.update((root / "fixtures").glob("*.json"))
    optional = ("explorer_template.html", "SCHEMA.md", "PROOFS.md", "VOCABULARY.md", "freeze-manifest.json",
                "HOLDOUT.md", "holdout-selection.json", "fixture-expectations.json")
    files.update(root / name for name in optional if (root / name).exists())
    if (root / "freeze-manifest.json").exists():
        files.update(root / name for name in read(root / "freeze-manifest.json")["files"])
    for f in sorted(files):
        dest = target / f.relative_to(root)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, dest)


def clean_replay(root, flags, reports):
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp)
        copy_inputs(root, target)
        artifacts = [r["certificate"] for r in reports["fixtures"]] + ["Q85-explorer.html"]
        require(all(not (target / name).exists() for name in artifacts), "clean replay requires fresh outputs")
        py_command(target, "run_all.py", *flags)
        comparison = {}
        for name in artifacts:
            equal = (root / name).read_bytes() == (target / name).read_bytes()
            require(equal, f"{name}: clean-room regeneration differs")
            comparison[name] = {"byte_identical": equal, "sha256": digest(target / name)}
        clean_report = read(target / "reports/verification.json")
        require(clean_report.get("ok") is True, "clean replay did not finish successfully")
        for key in ("fixtures", "counts", "freeze_before", "freeze_after", "expectations", "unit_tests",
                    "node_tests", "forgeries", "blind", "explorer"):
            require(clean_report[key] == reports[key], f"clean replay differs on {key}")
        return {"performed": True, "byte_identical": True, "artifacts": comparison,
                "independent_fixture_replays": len(clean_report["fixtures"]),
                "unit_tests": clean_report["unit_tests"]["passed"], "forgeries_rejected": clean_report["forgeries"]["rejected"],
                "node_tests": clean_report["node_tests"]}


def run(args, report):
    root = args.root.resolve()
    report["freeze_before"] = freeze_status(root, args.pre_freeze)
    report["blind"] = blind_status(root, args.require_blind)
    fixture_paths = discover(root)
    require(root / "fixtures/baseline.json" in fixture_paths, "baseline fixture missing")
    reports, certificates, pairs = [], [], []
    totals = Counter()
    for spec in fixture_paths:
        cert_path = root / (spec.stem + ".cert.json")
        py_command(root, "synthesizer.py", spec, cert_path)
        verdict = isolated_checker(root, spec, cert_path)
        cert = read(cert_path)
        counts = summarize(cert)
        reports.append({"fixture": str(spec.relative_to(root)), "fixture_sha256": digest(spec),
                        "certificate": cert_path.name, "certificate_sha256": digest(cert_path),
                        "checker": verdict, "counts": counts})
        certificates.append(cert)
        totals.update(counts)
        pairs.extend([spec, cert_path])
    report.update(fixtures=reports, counts=dict(totals, fixtures=len(reports)))
    evidence = [p for p in (root / "fixture-expectations.json", root / "fixtures/fixture-expectations.json") if p.is_file()]
    require(len(evidence) <= 1, "ambiguous fixture-expectations.json location")
    report["expectations"] = {"supplied": bool(evidence)}
    if evidence:
        report["expectations"].update(check_expectations(read(evidence[0]), certificates), sha256=digest(evidence[0]))
    html = root / "Q85-explorer.html"
    explorer = json.loads(py_command(root, "build_explorer.py", html, *pairs).stdout)
    require(explorer["roots"] == totals["roots"] and explorer["quotients"] == totals["invariants"]
            and explorer["bytes"] == html.stat().st_size, "compiled explorer count mismatch")
    report["explorer"] = dict(explorer, sha256=digest(html))
    result = command([sys.executable, "-I", "-O", "-B", "-m", "unittest", "discover", "-s", "tests"], root)
    summary = re.search(r"^Ran (\d+) tests? in [\d.]+s\s+OK\s*\Z", result.stderr, re.M)
    require(summary and int(summary[1]) > 0, f"missing all-tests-pass result: {result.stderr}")
    report["unit_tests"] = {"passed": int(summary[1])}
    node = json.loads(command(["node", "tests/node_tests.js", html.name], root).stdout)
    require(node["ok"] is True and node["roots"] == totals["roots"] and node["quotients"] == totals["invariants"],
            "Node did not test the complete explorer")
    report["node_tests"] = node
    report["forgeries"] = json.loads(py_command(root, "forgery_suite.py", "--root", root).stdout)
    require(report["forgeries"]["ok"] is True and report["forgeries"]["rejected"] > 0, "no passing forgery suite")
    report["freeze_after"] = freeze_status(root, args.pre_freeze)
    require(report["freeze_before"] == report["freeze_after"], "freeze status changed during replay")
    if args.clean_room:
        flags = [flag for flag, use in (("--pre-freeze", args.pre_freeze), ("--require-blind", args.require_blind)) if use]
        report["clean_room"] = clean_replay(root, flags, report)
        require(freeze_status(root, args.pre_freeze) == report["freeze_before"], "freeze changed during clean replay")
    else:
        report["clean_room"] = {"performed": False}
    report["limitations"] = ["Node uses a DOM/event harness and does not exercise a browser layout or rasterizer."]
    if not args.require_blind:
        report["limitations"].append("Blind selection provenance was not required in this run.")
    if not report["freeze_before"]["valid"]:
        report["limitations"].append("No pre-selection freeze manifest was present.")
    if not args.clean_room:
        report["limitations"].append("Clean-room regeneration was not requested.")
    report["ok"] = True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--pre-freeze", action="store_true", help="permit an absent manifest")
    parser.add_argument("--require-blind", action="store_true", help="require bound, time-ordered selection records")
    parser.add_argument("--clean-room", action="store_true", help="repeat every check in an independent fresh tree")
    args = parser.parse_args()
    report = {"schema": "q85-verification-v1", "ok": False}
    try:
        run(args, report)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        report["error"] = str(exc)
    dest = args.root / "reports/verification.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=dest.parent, delete=False) as out:
        out.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    Path(out.name).replace(dest)
    print(json.dumps({"ok": report["ok"], "report": "reports/verification.json",
                      **({"error": report["error"]} if "error" in report else {})}, sort_keys=True))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
