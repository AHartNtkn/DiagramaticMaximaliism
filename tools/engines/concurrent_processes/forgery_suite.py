#!/usr/bin/env python3
"""Reject deliberately false certificates and malformed, re-bound sources."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent


def main():
    loaded = {}
    for f in sorted((ROOT / "worlds").glob("*.json")):
        loaded[f.stem] = (f.read_bytes(), json.loads((ROOT / "certificates" / f.name).read_text()))
    attempts = []
    def add(world, label, mutate):
        raw, original = loaded[world]
        cert = copy.deepcopy(original)
        mutate(cert)
        attempts.append((label, raw, json.dumps(cert).encode()))
    def pos(label, mutate, idx=0, world="world1"):
        add(world, label, lambda c: mutate(c["posets"][idx]))
    def net(label, mutate, idx=0, world="world3"):
        add(world, label, lambda c: mutate(c["nets"][idx]))
    add("world1", "wrong source binding", lambda c: c.__setitem__("input_sha256", "0" * 64))
    add("world1", "unknown certificate field", lambda c: c.__setitem__("trusted", True))
    add("world1", "missing entire certificate", lambda c: c["posets"].pop())
    pos("deleted order comparison", lambda p: p["closure"].pop())
    pos("missing cover", lambda p: p["hasse"].pop())
    pos("duplicated event in chain cover", lambda p: p["chains"][0].append(p["chains"][0][0]))
    pos("undersized antichain", lambda p: p["antichain"].pop())
    pos("wrong vector time", lambda p: p["clocks"][0].__setitem__(0, p["clocks"][0][0] + 1))
    pos("wrong linearization count", lambda p: p.__setitem__("linearization_count", 1))
    pos("wrong false-order count", lambda p: p.__setitem__("false_order_pairs", 0))
    pos("missing ideal", lambda p: p["ideal_masks"].pop())
    pos("missing lattice edge", lambda p: p["lattice_edges"].pop())
    pos("wrong principal ideal", lambda p: p["join_irreducibles"][0].__setitem__("mask", 0))
    pos("nonpermutation realizer", lambda p: p["dimension"]["realizer"][0].append(0))
    pos("fake dimension-one verdict", lambda p: p["dimension"].__setitem__("lower", 1))
    pos("missed inconsistent cut", lambda p: p["cuts"][1].update(consistent=True, witness=None))
    pos("wrong backward arrow", lambda p: p["cuts"][1].__setitem__("witness", [3, 0]))
    pos("wrong cut membership mask", lambda p: p["cuts"][0].__setitem__("mask", 0))
    pos("omitted obstruction extension", lambda p: p["dimension"]["obstruction"]["rows"].pop(), 1)
    pos("duplicated obstruction extension", lambda p: p["dimension"]["obstruction"]["rows"].append(copy.deepcopy(p["dimension"]["obstruction"]["rows"][0])), 1)
    pos("noncycle obstruction triangle", lambda p: p["dimension"]["obstruction"]["rows"][0].__setitem__("cycle", [0, 0, 0]), 1)
    pos("no non2 certificate", lambda p: p["dimension"].__setitem__("obstruction", None), 1)
    pos("missing conflict-free configuration", lambda p: p["configuration_masks"].pop(), 2)
    pos("conflicting configuration admitted", lambda p: p["configuration_masks"].append(7), 2)
    pos("fake joinless pair", lambda p: p.__setitem__("joinless_pair", [0, 0]), 2)
    pos("wrong repeated-letter verdict", lambda p: p["trace_equivalence"].__setitem__(0, False), 2, "world2")
    pos("boolean used as event index", lambda p: p["hasse"][0].__setitem__(0, True))
    pos("float used as linearization count", lambda p: p.__setitem__("linearization_count", 57.0))
    pos("certificate identity mismatch", lambda p: p.__setitem__("id", "forged"))
    net("wrong incidence", lambda n: n["incidence"][0].__setitem__(0, 0))
    net("false S invariant", lambda n: n.__setitem__("s_invariants", [[1, 0]]))
    net("zero S invariant", lambda n: n.__setitem__("s_invariants", [[0, 0]]))
    net("scaled nonprimitive ray", lambda n: n.__setitem__("s_invariants", [[2, 2]]))
    net("missing cone ray", lambda n: n["s_invariants"].pop())
    net("false T invariant", lambda n: n.__setitem__("t_invariants", [[1, 0]]))
    net("false siphon", lambda n: n["siphons"].append(1))
    net("false trap", lambda n: n["traps"].append(1))
    net("truncated reachable set", lambda n: n["reachable"].pop())
    net("invented reachable marking", lambda n: n["reachable"].append([9, 9]))
    net("missing enabled firing", lambda n: n["reach_edges"].pop())
    net("wrong successor", lambda n: n["reach_edges"][0].__setitem__(2, n["reach_edges"][0][0]))
    net("fake boundedness", lambda n: n.__setitem__("bounds", [0, 0]))
    net("fake deadlock", lambda n: n["deadlocks"].append(0))
    net("fake liveness", lambda n: n.__setitem__("live", True), 1)
    net("wrong transition liveness", lambda n: n["live_transitions"].__setitem__(0, False))
    net("wrong reachable path", lambda n: n["queries"][0].__setitem__("path", [1]))
    net("missing invariant obstruction", lambda n: n["queries"][1].__setitem__("invariant_obstruction", None))
    net("spurious marking declared reachable", lambda n: n["queries"][0].update(reachable=True, path=[0]), 2)
    net("wrong equation firing counts", lambda n: n["queries"][0].__setitem__("counts", [0, 0, 0]), 2)
    net("missing siphon obstruction", lambda n: n["queries"][0].__setitem__("siphon_obstruction", None), 2)
    net("missing trap obstruction", lambda n: n["queries"][0].__setitem__("trap_obstruction", None), 2)
    net("wrong firing trace marking", lambda n: n["traces"][0]["markings"][-1].__setitem__(0, 5))
    net("fake trace deadlock flag", lambda n: n["traces"][0].__setitem__("deadlock", False), 1)
    net("omitted emptied siphon", lambda n: n["traces"][0].__setitem__("emptied_siphons", []), 1)
    net("large integer rounded", lambda n: n["reachable"][0].__setitem__(1, 9007199254740992), 2, "controls")
    raw, cert = loaded["world1"]
    attempts.append(("duplicate certificate JSON key", raw, json.dumps(cert).replace('"format":', '"format":"other", "format":', 1).encode()))
    attempts.append(("NaN certificate constant", raw, json.dumps(cert).replace('"linearization_count": 57', '"linearization_count": NaN', 1).encode()))
    def bad_source(world, label, mutate):
        raw, c = loaded[world]
        w = json.loads(raw)
        mutate(w)
        raw = json.dumps(w).encode()
        c = copy.deepcopy(c)
        c["input_sha256"] = hashlib.sha256(raw).hexdigest()
        attempts.append((label, raw, json.dumps(c).encode()))
    bad_source("world1", "cyclic input graph", lambda w: w["posets"][0]["edges"].append([1, 0]))
    bad_source("world1", "nonhereditary conflict", lambda w: w["posets"][2].__setitem__("conflict", [[1, 2]]))
    bad_source("world1", "duplicate event names", lambda w: w["posets"][0]["events"].__setitem__(1, w["posets"][0]["events"][0]))
    bad_source("world1", "negative event index", lambda w: w["posets"][0]["edges"][0].__setitem__(0, -1))
    bad_source("world1", "input unknown field", lambda w: w.__setitem__("answer", True))
    bad_source("world2", "reflexive independence", lambda w: w["posets"][0]["trace"]["independence"].append(["a", "a"]))
    bad_source("world2", "incorrect trace dependency source", lambda w: w["posets"][0]["edges"].append([0, 1]))
    bad_source("world3", "negative arc weight", lambda w: w["nets"][0]["pre"][0].__setitem__(0, -1))
    bad_source("world3", "ragged incidence source", lambda w: w["nets"][0]["post"][0].pop())
    bad_source("world3", "invalid input count witness", lambda w: w["nets"][2]["queries"][0].__setitem__("counts", [0, 0, 0]))
    bad_source("world3", "disabled source firing trace", lambda w: w["nets"][0]["traces"][0].__setitem__("steps", [1]))
    bad_source("world3", "boolean arc weight", lambda w: w["nets"][0]["pre"][0].__setitem__(0, True))
    records = []
    with tempfile.TemporaryDirectory(prefix="q90-forgery-") as directory:
        root = Path(directory)
        (root / "checker.py").write_bytes((ROOT / "checker.py").read_bytes())
        for label, raw, forged in attempts:
            (root / "input.json").write_bytes(raw)
            (root / "certificate.json").write_bytes(forged)
            process = subprocess.run([sys.executable, "-I", "checker.py", "input.json", "certificate.json"],
                                     cwd=root, capture_output=True, text=True)
            if process.returncode == 0:
                raise RuntimeError("accepted forgery: " + label)
            if "Traceback" in process.stderr:
                raise RuntimeError("uncaught checker exception for " + label + ": " + process.stderr)
            records.append(dict(name=label, rejected=True, returncode=process.returncode))
    report = dict(status="ok", forgery_rejections=len(records), records=records)
    (ROOT / "evidence" / "forgeries.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(dict(status="ok", forgery_rejections=len(records))))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError, KeyError, IndexError) as exc:
        print(json.dumps(dict(status="failed", error=str(exc))), file=sys.stderr)
        sys.exit(1)
