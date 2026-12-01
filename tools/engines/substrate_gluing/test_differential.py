"""Seeded cross-implementation replay. Run python3 -I test_differential.py -v."""
from copy import deepcopy
import importlib.util
from itertools import combinations, product
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent
HULL_SEED = 819
PERTURBATION_SEED = 81017


def load_local(name):
    description = importlib.util.spec_from_file_location(name, ROOT / (name + ".py"))
    module = importlib.util.module_from_spec(description)
    description.loader.exec_module(module)
    return module


# The producer is only called through its public entry point. The oracle comes
# from the independently authored test file, which loads the standalone checker.
engine = load_local("engine")
reference = load_local("test_checker")


def nondegenerate(vertices):
    if len(vertices) < 3:
        return True
    a, b, c = vertices
    return (b[0]-a[0])*(c[1]-a[1]) != (b[1]-a[1])*(c[0]-a[0])


def paired_simplexes():
    points = [(0,0), (1,0), (0,1), (1,1), (-1,0), (0,-1)]
    hulls = [v for size in (1,2,3) for v in combinations(points,size) if nondegenerate(v)]
    rng = random.Random(HULL_SEED)
    for paired in rng.sample(list(product(hulls,repeat=2)), 100):
        spec = reference.world()
        spec["interface"] = []
        for side, vertices in zip(spec["components"], paired):
            states = [f"s{i}" for i in range(len(vertices))]
            side.update(states=states, anchors={s:list(pt) for s,pt in zip(states,vertices)},
                        simplex=states, order_edges=[])
        yield spec


def perturbed_atlas(rng, case):
    atlas = {"dimension":2,"charts":["x","y","z"],"edges":[],"faces":[],
             "metric":rng.choice(["affine","euclidean"])}
    cycle = [("x1","x","y"), ("x2","y","z"), ("x3","z","x")]
    for eid, source, target in cycle:
        linear = [[rng.choice([-1,1]), rng.randrange(-3,4)], [0, rng.choice([-1,1])]]
        atlas["edges"].append({"id":eid,"source":source,"target":target,"matrix":linear,
                               "offset":[rng.randrange(-3,4),rng.randrange(-3,4)]})
    if case % 3:
        atlas["faces"] = [[{"edge":eid, "reverse":True} for eid in ("x3","x2","x1")]]
    return atlas


def perturbed_protocols():
    rng = random.Random(PERTURBATION_SEED)
    contracts = ["affine","orientation","similarity","isometry","coordinate_order"]
    programs = ["edge","coincident","coordinate_order","class_equal"]
    for case in range(80):
        spec = reference.world()
        for side in spec["components"]:
            for state in side["states"]:
                side["anchors"][state] = [rng.randrange(-2,3), rng.randrange(-2,3)]
            side["draw_edges"] = [side["states"][:]]
            side["order_edges"] = [rng.choices(side["states"], k=2) for _ in range(rng.randrange(5))]
        if case % 2:
            spec["interface"] = []
        for bridge in spec["bridges"]:
            bridge["contract"] = rng.choice(contracts)
            for transform in bridge["maps"]:
                transform["matrix"] = [[rng.randrange(-2,3), rng.randrange(-2,3)] for _ in range(2)]
        for semantic in ("order","equality"):
            spec["queries"].append({"id":f"{semantic}_{case}","semantic":semantic,
                                    "native":rng.sample(programs,4),
                                    "local":bool(case%3),"external":bool(case%5)})
        if case % 2:
            spec["atlas"] = perturbed_atlas(rng,case)
        puts = [[rng.choice([0,1,2,3,None]) for _ in range(2)] for _ in range(4)]
        spec["lenses"] = [{"id":"l","states":["a","b","c","d"],"views":["a","b"],
                           "get":[0,1,0,1],"put":puts}]
        spec["couplings"] = [{"id":"couple","left":0,"right":0,"pairs":[[i,i] for i in range(4)],
                              "view_pairs":[[0,0],[1,1]],"put":deepcopy(puts)}]
        yield spec


class DifferentialTests(unittest.TestCase):
    def test_reject_empty_top_level_id(self):
        spec = reference.world()
        spec["id"] = ""
        for function in (engine.certificate, reference.checker.analyze):
            with self.subTest(function=function.__module__), self.assertRaises(ValueError):
                function(spec)

    def test_reject_null_component(self):
        spec = reference.world()
        spec["components"][1] = None
        for function in (engine.certificate, reference.checker.analyze):
            with self.subTest(function=function.__module__), self.assertRaises(ValueError):
                function(spec)

    def test_rational_digits_must_be_ascii(self):
        spec = reference.world()
        spec["components"][0]["anchors"]["o"][0] = "١"
        for function in (engine.certificate, reference.checker.analyze):
            with self.subTest(function=function.__module__), self.assertRaises(ValueError):
                function(spec)

    def test_edit_query_requires_coupling_state_and_view(self):
        spec = reference.world()
        cert = reference.envelope(spec)
        base = {"candidate":"opposite", "point":[0,0]}
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.json"
            certificate = Path(folder) / "cert.json"
            source.write_text(json.dumps(spec),encoding="utf-8")
            certificate.write_text(json.dumps(cert),encoding="utf-8")
            for key in ("state","view"):
                requests = json.dumps([{**base,key:0}])
                for program in ("engine.py","checker.py"):
                    with self.subTest(program=program, orphan=key):
                        command = [sys.executable,"-I",ROOT/program,"--query",source,certificate]
                        run = subprocess.run(command,input=requests,capture_output=True,text=True)
                        self.assertEqual(run.returncode,2,run.stdout + run.stderr)

    def test_boolean_indices_in_semantically_equal_view_pairs(self):
        spec = next(perturbed_protocols())
        spec["couplings"][0]["view_pairs"][0] = [False,False]
        with self.assertRaises(ValueError):
            engine.certificate(spec)
        with self.assertRaises(ValueError):
            reference.checker.analyze(spec)

    def test_interface_equivalence_must_be_a_list(self):
        spec = reference.world()
        spec["interface_equivalence"] = {}
        with self.assertRaises(ValueError):
            engine.certificate(spec)
        with self.assertRaises(ValueError):
            reference.checker.analyze(spec)

    def test_repeated_json_property_in_both_isolated_cli_parsers(self):
        spec = reference.world()
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.json"
            cert = Path(folder) / "cert.json"
            # Duplicate a key with the same value. Last-value-wins parsing would
            # yield the exact certified declaration and allow the checker to exit 0.
            source.write_text('{"schema":"q81-1",' + json.dumps(spec)[1:], encoding="utf-8")
            cert.write_text(json.dumps(reference.envelope(spec)), encoding="utf-8")
            for args in ([ROOT/"engine.py",source,"--out",Path(folder)/"producer.json"],
                         [ROOT/"checker.py",source,cert]):
                with self.subTest(program=args[0].name):
                    run = subprocess.run([sys.executable,"-I",*args], capture_output=True, text=True)
                    self.assertEqual(run.returncode,2,run.stdout + run.stderr)


def certificate_test(spec):
    def run_test(self):
        produced = engine.certificate(spec)
        # verify uses JSON type-sensitive equality, including fields in negative
        # reports and the exact digest of this individual seeded declaration.
        self.assertTrue(reference.checker.verify(spec,produced))
    return run_test


# Give each seeded declaration an individual unittest identity for selective reruns.
for family, cases in (("hull_819",paired_simplexes()), ("protocol_81017",perturbed_protocols())):
    for i, spec in enumerate(cases):
        setattr(DifferentialTests, f"test_{family}_{i:03d}", certificate_test(spec))


if __name__ == "__main__":
    unittest.main()
