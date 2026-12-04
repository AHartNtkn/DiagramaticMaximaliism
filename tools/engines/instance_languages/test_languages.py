import json
from pathlib import Path
import unittest

from engine import derive, read_pair, verify

EXAMPLES = Path(__file__).parent / "examples"


class NativeReadings(unittest.TestCase):
    def test_task_changes_the_roles_on_a_truncated_boolean_lattice(self):
        source = json.loads((EXAMPLES / "rank-three-flats.json").read_text())
        states = [s for s in range(16) if s.bit_count() <= 2 or s == 15]
        for task, width in [("meet", 4), ("join", 6)]:
            source["task"] = task
            design = derive(source)
            self.assertEqual(verify(source, design), 2 * len(states) ** 2)
            self.assertEqual(len(design["rulers"]), width)
            for i, a in enumerate(states):
                for j, b in enumerate(states):
                    join = a | b
                    if join.bit_count() > 2:
                        join = 15
                    for op, answer in [("meet", a & b), ("join", join)]:
                        index = read_pair(task, design["coordinates"], i, j, op)
                        self.assertEqual(states[index], answer)

    def test_metric_and_changed_source(self):
        source = json.loads((EXAMPLES / "two-branches.json").read_text())
        for orientation in ("roots", "all"):
            source["orientation"] = orientation
            design = derive(source)
            self.assertEqual(verify(source, design), 49)
            self.assertEqual(read_pair("distance", design["coordinates"], 5, 6, "distance"), 5)
        triangle = {"distance": [[0,1,1], [1,0,1], [1,1,0]]}
        with self.assertRaisesRegex(ValueError, "equidistant"):
            derive(triangle)

    def test_single_state_and_join_tables(self):
        for source in [{"distance": [[0]]}, {"meet": [[0]], "join": [[0]]}]:
            design = derive(source)
            self.assertEqual(design["rulers"], [])
            verify(source, design)
