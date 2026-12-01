"""Independent finite oracles for the three pre-freeze world specifications."""
import importlib.util
import itertools
import math
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
module = importlib.util.spec_from_file_location("q76_math_producer", ROOT / "compiler.py")
engine = importlib.util.module_from_spec(module)
module.loader.exec_module(engine)


def proper_crossing(first, second):
    def endpoints(line):
        fields = line["attrs"]
        return ((fields["x1"], fields["y1"]), (fields["x2"], fields["y2"]))

    def determinant(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    a, b = endpoints(first)
    c, d = endpoints(second)
    return determinant(a, b, c) * determinant(a, b, d) < 0 and (
        determinant(c, d, a) * determinant(c, d, b) < 0
    )


def flow_input(edges):
    return {
        "n": 3, "source": 0, "sink": 2, "edges": edges,
        "positions": [[75, 80], [200, 125], [330, 80]],
    }


def length_one_or_two_paths(edges, flow):
    """Every simple 0-to-2 path on three vertices has one of these two forms."""
    darts = []
    for index, ((u, v, capacity), f) in enumerate(zip(edges, flow), start=1):
        if capacity > f:
            darts.append((u, v, index, capacity - f))
        if f > 0:
            darts.append((v, u, -index, f))
    result = {}
    for u, v, first, residual in darts:
        if u != 0:
            continue
        if v == 2:
            result[(first,)] = residual
        if v == 1:
            for start, end, second, available in darts:
                if (start, end) == (1, 2):
                    result[first, second] = min(residual, available)
    return result


def cut_capacity(edges, source_side):
    return sum(capacity for u, v, capacity in edges if u in source_side and v not in source_side)


class MathematicalOracles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gcd, cls.sorting, cls.flow = (
            engine.loads((ROOT / "specs" / f"{name}.json").read_text(encoding="utf-8"))
            for name in ("gcd", "sorting", "maxflow")
        )

    def verify_gcd(self, a, b, count_cells):
        output = engine.execute(self.gcd, {"a": a, "b": b})
        d = math.gcd(a, b)
        certificate = output["certificate"]
        self.assertEqual(certificate["g"], d)
        self.assertEqual(certificate["tile_side"], d)
        p, q = certificate["coefficients"]
        self.assertEqual(p * a + q * b, d)
        x, y = max(a, b), min(a, b)
        expected_quotients = []
        for snap in output["snapshots"]:
            self.assertEqual(snap["state"]["v"], [x, y])
            self.assertEqual(snap["potential"], x * y)
            scale = max(1, 700 // max(a, b))
            active = [node["attrs"] for node in snap["scene"]["nodes"]
                      if node["tag"] == "rect" and node["attrs"]["fill"] == "#e9ac49"]
            self.assertEqual(len(active), 1)
            self.assertEqual(active[0]["width"] * active[0]["height"], scale**2 * x * y)
            self.assertEqual(snap["terminal"], y == 0)
            self.assertEqual(snap["choices"], [x // y] if y else [])
            if y:
                quotient, remainder = divmod(x, y)
                expected_quotients.append(quotient)
                x, y = y, remainder
        self.assertEqual(certificate["quotients"], expected_quotients)
        self.assertEqual(output["summary"]["work"], sum(expected_quotients))
        final = output["snapshots"][-1]["state"]
        if count_cells:
            # Assign each cell to its actual tile position, so overlaps and gaps
            # cannot cancel in this independent coverage test.
            cells = set()
            for strip in final["tiles"]:
                side = strip["side"]
                for k in range(strip["count"]):
                    left = strip["x"] + (k * side if strip["axis"] == 0 else 0)
                    top = strip["y"] + (k * side if strip["axis"] == 1 else 0)
                    for cell in itertools.product(range(left, left + side), range(top, top + side)):
                        self.assertNotIn(cell, cells)
                        cells.add(cell)
            self.assertEqual(cells, set(itertools.product(range(max(a, b)), range(min(a, b)))))

    def test_euclidean_oracle_all_pairs_through_twenty(self):
        for a, b in itertools.product(range(1, 21), repeat=2):
            with self.subTest(a=a, b=b):
                self.verify_gcd(a, b, count_cells=True)

    def test_scaled_consecutive_fibonacci_beyond_binary64(self):
        f, g = 1, 1
        for _ in range(18):
            f, g = f + g, f
        scale = 2**96 + 7
        for a, b in ((f * scale, g * scale), (g * scale, f * scale)):
            self.assertEqual(math.gcd(a, b), scale)
            self.verify_gcd(a, b, count_cells=False)

    def test_all_permutations_up_to_five_and_every_legal_swap(self):
        for n in range(6):
            for perm in itertools.permutations(range(1, n + 1)):
                with self.subTest(perm=perm):
                    inp = {"permutation": list(perm)}
                    state = engine.initial(self.sorting, inp)
                    snap = engine.snapshot(self.sorting, inp, state)
                    inversions = sum(a > b for a, b in itertools.combinations(perm, 2))
                    choices = [j for j in range(n - 1) if perm[j] > perm[j + 1]]
                    self.assertEqual(snap["choices"], choices)
                    self.assertEqual(snap["terminal"], inversions == 0)
                    self.assertEqual(snap["potential"], inversions)
                    lines = [node for node in snap["scene"]["nodes"] if node["tag"] == "line"]
                    self.assertEqual(len(lines), n)
                    self.assertEqual(sum(proper_crossing(a, b) for a, b in itertools.combinations(lines, 2)),
                                     inversions)
                    for j in choices:
                        target = engine.step(self.sorting, inp, state, j)
                        expected = list(perm)
                        expected[j], expected[j + 1] = expected[j + 1], expected[j]
                        self.assertEqual(target["p"], expected)
                        self.assertEqual(engine.snapshot(self.sorting, inp, target)["potential"], inversions - 1)

    def test_all_binary_directed_three_vertex_networks_and_reachable_flows(self):
        endpoints = list(itertools.permutations(range(3), 2))
        for caps in itertools.product((0, 1), repeat=len(endpoints)):
            edges = [[u, v, cap] for (u, v), cap in zip(endpoints, caps)]
            with self.subTest(capacities=caps):
                optimum = min(cut_capacity(edges, side) for side in ({0}, {0, 1}))
                inp = flow_input(edges)
                seen = set()
                frontier = [(engine.initial(self.flow, inp), [])]
                while frontier:
                    state, history = frontier.pop()
                    f = tuple(state["f"])
                    if f in seen:
                        continue
                    seen.add(f)
                    self.assertTrue(all(0 <= value <= cap for value, cap in zip(f, caps)))
                    balance = [0] * 3
                    for (u, v), amount in zip(endpoints, f):
                        balance[u] -= amount
                        balance[v] += amount
                    self.assertEqual(balance[1], 0)
                    value = -balance[0]
                    self.assertEqual(value, balance[2])
                    snap = engine.snapshot(self.flow, inp, state)
                    choices = {tuple(a["path"]): a["delta"] for a in snap["choices"]}
                    self.assertEqual(len(choices), len(snap["choices"]))
                    self.assertEqual(choices, length_one_or_two_paths(edges, f))
                    self.assertEqual(snap["potential"], sum(c for u, _, c in edges if u == 0) - value)
                    headroom = [node["attrs"] for node in snap["scene"]["nodes"]
                                if node["tag"] == "rect" and node["attrs"]["fill"] == "#edb465"]
                    self.assertEqual(len(headroom), 1)
                    self.assertEqual(headroom[0]["width"], 12 * snap["potential"])
                    self.assertEqual(snap["terminal"], not choices)
                    self.assertEqual(snap["terminal"], value == optimum)
                    if snap["terminal"]:
                        cert = engine.execute(self.flow, inp, actions=history)["certificate"]
                        side = set(cert["S"])
                        self.assertEqual(set(cert["T"]), set(range(3)) - side)
                        self.assertIn(0, side)
                        self.assertNotIn(2, side)
                        self.assertEqual(cut_capacity(edges, side), optimum)
                        self.assertEqual(cert["capacity"], optimum)
                        self.assertEqual(cert["value"], optimum)
                        self.assertEqual(tuple(cert["flow"]), f)
                    for action in snap["choices"]:
                        target = engine.step(self.flow, inp, state, action)
                        expected = list(f)
                        for mark in action["path"]:
                            expected[abs(mark) - 1] += action["delta"] if mark > 0 else -action["delta"]
                        self.assertEqual(target["f"], expected)
                        frontier.append((target, history + [action]))

    def test_loops_at_all_vertices_and_incoming_source_and_outgoing_sink(self):
        edges = [[0, 0, 9], [2, 0, 11], [2, 1, 6], [1, 2, 3], [0, 1, 5],
                 [1, 1, 7], [2, 2, 8]]
        inp = flow_input(edges)
        run = engine.execute(self.flow, inp)
        self.assertEqual(run["actions"], [{"path": [5, 4], "delta": 3}])
        self.assertEqual([s["potential"] for s in run["snapshots"]], [14, 11])
        cert = run["certificate"]
        self.assertEqual(cert["flow"], [0, 0, 0, 3, 3, 0, 0])
        self.assertEqual(cert["S"], [0, 1])
        self.assertEqual(cert["T"], [2])
        self.assertEqual(cert["forward_cut_edges"], [3])
        self.assertEqual(cert["backward_cut_edges"], [1, 2])
        self.assertEqual(cert["value"], 3)
        self.assertEqual(cert["capacity"], 3)

    def rejected_by_invariant(self, spec, inp, state, raw, identifier):
        candidate = engine.apply_operations(spec, inp, state, raw)
        with self.assertRaises(engine.Rejected) as failure:
            engine.snapshot(spec, inp, candidate)
        self.assertEqual(failure.exception.witness, {"code": "invariant", "id": identifier})
        return candidate

    def test_endpoint_provenance_rejects_valid_noncanonical_bezout_and_forged_history(self):
        inp = {"a": 8, "b": 6}
        end = engine.execute(self.gcd, inp)["snapshots"][-1]["state"]
        self.assertEqual(end["quotients"], [1, 3])
        self.assertEqual(end["B"], [[1, -1], [-3, 4]])
        self.rejected_by_invariant(self.gcd, inp, end,
            [{"op": "assign", "values": {"quotients": [42]}}], "tiling_execution_provenance")
        target = self.rejected_by_invariant(self.gcd, inp, end,
            [{"op": "unimodular", "field": "v", "basis": "B", "matrix": [[1, 1], [0, 1]]}],
            "tiling_execution_provenance")
        self.assertEqual(target["v"], [2, 0])
        self.assertEqual(target["B"][0], [-2, 3])
        self.assertEqual(8 * -2 + 6 * 3, 2)

        inp = {"a": 21, "b": 13}
        end = engine.execute(self.gcd, inp)["snapshots"][-1]["state"]
        tiles = end["tiles"]
        # Retain the same tile records and absolute geometry, including the final
        # square, while contradicting the chronological strip construction.
        reordered = [tiles[1], tiles[0], *tiles[2:]]
        self.rejected_by_invariant(self.gcd, inp, end,
            [{"op": "assign", "values": {"tiles": reordered}}], "tiling_execution_provenance")

    def test_raw_edits_witness_guarded_clauses(self):
        inp = {"permutation": [3, 2, 1]}
        state = engine.initial(self.sorting, inp)
        target = self.rejected_by_invariant(self.sorting, inp, state,
            [{"op": "assign", "values": {"cursor": 2}}], "cursor_domain")
        self.assertEqual(target["p"], state["p"])

        inp = {"a": 8, "b": 6}
        state = engine.step(self.gcd, inp, engine.initial(self.gcd, inp), 1)
        target = self.rejected_by_invariant(self.gcd, inp, state,
            [{"op": "assign", "values": {"tiles": []}}], "exact_area_partition")
        self.assertEqual(target["B"], state["B"])
        self.assertEqual(target["v"], state["v"])
        self.rejected_by_invariant(self.gcd, inp, state,
            [{"op": "assign", "values": {"rect": state["rect"] | {"axis": 0}}}],
            "oriented_remaining_rectangle")

        def path_edit(inp, path, amount):
            return [{"op": "chain_add", "field": "f", "edges": inp["edges"], "source": 0,
                     "sink": 2, "path": path, "amount": amount}]

        inp = flow_input([[0, 1, 1], [1, 2, 1]])
        target = self.rejected_by_invariant(self.flow, inp, engine.initial(self.flow, inp),
            path_edit(inp, [1, 2], 2), "edge_capacity_bounds")
        self.assertEqual(target["f"], [2, 2])  # Internal signed balance is still zero.

        inp = flow_input([[2, 0, 1]])
        target = self.rejected_by_invariant(self.flow, inp, engine.initial(self.flow, inp),
            path_edit(inp, [-1], -1), "flow_value_bounds")
        self.assertEqual(target["f"], [1])  # Within capacity, but net source value is minus one.


if __name__ == "__main__":
    unittest.main()
