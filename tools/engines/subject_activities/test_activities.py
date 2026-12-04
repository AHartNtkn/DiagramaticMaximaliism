import itertools
import json
from pathlib import Path
import unittest

from activities import analyze
from checks import audit


HERE = Path(__file__).parent
GRAPH = json.loads((HERE / "examples/two-circuits.json").read_text())


def all_subsets(items):
    return [frozenset(x) for n in range(len(items) + 1) for x in itertools.combinations(items, n)]


def minimal(collection):
    return {s for s in collection if not any(t < s for t in collection)}


def graph_requirements(graph):
    # Independently interpret an edge as agreement of two vertex colours.
    edges = graph["edges"]
    vertices = graph["vertices"]
    models = []
    for values in itertools.product((0, 1), repeat=len(vertices)):
        colours = dict(zip(vertices, values))
        models.append({e["id"] for e in edges if colours[e["u"]] == colours[e["v"]]})
    items = {e["id"] for e in edges}
    requirements = {}
    for target in items:
        others = items - {target}
        subsets = all_subsets(others)
        failures = [m for m in models if target not in m]
        positive = minimal([s for s in subsets if all(not s <= m for m in failures)])
        negative = minimal([d for d in subsets if any((others - d) <= m for m in failures)])
        requirements[target] = positive, negative
    return requirements


class ActivitiesTests(unittest.TestCase):
    def test_independent_colour_semantics_and_physical_selections(self):
        for graph, budget, count in [(GRAPH, 1, 9), (GRAPH, 2, 1), (dict(GRAPH, edges=GRAPH["edges"][:-1]), 1, 3)]:
            with self.subTest(budget=budget, edges=len(graph["edges"])):
                report = analyze(graph, budget)
                audit(graph, report, budget)
                expected = graph_requirements(graph)
                for family in report["families"]:
                    target = family["target"]
                    for side, key in enumerate(("supports", "blockers")):
                        self.assertEqual({frozenset(c["elements"]) for c in family[key]}, expected[target][side])
                promises = {f"{kind}:{target}": reqs for target, sides in expected.items()
                            for kind, reqs in zip(("W", "B"), sides) if reqs and frozenset() not in reqs}
                profiles = set()
                for order in itertools.permutations(expected):
                    spans = [frozenset(order[i:j]) for i in range(len(order)) for j in range(i+1,len(order)+1)]
                    selectable = set(spans)
                    if budget == 2:
                        selectable.update(left | right for left in spans for right in spans)
                    profiles.add(frozenset(label for label, reqs in promises.items() if reqs <= selectable))
                expected_maximal = {s for s in profiles if not any(s < t for t in profiles)}
                observed = {frozenset(p["capabilities"]) for p in report["display"]["maximal_profiles"]}
                self.assertEqual(observed, expected_maximal)
                self.assertEqual(len(observed), count)
                if graph is GRAPH and budget == 1:
                    self.assertEqual(report["display"]["minimal_infeasible_bundles"],
                                     [["W:alder","W:beech","W:cedar"], ["W:elm","W:fir","W:gum"]])

    def test_changing_field_changes_tasks(self):
        vectors = [{"id":"u","coords":[1,1]}, {"id":"v","coords":[1,-1]}]
        for field, active in [(2,4),(3,0),(0,0)]:
            source = {"type":"vectors","p":field,"vectors":vectors}
            result = analyze(source)
            audit(source, result, 1)
            self.assertEqual(len(result["active_capabilities"]),active)
        source = {"type":"vectors","vectors":[{"id":"half","coords":["1/2"]},{"id":"one","coords":[1]}]}
        result = analyze(source)
        audit(source, result, 1)
        self.assertEqual(result["families"][0]["supports"][0]["witness"]["coefficients"], {"one":"1/2"})

    def test_vacuous_entailment_has_explicit_readback(self):
        source = {"type":"truth","atoms":["p","r"],"valuations":[[0,0],[0,1]]}
        result = analyze(source)
        audit(source, result, 1)
        support = result["families"][1]["supports"][0]
        self.assertEqual(support["elements"], ["p"])
        self.assertTrue(support["witness"]["vacuous"])


if __name__ == "__main__":
    unittest.main()
