import itertools
import json
from pathlib import Path
import unittest

from workbench import build, check, figure
from retention import NativeDevice, execute


class RetentionTest(unittest.TestCase):
    def test_retention_by_independent_source_partitions(self):
        # Readable signals are x0, x0+x1 and x1+x2. Inspect arbitrary subsets.
        # Count distinct target outputs at each *identical release observation*;
        # this lower bound applies even to a nonlinear frozen record.
        gates = [{"id": f"b{i}", "op": "input", "index": i} for i in range(3)]
        gates += [{"id": f"s{i}", "op": "xor", "args": [f"b{i}", f"b{i+1}"]} for i in range(2)]
        for mask, b, t in itertools.product(range(8), range(8), range(1, 8)):
            probes = [name for i, name in enumerate(["b0", "s0", "s1"]) if mask >> i & 1]
            source = {"n": 3, "gates": gates, "probes": probes,
                      "release_rows": [b], "target_rows": [t, 5]}
            report = build(source)
            fibres, after_release = {}, {}
            for x in range(8):
                bits = [(x >> i) & 1 for i in range(3)]
                observed = dict(b0=bits[0], s0=bits[0]^bits[1], s1=bits[1]^bits[2])
                release = sum(bits[i] for i in range(3) if b >> i & 1) % 2
                target = (sum(bits[i] for i in range(3) if t >> i & 1) % 2, bits[0]^bits[2])
                fibres.setdefault((release, *(observed[name] for name in probes)), set()).add(target)
                after_release.setdefault(release, set()).add(target)
                if report["status"] == "possible":
                    answer = execute(source, report["certificate"], NativeDevice(source, x))["answer"]
                    self.assertEqual(tuple(answer), target)
            feasible = all(len(group) == 1 for group in fibres.values())
            self.assertEqual(report["status"] == "possible", feasible)
            if feasible:
                self.assertEqual(2**report["certificate"]["retained_bits"],
                                 max(map(len, after_release.values())))

    def test_changed_tree_and_unreachable_target(self):
        source = json.loads(Path(__file__).with_name("examples").joinpath("branches.json").read_text())
        report = build(source, "11001")
        self.assertEqual(report["selected_edge_ids"], ["AB", "BD", "DE"])
        self.assertEqual(report["trace"]["readback"]["answer"], [1])
        check(source, report)
        self.assertIn("Original probes disabled", figure(report))
        source["edges"][-1]["v"] = 2
        self.assertEqual(build(source)["status"], "impossible")
        source["targets"] = [0]
        self.assertEqual(build(source)["retained_bits"], 0)
