from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

if __package__:
    from .subject_interventions import build
else:
    from subject_interventions import build

FIXTURE = Path(__file__).parent / "examples" / "briefs" / "source-interventions.json"


class InterventionSubjectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.brief = json.loads(FIXTURE.read_text())

    def run_route(self, data, label, previous=None):
        run = self.root / label
        views = run / "views"
        views.mkdir(parents=True)
        brief = run / "source.json"
        brief.write_text(json.dumps(data))
        result = build(brief, views, previous)
        for path in result["artifacts"]:
            self.assertTrue((views / path).is_file())
        return views, {c["id"]: c for c in result["claims"]}

    def test_recheck_source_law_changes_and_corrupt_previous(self):
        first, claims = self.run_route(self.brief, "original")
        self.assertIn("unreachable", claims["endpoint-readings"]["detail"])
        changed = deepcopy(self.brief)
        changed["source"]["edges"].append([0, 3, 1])
        second, _ = self.run_route(changed, "bypass", first)
        rev = json.loads((second / "revision.json").read_text())
        self.assertEqual(rev["previous_example"]["answer"], 0)
        self.assertEqual(rev["current_example"]["path"], ["request", "collector", "delivered"])
        self.assertEqual(rev["outcome"], "compared")
        log = second / "interventions" / "transcript.json"
        invalid = json.loads(log.read_text())
        invalid["records"][-1]["answer"] = 0
        log.write_text(json.dumps(invalid))
        third, claims = self.run_route(changed, "bad_previous", second)
        self.assertEqual(json.loads((third / "revision.json").read_text())["outcome"], "unverified")
        self.assertEqual(claims["endpoint-readings"]["status"], "covered")

    def test_coefficient_evidence_and_contract_changes(self):
        self.brief["source"]["algebra"] = "f3"
        self.brief["workload"] = [{"op": "query", "from": 0, "to": 4, "evidence": True}]
        self.brief["source"]["edges"][3][2] = 2
        old, _ = self.run_route(self.brief, "cancelled")
        self.brief["source"]["edges"][3][2] = 1
        new, _ = self.run_route(self.brief, "uncancelled", old)
        rev = json.loads((new / "revision.json").read_text())
        self.assertEqual(rev["previous_example"]["values"][-1], ["delivered", 0])
        self.assertEqual(rev["current_example"]["values"][-1], ["delivered", 2])
        self.assertIn("coefficient 2 modulo 3", rev["detail"])
        self.brief["source"]["labels"][-1] = "other"
        renamed, _ = self.run_route(self.brief, "other_endpoint", new)
        self.assertEqual(json.loads((renamed / "revision.json").read_text())["outcome"], "different-contract")
        self.brief["source"]["algebra"] = "bool"
        algebra, _ = self.run_route(self.brief, "other_algebra", renamed)
        self.assertIn("algebra changed", json.loads((algebra / "revision.json").read_text())["detail"])

    def test_empty_workload_and_explicit_schema(self):
        self.brief["workload"] = []
        _, claims = self.run_route(self.brief, "empty")
        self.assertEqual(claims["endpoint-choice"]["status"], "choice")
        for i, brief in enumerate(({k: v for k, v in self.brief.items() if k != "workload"},
                                   {**self.brief, "unknown": True})):
            with self.assertRaisesRegex(ValueError, "requires exactly"):
                self.run_route(brief, str(i))


if __name__ == "__main__":
    unittest.main()
