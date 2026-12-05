#!/usr/bin/env python3
"""Reproduce the exact checks and formal figure reading for the Q187 delivery.

Run from any directory with Python 3.10+, SymPy and Pillow installed.
The figure builder must have been run at least once. No network is used.
This checks exact mathematical data and the declared reader rules; it does not
measure human comprehension or infer exact equality from rendered pixels.
"""
from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

from PIL import Image
import sympy as sp

import derive_arithmetic as arithmetic
import derive_circle as circle

ROOT = Path(__file__).resolve().parent
FROZEN_HASH = "c3995a529610f1506932fd2d832edd9f318581a729eb4a7487968409a979e373"


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def common_fixed_points(ports, permutations):
    """A section must fix the same root choice on every independent loop."""
    for permutation in permutations:
        check(sorted(permutation) == list(range(len(ports))), "not a permutation")
    return [i for i in ports if all(p[i] == i for p in permutations)]


def read_figure(data):
    """Read exported relation data without a native answer or solver call."""
    kind = data["kind"]
    if kind == "invariant_slots":
        check(all(c == 0 for c in data["move_slot_changes"]), "slots not invariant")
        checks = len(data["move_slot_changes"]) + len(data["free_tests"]) + 1
        excluded = any(x != 0 for x in data["free_tests"]) or data["start_slot"] != data["target_slot"]
        # Equality in a selected obstruction coordinate alone is not a positive
        # reachability certificate. The delivered instances have unequal slots.
        return {"conclusion": "unreachable" if excluded else "no_obstruction_in_displayed_tests",
                "scalar_comparisons": checks}
    if kind == "vector_path":
        points = [[Fraction(x) for x in p] for p in data["points"]]
        target = [Fraction(x) for x in data["target"]]
        check(points and all(x == 0 for x in points[0]), "path does not start at zero")
        check(all(len(p) == len(target) for p in points), "path dimensions differ")
        check(len(data["step_labels"]) == len(points)-1, "missing step labels")
        check(points[-1] == target, "path misses target")
        return {"conclusion": "reachable", "steps_traced": len(points)-1,
                "endpoint_coordinate_comparisons": len(target)}
    if kind == "transport":
        ports = data["root_ports"]
        check(ports == list(range(len(ports))), "ports must have consecutive indices")
        paths = data["paths"]
        check(sorted(p[0] for p in paths) == ports, "missing or duplicate source port")
        permutation = [j for i, j in sorted(paths)]
        fixed = common_fixed_points(ports, [permutation])
        return {"conclusion": "section_exists" if fixed else "no_section",
                "fixed_ports": fixed, "paths_traced": len(paths)}
    if kind == "ordered_separator":
        check(data["boundary"] == 0, "the cone separator must be homogeneous")
        check(all(x >= 0 for x in data["move_positions"]), "a move is on the forbidden side")
        return {"conclusion": "unreachable" if data["target_position"] < 0 else "no_obstruction_in_displayed_tests",
                "order_comparisons": len(data["move_positions"])+1}
    if kind == "threshold":
        a, increments = data["modulus"], data["increments"]
        check(a == min(increments) and all(isinstance(x, int) and x > 0 for x in increments), "invalid positive moves")
        lanes = {row["r"]: row for row in data["lanes"]}
        check(len(lanes) == len(data["lanes"]), "duplicate residue lane")
        check(0 in lanes and lanes[0]["first_height"] == 0, "missing initial threshold")
        local_checks = 0
        for r, row in lanes.items():
            w = row["first_height"]
            check(0 <= r < a and w % a == r, "threshold is in wrong residue")
            check(sum(row["first_word"]) == w, "threshold word has wrong sum")
            check(all(x in increments for x in row["first_word"]), "threshold word uses an illegal move")
            for j, increment in enumerate(increments):
                dest = (r+increment) % a
                check(dest in lanes, "finite lanes are not closed under moves")
                slack = w+increment-lanes[dest]["first_height"]
                check(slack >= 0, "Bellman inequality fails")
                check(data["slacks"][r][j] == slack, "displayed slack is incorrect")
                local_checks += 1
        answers = {}
        for target in data["targets"]:
            b, r = target["height"], target["lane"]
            check(b % a == r, "target is in wrong residue lane")
            w = lanes[r]["first_height"] if r in lanes else None
            yes = w is not None and b >= w
            answer = {"conclusion": "reachable" if yes else "unreachable"}
            if yes:
                word = lanes[r]["first_word"] + [a]*((b-w)//a)
                check(sum(word) == b, "readback word does not attain target")
                answer["recovered_word"] = word
            answers[target["label"]] = answer
        return {"targets": answers, "threshold_attainments_checked": len(lanes),
                "local_inequalities_checked": local_checks, "target_comparisons": len(answers)}
    raise ValueError(f"unknown figure relation: {kind}")


def verify_circle_certificate(native, cert):
    """Verify a collected phase by exact substitution, without redoing collection."""
    x, y, z = sp.symbols("x y z")
    A = sp.Matrix([[circle.polynomial(p, x, y) for p in row] for row in native["matrix"]])
    ideal = sp.groebner([x*x+y*y-1], x, y, domain=sp.QQ)
    rem = lambda p: sp.expand(ideal.reduce(sp.expand(p))[1])
    check(rem(A[0, 1]-A[1, 0]) == 0 and rem(A.trace()) == 0, "matrix normalization fails")
    check(all(rem(p) == 0 for p in A*A-sp.eye(2)), "matrix square is not I")
    d = cert["degree"]
    check(isinstance(d, int), "degree is not integral")
    cr, ci = map(sp.Rational, cert["phase_coefficient"])
    c = cr+sp.I*ci
    check(cr*cr+ci*ci == 1, "phase is not unit")
    substituted = (A[0, 0]+sp.I*A[0, 1]).subs({x:(z+1/z)/2, y:(z-1/z)/(2*sp.I)}, simultaneous=True)
    check(sp.cancel(substituted-c*z**d) == 0, "phase certificate does not match native matrix")
    expected_perm = [0, 1] if d % 2 == 0 else [1, 0]
    check(cert["endpoint_permutation"] == expected_perm, "wrong endpoint permutation")
    check(cert["fixed_ports"] == [i for i in range(2) if expected_perm[i] == i], "wrong fixed ports")
    check(cert["continuous_section_exists"] == (d % 2 == 0), "wrong section conclusion")
    return {"degree": d, "endpoint_permutation": expected_perm, "exact_phase_identity": True}


def native_identity_checks():
    A = sp.Matrix([[-2,1,1],[1,-2,1],[1,1,-2]])
    U = sp.Matrix([[1,0,0],[1,-1,0],[1,1,1]])
    V = sp.Matrix([[0,0,1],[0,1,1],[1,-1,1]])
    check(U*A*V == sp.diag(1,3,0), "report's Smith identity fails")
    check(abs(U.det()) == abs(V.det()) == 1, "report's transforms not unimodular")
    check(A*sp.Matrix([-sp.Rational(1,3),sp.Rational(1,3),0]) == sp.Matrix([1,-1,0]), "rational path fails")
    x, y = sp.symbols("x y", real=True)
    coefs = sp.Matrix([-(2*x+y)/3, -(x+2*y)/3, 0])
    check(sp.simplify(A*coefs-sp.Matrix([x,y,-x-y])) == sp.zeros(3,1), "lattice sufficiency identity fails")
    ideal = sp.groebner([x*x+y*y-1], x, y, domain=sp.QQ_I)
    rem = lambda p: sp.expand(ideal.reduce(sp.expand(p))[1])
    A1 = sp.Matrix([[x,y],[y,-x]])
    A2 = sp.Matrix([[x*x-y*y,2*x*y],[2*x*y,y*y-x*x]])
    w = sp.Matrix([x,y])
    check(all(rem(p) == 0 for p in A2*w-w), "squared family witness fails")
    wc = sp.Matrix([(1+x+sp.I*y)/2, (y+sp.I*(1-x))/2])
    check(all(rem(p) == 0 for p in A1*wc-wc), "complex extra-premise witness fails")
    check(rem((sp.conjugate(wc).T*wc)[0]-1) == 0, "complex vector not unit")
    u, v = sp.symbols("u v", real=True)
    unit = sp.groebner([u*u+v*v-1], u, v, domain=sp.QQ)
    relation = A1.subs({x:u*u-v*v,y:2*u*v})*sp.Matrix([u,v])-sp.Matrix([u,v])
    check(all(unit.reduce(sp.expand(p))[1] == 0 for p in relation), "square-root witness relation fails")
    M = sp.Matrix([[2,1],[1,2]])
    ell = sp.Matrix([[-1,2]])
    check(ell*M == sp.Matrix([[0,3]]) and (ell*sp.Matrix([1,0]))[0] == -1, "three-law functional fails")
    check(M*sp.Matrix([sp.Rational(2,3),-sp.Rational(1,3)]) == sp.Matrix([1,0]), "three-law rational witness fails")
    swap = [1,0]
    check([swap[swap[i]] for i in range(2)] == [0,1], "permutation composition failed")
    check(common_fixed_points([0,1],[swap,swap]) == [], "product identity was mistaken for common fixed points")
    return {"report_Smith_identity": True, "lattice_sufficiency_identity": True,
            "rational_probe_path": True, "eigenvector_square_root_relation": True,
            "squared_family_section": True, "complex_section_extra_premise": True,
            "three_law_control": True, "common_fixed_points_not_product_identity": True}


def add_and_verify_cold_cases():
    answers = {}
    for law in ("N", "Z", "Q_nonnegative"):
        for target in (62,86,63):
            data = {"increments":[[12],[20],[34]],"start":[0],"target":[target],"coefficients":law}
            name = f"cold_{law}_{target}"
            result = arithmetic.derive(data)
            dump(ROOT/"inputs"/(name+".json"), data)
            dump(ROOT/"certificates"/(name+".json"), result)
            expected = law == "Q_nonnegative" or (target % 2 == 0 and (law == "Z" or target == 86))
            check((result["status"] == "reachable") == expected, "cold law-change mismatch")
            if law == "N":
                check(result["certificate"]["thresholds"] == [0,None,74,None,40,None,54,None,20,None,34,None], "cold thresholds differ")
            answers[name] = result["status"]
    code = re.findall(r"```python\n(.*?)\n```", (ROOT/"cold-audit.md").read_text(), re.S)
    check(len(code) == 1, "independent report must have exactly one verification program")
    source = code[0]+"\n"
    independent_path = ROOT/"verify_cold.py"
    independent_path.write_text(source, encoding="utf-8")
    run = subprocess.run([sys.executable, str(independent_path)], text=True, capture_output=True, check=True, timeout=30)
    return {"native_cases": answers, "independent_program_stdout": run.stdout,
            "bounded_DP_range": [0,108], "negative_targets_checked": [-24,-1],
            "independent_program_sha256": hashlib.sha256(source.encode()).hexdigest()}


def verify_reader_data(certificates):
    data = json.loads((ROOT/"reader-data.json").read_text())
    forbidden = {"status", "answer", "reachable", "continuous_section_exists", "conclusion"}
    def has_answer(value):
        if isinstance(value, dict):
            return bool(forbidden.intersection(value)) or any(has_answer(v) for v in value.values())
        return isinstance(value, list) and any(has_answer(v) for v in value)
    check(not has_answer(data), "figure data must not supply a native answer")
    results = {name: read_figure(value) for name, value in data.items()}
    pairs = {"integer_probe":"probe_integer", "rational_probe":"probe_rational",
             "same_matrix_integer":"same_matrix_Z", "same_matrix_positive":"same_matrix_positive",
             "same_matrix_rational":"same_matrix_Q"}
    for reader_name, native_name in pairs.items():
        check(results[reader_name]["conclusion"] == certificates[native_name]["status"], "reader/certificate disagreement")
    for name in ("circle_first","circle_second"):
        check((results[name]["conclusion"] == "section_exists") == certificates[name]["continuous_section_exists"], "transport reader disagreement")
        perm = certificates[name]["endpoint_permutation"]
        check(data[name]["paths"] == [[i,j] for i,j in enumerate(perm)], "transport geometry not native continuation")
    for total in (43,44):
        check(results["packets"]["targets"][str(total)]["conclusion"] == certificates[f"packets{total}"]["status"], "threshold reader disagreement")
    # Verify that the two plotted paths are exactly the native certificate steps,
    # including the eliminated z=-x-y coordinate in the triple example.
    for reader_name, native_name in (("rational_probe","probe_rational"),("same_matrix_rational","same_matrix_Q")):
        cert = certificates[native_name]
        p = [Fraction(0)]*len(cert["native"]["start"])
        path = [p[:2]]
        for coeff, increment in zip(cert["certificate"]["witness"],cert["native"]["increments"]):
            q = Fraction(coeff)
            if q:
                p = [x+q*Fraction(a) for x,a in zip(p,increment)]
                path.append(p[:2])
        check(path == [[Fraction(x) for x in p] for p in data[reader_name]["points"]], "plotted path differs from legal steps")
        check(p == [Fraction(t)-Fraction(s) for s,t in zip(cert["native"]["start"],cert["native"]["target"])], "path misses native target")
    ell = data["integer_probe"]["functional"]
    modulus = data["integer_probe"]["modulus"]
    moves = certificates["probe_integer"]["native"]["increments"]
    check(all(sum(Fraction(a)*b for a,b in zip(move,ell)) % modulus == 0 for move in moves), "derived slot function fails native moves")
    check(sum(Fraction(a)*b for a,b in zip(certificates["probe_integer"]["native"]["target"],ell)) % modulus == data["integer_probe"]["target_slot"], "wrong target slot")
    # Deliberate changes must be detected by the reader/native comparison.
    altered = deepcopy(data["circle_first"])
    altered["paths"] = [[0,0],[1,1]]
    check(read_figure(altered)["conclusion"] != results["circle_first"]["conclusion"], "reader ignores endpoint matching")
    altered = deepcopy(data["packets"])
    altered["lanes"][1]["first_height"] += 6
    try:
        read_figure(altered)
    except AssertionError:
        pass
    else:
        raise AssertionError("reader accepted an unattained threshold")
    return {"readings":results, "native_answer_fields_absent":True,
            "exact_path_native_checks":2, "changed_matching_detected":True,
            "changed_threshold_rejected":True}


def verify_media():
    metrics = json.loads((ROOT/"figures"/"metrics.json").read_text())
    sizes = {}
    for name, record in metrics.items():
        with Image.open(ROOT/"figures"/(name+".png")) as im:
            check(im.size == (record["width_px"],record["height_px"]), "recorded PNG size differs")
            check(im.width <= 1400 and im.height <= 900, "main plate exceeds declared canvas")
            sizes[name] = list(im.size)
        ET.parse(ROOT/"figures"/(name+".svg"))
    cold = ET.parse(ROOT/"cold-audit.svg").getroot()
    check(cold.attrib["width"] == "210mm" and cold.attrib["height"] == "297mm", "cold SVG is not A4")
    document = (ROOT/"Q187-reader.html").read_text()
    check(len(re.findall(r"<details(?:\s|>)",document)) == 5, "reader packet must have five answer reveals")
    check(not re.search(r"<details[^>]*\bopen\b",document), "answers are visible initially")
    check(document.count("<svg") == 5, "reader packet must embed five SVG figures")
    check(not re.search(r"<(?:script|img|link)\b[^>]*(?:src|href)=[\"']https?://",document), "reader packet has a remote dependency")
    check(Fraction(11,2)*108 == 594 and 594 > 297, "cold literal-height bound fails")
    check(Fraction(15,2)*18 == 135, "cold order-compressed bound fails")
    return {"main_plate_pixels":sizes, "cold_svg_mm":[210,297],
            "embedded_reader_figures":5, "initially_hidden_answers":5,
            "cold_metric_height_needed_mm":594, "cold_rank_height_mm":135,
            "limitation":"Pixel dimensions and exact data are checked; legibility is not a measured human outcome. Reported port clearances are conservative layout bounds, not an image-segmentation measurement."}


def main():
    check(hashlib.sha256((ROOT/"handoff.md").read_bytes()).hexdigest() == FROZEN_HASH, "frozen handoff changed")
    cold = add_and_verify_cold_cases()
    certificates, fixture_checks, costs = {}, {}, {}
    for input_path in sorted((ROOT/"inputs").glob("*.json")):
        native = arithmetic.load_native(input_path)
        cert_path = ROOT/"certificates"/input_path.name
        cert = json.loads(cert_path.read_text())
        name = input_path.stem
        certificates[name] = cert
        if "matrix" in native:
            fixture_checks[name] = verify_circle_certificate(native,cert)
            costs[name] = cert["cost"]
        else:
            arithmetic.verify_certificate(native,cert)
            fixture_checks[name] = {"status":cert["status"], "construction":cert["construction"]}
            costs[name] = {key:cert[key] for key in ("counters","bounds","label_resources")}
    result = {
        "status":"passed", "runtime":{"python":platform.python_version(),"sympy":sp.__version__},
        "frozen_handoff_sha256":FROZEN_HASH,
        "arithmetic_suite":arithmetic.self_test(), "circle_suite":circle.selftest(),
        "native_identities":native_identity_checks(), "fixture_certificates":fixture_checks,
        "fixture_count":len(fixture_checks), "formal_reader":verify_reader_data(certificates),
        "independent_cold_application":cold, "media":verify_media(),
        "limits":["No human comprehension or speed experiment was conducted.",
                  "The general semialgebraic procedure is a proved library-based mathematical construction; the executable circle compiler implements the specified polynomial subclass.",
                  "Construction counters are generated by the algorithms; the independent verifier checks mathematical certificates, not their runtime counters."]}
    dump(ROOT/"case-costs.json",costs)
    dump(ROOT/"verification.json",result)
    print(json.dumps({"status":result["status"],"arithmetic_checks":result["arithmetic_suite"]["total_checks"],
                      "circle_degrees":len(result["circle_suite"]["degrees_checked_exactly"]),
                      "native_fixture_certificates":result["fixture_count"],
                      "formal_reader_cases":len(result["formal_reader"]["readings"]),
                      "evidence":"verification.json"},indent=2))


if __name__ == "__main__":
    main()
