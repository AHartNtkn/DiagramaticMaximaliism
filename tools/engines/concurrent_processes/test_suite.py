#!/usr/bin/env python3
"""Behavioral and adversarial tests, executed without importing either engine."""
import argparse
import ast
import copy
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
CHECKS = 0


def need(condition, message):
    global CHECKS
    CHECKS += 1
    if not condition:
        raise RuntimeError(message)


def process(args, good=True, cwd=None):
    result = subprocess.run(args, cwd=cwd, text=True, capture_output=True)
    need((result.returncode == 0) == good,
         "unexpected process result: " + str(args) + "\n" + result.stdout + result.stderr)
    return result


def input_poset(ident, n, edges):
    return dict(id=ident, title=ident, events=[str(i) for i in range(n)], edges=edges,
                conflict=[], cuts=[], trace=None)


def closed_relation(n, edges):
    r = set(map(tuple, edges))
    while True:
        larger = r | {(a, d) for a, b in r for c, d in r if b == c}
        if larger == r:
            return r
        r = larger


def property_tests(directory):
    cases, expected, distinct = [], {}, set()
    possible = list(itertools.combinations(range(4), 2))
    for bits in range(1 << len(possible)):
        edges = [list(e) for i, e in enumerate(possible) if bits & (1 << i)]
        closure = frozenset(closed_relation(4, edges))
        if closure in distinct:
            continue
        distinct.add(closure)
        name = "order_" + str(len(cases))
        cases.append(input_poset(name, 4, edges))
        extensions = [p for p in itertools.permutations(range(4))
                      if all(p.index(a) < p.index(b) for a, b in closure)]
        width = max(len(sub) for size in range(5) for sub in itertools.combinations(range(4), size)
                    if all((a, b) not in closure and (b, a) not in closure
                           for a, b in itertools.combinations(sub, 2)))
        ideals = [m for m in range(16) if all(not m & (1 << b) or m & (1 << a) for a, b in closure)]
        dim = 1 if len(extensions) == 1 else 2
        if dim == 2:
            need(any(all(((a, b) in closure) == (u.index(a) < u.index(b) and v.index(a) < v.index(b))
                         for a in range(4) for b in range(4) if a != b)
                     for u in extensions for v in extensions), "independent two-realizer enumeration")
        expected[name] = dict(width=width, ideals=ideals, extensions=len(extensions), dimension=dim)
    for n in range(9):
        name = "antichain_" + str(n)
        cases.append(input_poset(name, n, []))
        expected[name] = dict(width=n, ideals=list(range(1 << n)), extensions=math.factorial(n),
                              dimension=0 if n == 0 else (1 if n == 1 else 2))
    for n in range(6):
        for word in itertools.product("ab", repeat=n):
            name = "trace_" + str(len(cases))
            edges = [[a, b] for a in range(n) for b in range(a + 1, n) if word[a] == word[b]]
            p = input_poset(name, n, edges)
            compared = [list(w) for w in itertools.product("ab", repeat=n)]
            p["trace"] = dict(alphabet=["a", "b"], independence=[["a", "b"]], word=list(word), compare_words=compared)
            cases.append(p)
            expected[name] = dict(trace=[sorted(v) == sorted(word) for v in compared],
                                  extensions=math.comb(n, word.count("a")))
    small_nets, expected_nets = [], {}
    for pre in itertools.product(range(2), repeat=2):
        for post in itertools.product(range(2), repeat=2):
            for start in itertools.product(range(2), repeat=2):
                delta = [b - a for a, b in zip(pre, post)]
                if all(start[i] >= pre[i] for i in range(2)) and all(v >= 0 for v in delta) and any(delta):
                    continue
                reachable, current = set(), start
                while current not in reachable:
                    reachable.add(current)
                    if not all(current[i] >= pre[i] for i in range(2)):
                        break
                    current = tuple(current[i] + delta[i] for i in range(2))
                name = "net_" + str(len(small_nets))
                small_nets.append(dict(id=name, title=name, places=["p", "q"], transitions=["t"],
                    pre=[[v] for v in pre], post=[[v] for v in post], initial=list(start), queries=[], traces=[]))
                expected_nets[name] = sorted(map(list, reachable))
    world = dict(format="q90-world-v1", title="Exhaustive small structures", posets=cases, nets=small_nets)
    input_path, output_path = directory / "properties.json", directory / "properties.cert.json"
    input_path.write_text(json.dumps(world))
    process([sys.executable, "-I", str(ROOT / "synth.py"), str(input_path), str(output_path)])
    process([sys.executable, "-I", str(ROOT / "checker.py"), str(input_path), str(output_path)])
    result = json.loads(output_path.read_text())
    for p in result["posets"]:
        exp = expected[p["id"]]
        need(p["linearization_count"] == exp["extensions"], "independent extension count")
        if "trace" in exp:
            need(p["trace_equivalence"] == exp["trace"], "exhaustive repeated-letter trace comparison")
            continue
        need(len(p["chains"]) == exp["width"], "independent width enumeration")
        need(p["ideal_masks"] == exp["ideals"], "independent ideal enumeration")
        need(p["dimension"]["lower"] == p["dimension"]["upper"] == exp["dimension"], "independent exact dimension")
        ideals = set(p["ideal_masks"])
        for a in ideals:
            for b in ideals:
                need(a & b in ideals and a | b in ideals, "Birkhoff meet/join closure")
    for net in result["nets"]:
        need(net["reachable"] == expected_nets[net["id"]], "independent bounded-net exhaustion")
    return dict(topological_posets=len(distinct), antichains=9, trace_words=63, bounded_nets=len(small_nets))


def architecture_tests():
    imports = {}
    for name in ["synth.py", "checker.py"]:
        source = (ROOT / name).read_text()
        tree = ast.parse(source)
        modules = set()
        for node in ast.walk(tree):
            need(not isinstance(node, ast.Assert), name + ": assertion statement")
            need(not (isinstance(node, ast.Constant) and type(node.value) is float), name + ": floating constant")
            if isinstance(node, ast.Import):
                modules.update(v.name.split(".")[0] for v in node.names)
            if isinstance(node, ast.ImportFrom):
                need(node.level == 0, name + ": relative import")
                modules.add(node.module.split(".")[0])
        need(modules <= sys.stdlib_module_names, name + ": non-stdlib/sibling import")
        for forbidden in ["message_run", "standard_three", "four_independent", "circular_wait", "catalyst", "world1", "world2", "world3", "world4"]:
            need(forbidden not in source, name + ": hardcoded fixture name")
        imports[name] = sorted(modules)
    return imports


def rejection_tests(directory):
    base = dict(format="q90-world-v1", title="Rejected requests", posets=[], nets=[])
    cases = []
    w = copy.deepcopy(base)
    w["posets"] = [input_poset("cycle", 2, [[0, 1], [1, 0]])]
    cases.append(w)
    w = copy.deepcopy(base)
    w["posets"] = [input_poset("too_many", 17, [])]
    cases.append(w)
    w = copy.deepcopy(base)
    w["posets"] = [input_poset("extension_budget", 9, [])]
    cases.append(w)
    w = copy.deepcopy(base)
    w["nets"] = [dict(id="growth", title="Unbounded ordinary net", places=["p"], transitions=["grow"],
                      pre=[[0]], post=[[1]], initial=[0], queries=[], traces=[])]
    cases.append(w)
    for i, w in enumerate(cases):
        source, dest = directory / ("rejected_" + str(i) + ".json"), directory / ("absent_" + str(i) + ".json")
        source.write_text(json.dumps(w))
        process([sys.executable, "-I", str(ROOT / "synth.py"), str(source), str(dest)], good=False)
        need(not dest.exists(), "failure must not emit an incomplete certificate")
    return len(cases)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    need((ROOT / "synth.py").exists(), "missing required synthesizer behavior")
    pairs = []
    for path in sorted((ROOT / "worlds").glob("*.json")):
        dest = ROOT / "certificates" / path.name
        process([sys.executable, "-I", str(ROOT / "synth.py"), str(path), str(dest)])
        pairs.append((path, dest))
    all_posets = {}
    all_nets = {}
    for _, path in pairs:
        c = json.loads(path.read_text())
        all_posets.update({p["id"]: p for p in c["posets"]})
        all_nets.update({n["id"]: n for n in c["nets"]})
    a = all_posets["four_independent"]
    need((a["linearization_count"], len(a["ideal_masks"]), a["false_order_pairs"], len(a["hasse"])) == (24, 16, 6, 0), "antichain blowup")
    b = all_posets["barrier"]
    need((b["linearization_count"], len(b["ideal_masks"]), len(b["hasse"])) == (24, 17, 4), "barrier exact counts")
    need(all_posets["repeated"]["trace_equivalence"] == [True, True, False], "repeated-letter trace identity")
    need(len(all_posets["message_run"]["chains"]) == 3 and all_posets["message_run"]["dimension"]["upper"] == 2, "width strictly exceeds dimension")
    need(all_posets["standard_three"]["dimension"]["lower"] == 3 and all_posets["standard_three"]["dimension"]["upper"] == 3, "standard example dimension")
    need(all_posets["eight_crown"]["dimension"]["lower"] == 3, "S3-free non2 control")
    need(len(all_posets["branching"]["configuration_masks"]) == 6, "hereditary conflict configurations")
    need(len(all_nets["buffer"]["reachable"]) == 2 and all_nets["buffer"]["live"], "live buffer")
    need(len(all_nets["circular_wait"]["reachable"]) == 4 and len(all_nets["circular_wait"]["deadlocks"]) == 1, "circular deadlock")
    sp = all_nets["catalyst"]
    need(len(sp["reachable"]) == 2 and not sp["queries"][0]["reachable"] and sp["queries"][0]["counts"] == [1, 0, 0], "spurious equation")
    need(sp["queries"][0]["siphon_obstruction"] is not None and sp["queries"][0]["trap_obstruction"] is not None, "dual structural obstructions")
    need(all_nets["consumption"]["s_invariants"] == [] and all_nets["consumption"]["t_invariants"] == [], "invariant existence is not guaranteed")
    need(all_nets["disabled_cycle"]["t_invariants"] == [[1, 1]] and len(all_nets["disabled_cycle"]["deadlocks"]) == 1, "T invariant does not imply firing cycle")
    need(all_nets["large_integer"]["bounds"] == [9007199254740993] * 2, "exact large integer")
    if args.baseline:
        print(json.dumps({"status": "ok", "checks": CHECKS, "worlds": len(pairs)}))
        return
    with tempfile.TemporaryDirectory(prefix="q90-unit-") as directory:
        root = Path(directory)
        for inp, cert in pairs:
            process([sys.executable, "-I", str(ROOT / "checker.py"), str(inp), str(cert)], cwd=root)
        properties = property_tests(root)
        rejected = rejection_tests(root)
        imports = architecture_tests()
    report = dict(status="ok", checks=CHECKS, worlds=len(pairs), property_families=properties,
                  source_rejections=rejected, core_imports=imports)
    (ROOT / "evidence" / "unit_tests.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, RuntimeError, OSError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}), file=sys.stderr)
        sys.exit(1)
