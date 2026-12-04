"""Exercise the public subject workflow, its saved evidence and failed revisions."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TOOLS = Path(__file__).resolve().parent
ACTIONS = TOOLS / "engines/action_views/examples/register.json"


def invoke(*args):
    return subprocess.run([sys.executable, TOOLS / "dm.py", "subject", *args, "--json"],
                          text=True, capture_output=True)


class SubjectWorkspaceTests(unittest.TestCase):
    def test_open_reopen_revise_and_recover_after_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "commands.json"
            project = root / "work"
            source.write_bytes(ACTIONS.read_bytes())
            opening = invoke("open", source, project, "--need", "actual-history", "--need", "Explain the last swap")
            self.assertEqual(opening.returncode, 0, opening.stderr)
            first = json.loads(opening.stdout)
            self.assertEqual([r["status"] for r in first["requirements"]], ["partial", "unassessed"])
            self.assertEqual(json.loads(invoke("show", project).stdout), first)
            folder = Path(first["directory"])
            self.assertTrue((folder / "index.html").is_file())
            for claim in first["claims"]:
                self.assertTrue((folder / claim["evidence"]).is_file())
            raw = json.loads(source.read_text())
            raw["commands"] = []
            source.write_text(json.dumps(raw))
            revision = invoke("refresh", project, "--source", source)
            self.assertEqual(revision.returncode, 0, revision.stderr)
            second = json.loads(revision.stdout)
            self.assertEqual(second["requirements"][0]["status"], "covered")
            self.assertEqual(second["requirements"][1]["status"], "unassessed")
            self.assertNotEqual(second["directory"], first["directory"])
            self.assertEqual(json.loads((folder / first["source"]).read_text()), json.loads(ACTIONS.read_text()))
            self.assertNotEqual(invoke("refresh", project, "--resolution", "2").returncode, 0)
            source.write_text("{")
            self.assertNotEqual(invoke("refresh", project, "--source", source).returncode, 0)
            self.assertEqual(json.loads(invoke("show", project).stdout), second)
            final = json.loads(invoke("refresh", project, "--clear-needs").stdout)
            self.assertEqual(final["requirements"], [])
            self.assertNotEqual(invoke("open", ACTIONS, project).returncode, 0)

    def test_unknown_subject_does_not_publish_an_empty_record(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "unhandled.json"
            source.write_text('{"kind":"other"}')
            outcome = invoke("open", source, root / "subject")
            self.assertEqual(outcome.returncode, 2)
            self.assertIn("No subject workspace route", outcome.stderr)
            self.assertFalse((root / "subject").exists())


if __name__ == "__main__":
    unittest.main()
