from itertools import combinations, permutations
import json
from pathlib import Path
import unittest

from engine import derive, reader


def example(name):
    return json.loads((Path(__file__).parent / "examples" / (name + ".json")).read_text())


class Dictionaries(unittest.TestCase):
    def test_graph_paths_against_native_vertex_walks(self):
        source = example("route")
        source.pop("inspection")
        vertices = source["target"]["vertices"]
        pairs = list(combinations(vertices, 2))
        for mask in range(1 << len(pairs)):
            edges = {p for i, p in enumerate(pairs) if mask & (1 << i)}
            source["target"]["adjacency"] = list(edges)
            expected = set()
            for path in permutations(vertices, 4):
                walk = tuple(tuple(sorted(e)) for e in zip(path, path[1:]))
                if all(e in edges for e in walk):
                    expected.add((walk, path[1:3]))
            result = derive(source)
            actual = {(tuple(tuple(c["translation"][p]) for p in "pqr"),
                       tuple(c["readbacks"]["junctions"]["vertices"])) for c in result["candidates"]}
            self.assertEqual(actual, expected, mask)

    def test_route_changes(self):
        source = example("route")
        result = derive(source)
        self.assertEqual(result["candidate_count"], 10)
        self.assertIn("unresolvable", result["inspection_plan"])
        self.assertEqual(result["query_summaries"][0]["distinct_joint_answers"], 10)
        source["anchors"] = [{"point": "q", "endpoints": ["B", "C"]}]
        self.assertEqual(derive(source)["candidate_count"], 2)
        source["anchors"].append({"point": "p", "endpoints": ["A", "B"]})
        self.assertEqual(derive(source)["candidate_count"], 1)
        source["anchors"] = []
        source["target"]["adjacency"].pop()
        self.assertEqual(derive(source)["candidate_count"], 4)

    def test_fork_and_missing_prerequisite(self):
        source = example("requirements")
        result = derive(source)
        self.assertEqual(result["alignment_count"], 2)
        self.assertEqual({tuple(p) for p in result["joint_answers"][0]["possible_joint_states"]},
                         {("linen", "ink"), ("ink", "linen")})
        self.assertIn("optimal worst-case cost: 1", result["inspection_plan"])
        self.assertIn("Native threshold", reader(result))
        source["anchors"] = [{"record": "left", "state": "linen", "value": True}]
        self.assertEqual(derive(source)["alignment_count"], 1)
        del source["anchors"]
        source["prerequisite"].pop()
        self.assertEqual(derive(source)["alignment_count"], 0)

    def test_oriented_reader(self):
        s = example("requirements")
        raw = s.pop("native_algebra")
        s.update(kind="lattice", lattice=dict(elements=raw["elements"], bottom="bare", top="cured",
                 meet=raw["operations"]["window"], join=raw["operations"]["blend"]))
        self.assertIn("2 admissible dictionaries", reader(derive(s)))



class DisplayedGraphs(unittest.TestCase):
    def test_observed_ranks_and_surviving_aliases(self):
        from displayed_graph import apply_reading

        source = example("concurrence")
        fixtures = Path(__file__).parent / "examples"
        star = apply_reading(source, fixtures / "star.svg")
        triangle = apply_reading(source, fixtures / "triangle.svg")
        self.assertEqual((star["display_reading"]["cycle_rank"], triangle["display_reading"]["cycle_rank"]), (0, 1))
        for result in (star, triangle):
            self.assertEqual((result["before"], result["after"]), (12, 6))
        self.assertEqual({tuple(c["readbacks"]["joint"]["vertices"]) for c in star["survivors"]}, {("s", "s", "s")})
        self.assertEqual({tuple(c["readbacks"]["joint"]["vertices"]) for c in triangle["survivors"]},
                         set(permutations("xyz")))
        source["anchors"] = [{"point": "a", "endpoints": ["x", "y"]}]
        self.assertEqual(apply_reading(source, fixtures / "star.svg")["after"], 0)
        self.assertEqual(apply_reading(source, fixtures / "triangle.svg")["after"], 2)
        source["anchors"].append({"point": "b", "endpoints": ["y", "z"]})
        self.assertEqual(apply_reading(source, fixtures / "triangle.svg")["after"], 1)


if __name__ == "__main__":
    unittest.main()
