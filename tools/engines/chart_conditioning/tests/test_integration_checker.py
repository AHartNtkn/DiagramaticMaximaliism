"""Attack actual benchmark certificates through the isolated public checker CLI."""

import copy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


def hash_instance(instance):
    return hashlib.sha256(json.dumps(instance, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True).encode()).hexdigest()


class BenchmarkCertificateAttacks(unittest.TestCase):
    def load_case(self, name):
        return (json.loads((ROOT / "instances" / (name + ".json")).read_text()),
                json.loads((ROOT / "reports" / (name + ".json")).read_text()))

    def check(self, instance, report, expected):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "instance.json"
            certificate = Path(directory) / "report.json"
            source.write_text(json.dumps(instance))
            certificate.write_text(json.dumps(report))
            result = subprocess.run([sys.executable, "-I", str(ROOT / "checker.py"),
                                     str(source), str(certificate)], text=True,
                                    capture_output=True, timeout=60)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["status"], "ok" if expected else "rejected", result.stdout)
            self.assertEqual(result.returncode == 0, expected, result.stdout + result.stderr)
            return payload

    def test_all_existing_benchmark_certificates_pass_isolated_reconstruction(self):
        cases = sorted((ROOT / "instances").glob("*.json"))
        self.assertGreaterEqual(len(cases), 16)
        for path in cases:
            with self.subTest(instance=path.stem):
                self.check(*self.load_case(path.stem), expected=True)

    def test_forged_zoom_cannot_claim_unit_viewport_after_doubling_span(self):
        instance, report = self.load_case("chain_10")
        raw = next(c for c in report["candidates"] if c["id"] == "raw")
        forged = copy.deepcopy(raw)
        forged["id"] = "forbidden_scale"
        for point in forged["points"]:
            point["xy"][0] = str(2 * Fraction(point["xy"][0]))
        for margin in forged["margins"]:
            margin["value"] = str(min(Fraction(1), 2 * Fraction(margin["value"])))
        mu = min(Fraction(m["value"]) for m in forged["margins"])
        inverse = 1 / (2 * mu)
        forged.update(mu=str(mu), kappa=str(1 / mu),
                      grid_safe_N=inverse.numerator // inverse.denominator + 1)
        report["candidates"] = [forged if c["id"] == "forbidden_scale" else c for c in report["candidates"]]
        report["best"] = "forbidden_scale"
        self.check(instance, report, expected=False)

    def test_source_and_report_cannot_jointly_renormalize_outside_unit_square(self):
        instance, report = self.load_case("boolean_square")
        for point in instance["points"]:
            point["xy"] = [str(2 * Fraction(q)) for q in point["xy"]]
        # The report hash is recomputed, so rejection must not rely on its digest.
        report["instance_sha256"] = hash_instance(instance)
        payload = self.check(instance, report, expected=False)
        self.assertIn("source point outside unit viewport", payload["error"])

    def test_true_face_incidence_cannot_be_reclassified_as_positive_slack(self):
        instance, report = self.load_case("boolean_sliver_1024")
        incidences = next(s for s in instance["structures"] if s["kind"] == "incidences")
        point, line = incidences["pairs"][0]
        instance["predicates"].append({"id": "false_face_slack", "kind": "line_side",
                                       "point": point, "line": line, "sign": 1})
        report["instance_sha256"] = hash_instance(instance)
        for candidate in report["candidates"]:
            if candidate["valid"]:
                candidate["margins"].append({"id": "false_face_slack", "value": "1/1024"})
        payload = self.check(instance, report, expected=False)
        self.assertIn("false baseline predicate: false_face_slack", payload["error"])

    def test_nonincidence_cannot_be_forged_into_the_structural_incidence_table(self):
        instance, report = self.load_case("pappus_128")
        nonincident = next(p for p in instance["predicates"] if p["kind"] == "line_side")
        instance["structures"][0]["pairs"].append([nonincident["point"], nonincident["line"]])
        report["instance_sha256"] = hash_instance(instance)
        payload = self.check(instance, report, expected=False)
        self.assertIn("false structural incidence", payload["error"])

    def test_layout_program_optimality_checks_every_primal_and_dual_coordinate(self):
        for mutation in ["primal", "dual", "value", "dual_length"]:
            instance, report = self.load_case("chain_10")
            certificate = report["optima"][0]
            self.assertEqual(len(certificate["primal"]), 3)
            if mutation == "primal":
                certificate["primal"][1] = "2"
            elif mutation == "dual":
                certificate["dual"][0] = "0"
            elif mutation == "value":
                certificate["value"] = "1/1024"
            else:
                certificate["dual"].pop()
            self.check(instance, report, expected=False)

    def test_projective_chart_cannot_retain_affine_mixture_law_in_ledger(self):
        instance, report = self.load_case("pappus_128")
        candidate = next(c for c in report["candidates"] if c["id"] == "projective")
        candidate["ledger"] = sorted(candidate["ledger"] + ["affine_combination"])
        self.check(instance, report, expected=False)

    def test_declared_candidate_family_cannot_silently_drop_bad_chart(self):
        instance, report = self.load_case("boolean_sliver_1024")
        report["candidates"] = [c for c in report["candidates"] if c["valid"]]
        self.check(instance, report, expected=False)

    def test_chart_maximum_must_compare_all_admitted_candidates(self):
        instance, report = self.load_case("roots_4096")
        report["best"] = "raw"
        self.check(instance, report, expected=False)


if __name__ == "__main__":
    unittest.main()
