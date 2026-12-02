#!/usr/bin/env python3
"""Reject adversarial certificates with a standalone isolated verifier."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def run(command, cwd):
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True)


def audit_named(report, ident):
    return next(r for r in report["audits"] if r["id"] == ident)


def main():
    cases = []
    controls = []
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        shutil.copy2(ROOT/"checker.py", work/"checker.py")
        # Under -I these sibling names must not replace standard-library modules.
        (work/"json.py").write_text("raise RuntimeError('hostile sibling json imported')\n")
        (work/"fractions.py").write_text("raise RuntimeError('hostile sibling fractions imported')\n")
        reports = {}
        inputs = {}
        for filename in ("01_table_vs_intrinsic.json", "02_static_vs_drag.json", "03_history_vs_reset.json", "04_coupling_conditioning.json", "05_stabilizer_obstruction.json"):
            input_path = ROOT/"probes"/filename
            output_path = work/(filename+".audit")
            produced = run([sys.executable, "-I", str(ROOT/"engine.py"), str(input_path), str(output_path)], work)
            need(produced.returncode == 0, "positive producer failed: " + produced.stderr)
            reports[filename] = json.loads(output_path.read_text())
            inputs[filename] = input_path.read_text()
            for flags in (["-I"], ["-I", "-O"]):
                checked = run([sys.executable]+flags+[str(work/"checker.py"), str(input_path), str(output_path)], work)
                need(checked.returncode == 0, "positive verifier rejected: " + checked.stderr)
                controls.append({"input": filename, "flags": flags, "accepted": True})

        def mutated(label, source, ident, edit):
            report = copy.deepcopy(reports[source])
            edit(audit_named(report, ident) if ident else report)
            cases.append((label, inputs[source], json.dumps(report)))

        source = "02_static_vs_drag.json"
        ident = "coincidence.drag"
        def fake_drag(a):
            p = a["cues"][0]["refutations"][0]
            p["end"] = 999
            p["states"][-1] = 999
        mutated("illegal_drag_endpoint", source, ident, fake_drag)
        mutated("undeclared_drag_command", source, ident,
                lambda a: a["cues"][0]["refutations"][0].update({"word": ["g:undeclared"]}))
        mutated("false_invariant_atoms", source, ident,
                lambda a: a["epistemic"].update({"invariant_atoms": [[0, 1, 2, 3]]}))
        mutated("hidden_invariant_claimed_observable", source, ident,
                lambda a: a["epistemic"].update({"observable_invariant_atoms": [[0, 1], [2, 3]]}))
        mutated("omitted_refutation", source, ident, lambda a: a["cues"][0].update({"refutations": []}))
        mutated("erased_warrant_failure", source, ident, lambda a: a["cues"][0].update({"warrant_bad": []}))
        mutated("erased_wall_crossings", source, ident, lambda a: a["epistemic"].update({"walls": []}))
        mutated("fake_minimal_cue_certificate", source, ident,
                lambda a: a["epistemic"]["minimal_cue_certificates"][0].update({"certificates": [["coincidence"]]}))
        mutated("fake_absent_endpoint_output", source, ident,
                lambda a: a["epistemic"]["separators"]["E0_E1"].update({"observation": ["99"]}))
        mutated("omitted_reachable_state", source, ident,
                lambda a: a["epistemic"]["reachability"][2].update({"targets": [2]}))
        mutated("hidden_cue_claimed_visible", source, ident,
                lambda a: a["cues"][0].update({"observable": True, "observation_bad_pairs": []}))
        mutated("unavailable_raw_cue_certificate", source, ident,
                lambda a: a["epistemic"]["raw_minimal_cue_certificates"][0].update({"certificates": [["zero_fiber"]]}))

        source = "04_coupling_conditioning.json"
        def fake_commutation(a):
            v = next(v for v in a["coupling"]["views"] if v["id"] == "result")
            v.update({"status": "pass", "bad": [], "first": None})
            a["coupling"]["sync_sound"] = True
            a["quality"]["sync_sound"] = True
        mutated("bogus_commutation_certificate", source, "coupled.spread", fake_commutation)
        mutated("forged_task_radius", source, "coupled.compact",
                lambda a: a["conditioning"]["task_radius"].update({"value": "1/2"}))
        mutated("forged_voronoi_margin", source, "coupled.spread",
                lambda a: a["conditioning"]["voronoi_margin"].update({"value": "1/2"}))
        mutated("forged_grid_margin", source, "coupled.compact",
                lambda a: a["conditioning"]["grid_margin"].update({"value": "1"}))
        mutated("grid_kernel_collapse_erased", source, "coupled.compact",
                lambda a: a["modalities"][1].update({"adequate": True, "bad_pairs": []}))
        mutated("false_pareto_dominance", source, None,
                lambda r: r["comparisons"][0].update({"verdict": "left_dominates"}))
        mutated("forged_comparison_coordinate", source, None,
                lambda r: r["comparisons"][0]["coordinates"][0].update({"order": "better" if r["comparisons"][0]["coordinates"][0]["order"] != "better" else "worse"}))
        mutated("coupled_separation_suppressed", source, "coupled.compact",
                lambda a: a["epistemic"]["separators"].update({"E2_E3": None}))
        mutated("fabricated_visible_trace", source, "coupled.compact",
                lambda a: a["epistemic"]["separators"]["E2_E3"]["right"]["records"][0].update({"observation": ["0"]}))

        source = "01_table_vs_intrinsic.json"
        def promote(a):
            a["laws"]["partition"] = {"A": ["result_matches_input"], "L": [], "E": [], "U": []}
            a["laws"]["details"][0]["tier"] = "A"
            a["laws"].update({"table_free": True, "lookup_paths": []})
        mutated("table_dependency_promoted_to_native", source, "algebra.table", promote)
        mutated("boolean_forged_as_integer", source, "algebra.intrinsic",
                lambda a: a["laws"].update({"table_free": 1}))
        mutated("missing_audit_section", source, "algebra.intrinsic", lambda a: a.pop("cues"))
        mutated("extra_certificate_field", source, None, lambda r: r.update({"trusted": True}))
        mutated("wrong_input_binding", source, None, lambda r: r.update({"input_sha256": "0"*64}))
        mutated("noncanonical_rational_margin", source, "algebra.intrinsic",
                lambda a: a["conditioning"]["task_radius"].update({"value": "2/4"}))
        mutated("integer_substituted_for_rational", source, "algebra.intrinsic",
                lambda a: a["conditioning"]["task_radius"].update({"value": 1}))

        source = "05_stabilizer_obstruction.json"
        ident = reports[source]["audits"][0]["id"]
        def fake_selector(a):
            a["coupling"]["edits"][0].update({"fixed_lifts": [0], "orbit_admissible_fixed_lifts": [0],
                                             "selector_exists": True, "selector_obstruction": False})
        mutated("fake_stabilizer_fixed_lift", source, ident, fake_selector)
        mutated("chosen_lift_equivariance_erased", source, ident, lambda a: a["coupling"].update({"equivariance_failures": []}))

        source = "01_table_vs_intrinsic.json"
        raw = json.dumps(reports[source])
        cases.append(("floating_report_number", inputs[source], raw.replace('"value": "1/2"', '"value": 0.5', 1)))
        cases.append(("duplicate_report_key", inputs[source], '{"schema":"forged",'+raw[1:]))
        cases.append(("duplicate_input_key", '{"schema":"forged",'+inputs[source].lstrip()[1:], raw))
        bad_input = json.loads(inputs[source])
        bad_input["candidates"][0]["observation"] = [["x", True]]
        cases.append(("boolean_input_index", json.dumps(bad_input), raw))

        results = []
        for label, input_text, report_text in cases:
            ip, rp = work/"candidate.json", work/"forged.json"
            ip.write_text(input_text, encoding="utf-8")
            rp.write_text(report_text, encoding="utf-8")
            for flags in (["-I"], ["-I", "-O"]):
                rejected = run([sys.executable]+flags+[str(work/"checker.py"), str(ip), str(rp)], work)
                need(rejected.returncode != 0, "forgery accepted: " + label + " " + str(flags))
                results.append({"case": label, "flags": flags, "rejected": True})
        receipt = {"schema": "q100.forgery-results/1", "status": "passed", "cases": len(cases),
                   "rejections": len(results), "positive_controls": len(controls), "controls": controls,
                   "results": results, "checker_sha256": hashlib.sha256((ROOT/"checker.py").read_bytes()).hexdigest(),
                   "engine_sha256": hashlib.sha256((ROOT/"engine.py").read_bytes()).hexdigest()}
        (ROOT/"reports").mkdir(exist_ok=True)
        (ROOT/"reports"/"forgery_results.json").write_text(json.dumps(receipt, indent=2, sort_keys=True)+"\n")
        print(json.dumps({k: receipt[k] for k in ("status", "cases", "rejections", "positive_controls")}, sort_keys=True))


if __name__ == "__main__":
    main()
