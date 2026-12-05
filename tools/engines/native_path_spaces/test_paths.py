from itertools import permutations, product
import unittest

from paths import Source
from workbench import check, solve


def query(start, via, goal):
    return {"start": start, "via": via, "goal": goal}


def shortest_through(source, start, via, goal, bound):
    """Explicit words in native events as an independent finite oracle."""
    frontier = [(start,)]
    excluded = {tuple(word) for word in source.get("forbidden", [])}
    for distance in range(bound + 1):
        next_frontier = []
        for word in frontier:
            if word[-1] == goal and via in word:
                return distance
            for index in range(len(start)):
                bits = list(word[-1])
                bits[index] = "0" if bits[index] == "1" else "1"
                step = "".join(bits)
                if any(step[source["events"].index(b)] == "1" and step[source["events"].index(a)] == "0"
                       for a, b in source["requires"]):
                    continue
                extended = word + (step,)
                if not any(extended[-len(bad):] == bad for bad in excluded):
                    next_frontier.append(extended)
        frontier = next_frontier
    return None


class NativePathsTest(unittest.TestCase):
    def test_a_later_passage_remembers_a_detour(self):
        # Removing c and then adding b forces us to choose where to visit 101.
        # Visit the same site twice without pretending it starts a new history.
        spec = {"events": ["a", "b", "c"], "requires": [["a", "b"]],
                "forbidden": [["100", "101", "111"], ["001", "101", "111"]]}
        for rule in ([], spec["forbidden"]):
            source = {**spec, "forbidden": rule}
            inputs = query("000", "101", "111")
            certificate = solve(source, inputs["start"], inputs["goal"], inputs["via"])
            self.assertTrue(check(source, certificate, inputs))
            expected = shortest_through(source, "000", "101", "111", 5)
            self.assertEqual(certificate["answer"], expected)
            self.assertEqual(expected, 5 if rule else 3)

    def test_chart_points_and_native_states_for_all_event_orderings(self):
        for events in permutations("abc"):
            source = Source({"events": events, "requires": [["a", "b"]]})
            chains = source.chains()
            self.assertEqual(len(chains), 2)
            a, b, lower, upper = source.corridor(chains)
            positions = {(i, j) for i in range(len(a)+1) for j in range(lower[i], upper[i]+1)}
            expected = {source.chart(source.parse("".join(bits)), chains) for bits in product("01", repeat=3)
                        if bits[events.index("a")] == "1" or bits[events.index("b")] == "0"}
            self.assertEqual(positions, expected)
            self.assertEqual(len(expected), 6)
            point = [{"a": "1", "b": "1/3", "c": "1/2"}[e] for e in events]
            self.assertEqual(source.decode_point(point)["active"], {"b": "1/3", "c": "1/2"})

    def test_changed_rule_prevents_shared_fractional_progress(self):
        points = [["1","0","0"], ["1","1/2","1/2"], ["1","1","1"]]
        raw = {"events": ["a","b","c"], "requires": [["a","b"]]}
        source = Source(raw)
        native = source.decode_path(points)
        self.assertEqual(source.bits(native[0]), "100")
        self.assertEqual(source.bits(native[-1]), "111")
        self.assertEqual(len(native), 3)
        changed = Source({**raw, "requires": [["a","b"], ["b","c"]]})
        with self.assertRaisesRegex(ValueError, "Invalid point"):
            changed.decode_path(points)


class LatticeRouteTest(unittest.TestCase):
    def test_derive_events_and_decode_a_native_cover(self):
        from lattice_routes import trace
        import json
        from pathlib import Path

        examples = Path(__file__).resolve().parents[1] / "selection_identities" / "examples"
        square = json.loads((examples / "diamond.json").read_text())
        success = trace(square, "bottom", "top", "b")
        self.assertEqual(success["native_route"], ["bottom", "b", "top"])
        changed = json.loads((examples / "three-atoms.json").read_text())
        failure = trace(changed, "bottom", "top", "b")
        self.assertEqual((failure["from"], failure["completed"]), ("a", ["a", "b"]))

    def test_longer_product_matches_coordinate_distance(self):
        from lattice_routes import trace

        states = list(product(range(3), range(2)))
        labels = [f"({i},{j})" for i,j in states]
        source = {"labels": labels}
        for op, bound in (("meet", min), ("join", max)):
            source[op] = [[states.index((bound(x,u), bound(y,v))) for u,v in states] for x,y in states]
        start, via, goal = (1,0), (0,1), (2,1)
        route = trace(source, labels[states.index(start)], labels[states.index(goal)], labels[states.index(via)])
        self.assertEqual(route["distance"], 4)
        self.assertEqual(len(route["source"]["requires"]), 1)
