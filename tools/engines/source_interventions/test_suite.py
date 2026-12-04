"""Check interventions against direct traversal and signed path sums."""
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from checker import check_directory
from design import design
from producer import Engine, read_json

EXAMPLES = Path(__file__).parent / "examples"


def native_paths(source, enabled, start, target):
    if not enabled[start] or not enabled[target]:
        return []
    if target == start:
        return [(1, [start])]
    result = []
    for i, j, coefficient in source["edges"]:
        if i == start and start < j <= target and coefficient:
            for weight, path in native_paths(source, enabled, j, target):
                result.append((coefficient * weight, [i] + path))
    return result


class InterventionTests(unittest.TestCase):
    def test_all_masks_and_endpoint_pairs_on_overlapping_routes(self):
        for algebra in ("bool", "f3"):
            source = {"schema": "interventions.source/1", "algebra": algebra, "width": 3,
                      "labels": list("abcdef"), "edges": []}
            for i in range(6):
                for j in range(i + 1, min(i + 4, 6)):
                    if (i + j) % 4 != 1:
                        value = 1 if algebra == "bool" else 1 + (2 * i + j) % 2
                        source["edges"].append([i, j, value])
            engine = Engine.from_source(source)
            for mask in product((0, 1), repeat=6):
                for i, gate in enumerate(mask):
                    engine.set_gate(i, gate)
                for i, j in product(range(6), repeat=2):
                    paths = native_paths(source, mask, i, j)
                    reading = engine.query(i, j, evidence=True)
                    expected = int(bool(paths)) if algebra == "bool" else sum(p[0] for p in paths) % 3
                    self.assertEqual(reading["answer"], expected, (algebra, mask, i, j))
                    if algebra == "bool" and paths:
                        self.assertIn(reading["path"], [path for _, path in paths])

    def test_added_bypass_and_locked_roles(self):
        source = read_json(EXAMPLES / "relay.json")
        workload = read_json(EXAMPLES / "relay-workload.json")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            design(source, workload, root / "original")
            def queries(name):
                records = read_json(root / name / "transcript.json")["records"]
                return [row["answer"] for row in records if row["op"] == "query"]
            self.assertEqual(queries("original"), [1, 1, 0, 1])
            changed = {**source, "edges": source["edges"] + [[0, 4, 1]]}
            with self.assertRaisesRegex(ValueError, "width"):
                design(changed, workload, root / "narrow")
            changed["width"] = 4
            design(changed, workload, root / "bypass")
            self.assertEqual(queries("bypass"), [1, 1, 1, 1])
            self.assertEqual(check_directory(changed, workload, root / "bypass")["operations"]["paths"], 4)
            with self.assertRaisesRegex(ValueError, "allowed intervention"):
                design(source, [{"op": "set", "vertex": 0, "value": 0}], root / "fixed")
            with self.assertRaisesRegex(ValueError, "wrong fields"):
                design(source, [{"op": "query", "from": 0, "to": 4, "remove": 1}], root / "unknown")

    def test_field_cancellation_and_native_trace(self):
        source = read_json(EXAMPLES / "cancellation.json")
        workload = read_json(EXAMPLES / "relay-workload.json")
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "result"
            design(source, workload, out)
            records = read_json(out / "transcript.json")["records"]
            self.assertEqual([r["answer"] for r in records if r["op"] == "query"], [0, 1, 0, 2])
            self.assertEqual(records[2]["trace"]["values"], [1, 0, 2, 2, 1])
            self.assertIn("forward=0", (out / "diagram.html").read_text())


if __name__ == "__main__":
    unittest.main()
