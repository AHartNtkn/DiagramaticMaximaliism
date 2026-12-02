"""Behavioral tests for exact group-action and projective synthesis."""
import copy
import importlib.util
import itertools
import random
import unittest


def group_spec(permutations, extra_bits=0):
    base = list(permutations)
    m = len(base[0])
    vals = [(p, b) for p in base for b in range(1 << extra_bits)]
    index = {x: i for i, x in enumerate(vals)}
    identity = index[(tuple(range(m)), 0)]
    mul = [index[(tuple(p[q[j]] for j in range(m)), b ^ c)]
           for p, b in vals for q, c in vals]
    inv = []
    for p, b in vals:
        q = [0] * m
        for i, x in enumerate(p):
            q[x] = i
        inv.append(index[(tuple(q), b)])
    op = lambda s, *xs: ["op", s, *xs]
    x, y, z = (["v", i] for i in range(3))
    e = op("a0")
    equations = [
        {"variables": 3, "left": op("a2", op("a2", x, y), z),
         "right": op("a2", x, op("a2", y, z))},
        {"variables": 1, "left": op("a2", e, x), "right": x},
        {"variables": 1, "left": op("a2", op("a1", x), x), "right": e},
    ]
    return {"schema": "q105.spec/1", "elements": ["g_%d" % i for i in range(len(vals))],
            "operations": [{"symbol": "a2", "arity": 2, "table": mul},
                           {"symbol": "a1", "arity": 1, "table": inv},
                           {"symbol": "a0", "arity": 0, "table": [identity]}],
            "relations": [], "equations": equations}


def plane_spec(p):
    points = [(1, a, b) for a in range(p) for b in range(p)]
    points += [(0, 1, a) for a in range(p)] + [(0, 0, 1)]
    def det(a, b, c):
        return (a[0] * (b[1]*c[2]-b[2]*c[1])
                - a[1] * (b[0]*c[2]-b[2]*c[0])
                + a[2] * (b[0]*c[1]-b[1]*c[0]))
    return {"schema": "q105.spec/1", "elements": ["p_%d" % i for i in range(len(points))],
            "operations": [], "relations": [{"symbol": "r7", "arity": 3,
                "table": [int(det(a, b, c) % p == 0) for a in points for b in points for c in points]}],
            "equations": []}


def relabel(spec, seed):
    rng = random.Random(seed)
    n = len(spec["elements"])
    order = list(range(n))
    rng.shuffle(order)
    inverse = {old: new for new, old in enumerate(order)}
    result = copy.deepcopy(spec)
    result["elements"] = ["opaque_%08x" % rng.getrandbits(32) for _ in order]
    symbols = {v["symbol"]: "s_%08x" % rng.getrandbits(32)
               for key in ("operations", "relations") for v in spec[key]}
    for key in ("operations", "relations"):
        for old, new in zip(spec[key], result[key]):
            new["symbol"] = symbols[old["symbol"]]
            values = []
            for args in itertools.product(range(n), repeat=old["arity"]):
                address = 0
                for a in args:
                    address = address*n + order[a]
                v = old["table"][address]
                values.append(inverse[v] if key == "operations" else v)
            new["table"] = values
        rng.shuffle(result[key])
    def term(t):
        return t[:] if t[0] == "v" else ["op", symbols[t[1]], *[term(x) for x in t[2:]]]
    for eq in result["equations"]:
        eq["left"], eq["right"] = term(eq["left"]), term(eq["right"])
    return result


class GeometryTests(unittest.TestCase):
    def test_finite_group_fallback_enforces_constant_free_policy(self):
        import probes
        groups, verify_groups, _, _ = self.modules()
        spec = probes.symmetric(4)
        spec['operations'].append({'symbol': 'constant_parameter', 'arity': 0, 'table': [1]})
        report = groups.discover(spec)
        candidate = next(c for c in report['candidates'] if c['family'] == 'permutation')
        word = ['op', 'm', ['op', 'constant_parameter'], ['v', 0]]
        power = word
        for _ in range(11):
            power = ['op', 'm', power, word]
        spec['equations'].append({'variables': 1, 'left': power, 'right': ['op', 'u']})
        candidate['absorbed'] = list(range(len(spec['equations'])))
        candidate['proof']['laws'].append({'method': 'finite_symmetric_group', 'assignment_count': 24})
        report['candidates'] = [candidate]
        with self.assertRaises(ValueError):
            verify_groups.verify(spec, report)

    def modules(self):
        for name in ("groups", "verify_groups", "projective", "verify_projective"):
            self.assertIsNotNone(importlib.util.find_spec(name), name + " must be implemented")
        import groups, verify_groups, projective, verify_projective
        return groups, verify_groups, projective, verify_projective

    def test_symmetric_four_discovers_four_strands_and_exact_verifies(self):
        groups, vg, _, _ = self.modules()
        spec = group_spec(itertools.permutations(range(4)))
        report = groups.discover(spec)
        degree = [c["dimension"] for c in report["candidates"] if c["family"] == "permutation"]
        self.assertIn(4, degree)
        self.assertTrue(vg.verify(spec, report))

    def test_product_finds_disjoint_actions_and_reduced_blocks(self):
        groups, vg, _, _ = self.modules()
        spec = group_spec(itertools.permutations(range(3)), extra_bits=2)
        report = groups.discover(spec)
        dims = {(c["family"], c["dimension"]) for c in report["candidates"]}
        self.assertIn(("permutation", 7), dims)
        self.assertIn(("orthogonal", 6), dims)
        self.assertTrue(vg.verify(spec, report))

    def test_product_action_profiles_are_reindexing_invariant(self):
        groups, vg, _, _ = self.modules()
        spec = group_spec(itertools.permutations(range(3)), extra_bits=2)
        profiles = []
        for seed in range(8):
            renamed = relabel(spec, seed)
            report = groups.discover(renamed)
            profiles.append(sorted((c["family"], c["dimension"], tuple(sorted(c["proof"]["degrees"])))
                                   for c in report["candidates"]))
            self.assertTrue(vg.verify(renamed, report))
        self.assertTrue(all(profile == profiles[0] for profile in profiles))

    def test_cyclic_prime_power_permutation_obstruction(self):
        groups, vg, _, _ = self.modules()
        rotations = [tuple((i+k) % 8 for i in range(8)) for k in range(8)]
        spec = group_spec(rotations)
        report = groups.discover(spec)
        self.assertTrue(any(o["kind"] == "prime_power_order_bound" for o in report["obstructions"]))
        self.assertTrue(vg.verify(spec, report))

    def test_group_summary_has_only_verified_invariants(self):
        groups, vg, _, _ = self.modules()
        spec = group_spec(itertools.permutations(range(4)))
        report = groups.discover(spec)
        self.assertNotIn("candidate_subgroup_count", report["summary"])
        self.assertNotIn("cyclic_subgroup_count", report["summary"])
        report["summary"]["candidate_subgroup_count"] = 123456789
        with self.assertRaises(ValueError):
            vg.verify(spec, report)

    def test_projective_summary_checks_repeated_point_collinearity(self):
        _, _, projective, vp = self.modules()
        spec = plane_spec(3)
        report = projective.discover(spec)
        report["candidates"] = []
        spec["relations"][0]["table"][0] = 0
        with self.assertRaises(ValueError):
            vp.verify(spec, report)

    def test_projective_planes_and_characteristic_certificates(self):
        _, _, projective, vp = self.modules()
        for p in (2, 3, 5, 7):
            spec = plane_spec(p)
            report = projective.discover(spec)
            self.assertEqual([3], [c["dimension"] for c in report["candidates"]])
            self.assertEqual(p, report["candidates"][0]["domain"]["characteristic"])
            self.assertTrue(any(o.get("characteristic") == p for o in report["obstructions"]))
            self.assertTrue(vp.verify(spec, report))

    def test_random_reindexing_preserves_group_and_plane_dimensions(self):
        groups, vg, projective, vp = self.modules()
        group = group_spec(itertools.permutations(range(4)))
        plane = plane_spec(3)
        for seed in range(4):
            a, b = relabel(group, seed), relabel(plane, seed)
            ga, pb = groups.discover(a), projective.discover(b)
            self.assertIn(("permutation", 4), {(c["family"], c["dimension"]) for c in ga["candidates"]})
            self.assertEqual(3, pb["candidates"][0]["domain"]["characteristic"])
            self.assertTrue(vg.verify(a, ga))
            self.assertTrue(vp.verify(b, pb))

    def test_verifiers_reject_incorrect_mathematical_data(self):
        groups, vg, projective, vp = self.modules()
        s = group_spec(itertools.permutations(range(4)))
        r = groups.discover(s)
        damaged = copy.deepcopy(r)
        damaged["candidates"][0]["coordinates"][0] = damaged["candidates"][0]["coordinates"][1][:]
        with self.assertRaises(ValueError):
            vg.verify(s, damaged)
        s = plane_spec(3)
        r = projective.discover(s)
        damaged = copy.deepcopy(r)
        damaged["obstructions"][0]["determinant"] = 2
        with self.assertRaises(ValueError):
            vp.verify(s, damaged)
        s = plane_spec(5)
        r = projective.discover(s)
        damaged = copy.deepcopy(r)
        damaged["obstructions"][0]["difference_gcd"] = 3
        with self.assertRaises(ValueError):
            vp.verify(s, damaged)

    def test_extra_relation_never_silently_disappears(self):
        groups, _, projective, _ = self.modules()
        s = group_spec(itertools.permutations(range(4)))
        n = len(s["elements"])
        s["relations"] = [{"symbol": "c", "arity": 1, "table": [1] + [0]*(n-1)}]
        self.assertEqual([], groups.discover(s)["candidates"])
        s = plane_spec(3)
        n = len(s["elements"])
        s["relations"].append({"symbol": "c", "arity": 1, "table": [1] + [0]*(n-1)})
        self.assertEqual([], projective.discover(s)["candidates"])

    def test_law_absorption_checks_full_native_domain(self):
        groups, vg, _, _ = self.modules()
        spec = group_spec(itertools.permutations(range(4)))
        x = ["v", 0]
        power = ["op", "a0"]
        for _ in range(12):
            power = ["op", "a2", power, x]
        spec["equations"].append({"variables": 1, "left": power,
                                  "right": ["op", "a0"]})
        report = groups.discover(spec)
        self.assertTrue(report["candidates"])
        self.assertTrue(all(c["family"] == "permutation" for c in report["candidates"]))
        self.assertTrue(vg.verify(spec, report))
        wrong = copy.deepcopy(report)
        wrong["candidates"][0]["proof"]["laws"][-1] = {"method": "group_word", "normal_form": []}
        with self.assertRaises(ValueError):
            vg.verify(spec, wrong)

    def test_projective_projection_constants_and_equations(self):
        _, _, projective, vp = self.modules()
        spec = plane_spec(3)
        n = len(spec["elements"])
        spec["operations"] = [
            {"symbol": "pick", "arity": 2, "table": [b for a in range(n) for b in range(n)]},
            {"symbol": "fixed", "arity": 0, "table": [4]},
        ]
        spec["equations"] = [{"variables": 1,
            "left": ["op", "pick", ["v", 0], ["op", "fixed"]],
            "right": ["op", "fixed"]}]
        report = projective.discover(spec)
        self.assertEqual(1, len(report["candidates"]))
        self.assertTrue(vp.verify(spec, report))

    def test_no_float_scalars_are_emitted(self):
        groups, _, projective, _ = self.modules()
        reports = [groups.discover(group_spec(itertools.permutations(range(3)), 2)),
                   projective.discover(plane_spec(3))]
        def walk(value):
            self.assertNotIsInstance(value, float)
            if isinstance(value, dict):
                for v in value.values():
                    walk(v)
            elif isinstance(value, list):
                for v in value:
                    walk(v)
        for report in reports:
            walk(report)


if __name__ == "__main__":
    unittest.main()
