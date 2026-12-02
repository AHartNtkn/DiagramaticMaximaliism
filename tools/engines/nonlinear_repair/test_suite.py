"""Mathematical integration tests for the sample inputs. Run python -m unittest discover -s q109."""
from copy import deepcopy
from fractions import Fraction as F
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

if __package__:
    from . import checker, engine
else:
    import checker
    import engine


HERE = Path(__file__).resolve().parent


def probe(number):
    path, = (HERE / "probes").glob(f"{number:02d}_*.json")
    return json.loads(path.read_text())


def by_rule(result, name):
    return [c for c in result["certificates"] if c["rule"] == name]


def one(result, name):
    cert, = by_rule(result, name)
    return cert


def qvector(xs):
    return tuple(map(F, xs))


def plain_data_without_floats(tree):
    if type(tree) is float:
        return False
    if isinstance(tree, dict):
        tree = tree.values()
    elif not isinstance(tree, list):
        return True
    return all(plain_data_without_floats(v) for v in tree)


def pair_sign(a, b, r):
    """Sign of a + b sqrt(r), with rational a,b and r >= 0."""
    def sign(x):
        return (x > 0) - (x < 0)

    if not r or not b:
        return sign(a)
    if not a or sign(a) == sign(b):
        return sign(b)
    return sign(a) * sign(a*a - b*b*r)


def squared_radius(point):
    base = qvector(point["base"])
    direction = qvector(point["direction"])
    r = F(point["radicand"])
    a = sum(v*v + r*w*w for v, w in zip(base, direction))
    b = 2 * sum(v*w for v, w in zip(base, direction))
    return a, b, r


def reorder(spec, perm, names):
    """Re-express the input under the given coordinate permutation, preserving all predicates."""
    result = deepcopy(spec)
    result["variables"] = names

    def rewrite(poly):
        return [[c, [exp[i] for i in perm]] for c, exp in reversed(poly)]

    for key in ["legal", "ambient"]:
        for kind in ["eq", "ge"]:
            result[key][kind] = [rewrite(poly) for poly in reversed(spec[key][kind])]
    for key in ["view", "sign_coordinate"]:
        if key in result:
            result[key] = rewrite(spec[key])
    if "chart" in result:
        for key in ["half_widths", "steps", "weights"]:
            result["chart"][key] = [spec["chart"][key][i] for i in perm]
        result["chart"]["points"] = [[p[i] for i in perm] for p in spec["chart"]["points"]]
    return result


class RepairProbeTests(unittest.TestCase):
    def run_spec(self, spec):
        result = engine.solve(spec)
        verdict = checker.check(spec, result)
        self.assertTrue(verdict["ok"], verdict["errors"])
        self.assertEqual(verdict["errors"], [])
        self.assertTrue(plain_data_without_floats(result))
        self.assertEqual(result["pareto_scope"], "policy_catalogue")
        self.assertEqual(set(result["decisions"]), set(spec["requests"]))
        return result

    def test_all_probe_statuses_and_frontiers(self):
        for path in sorted((HERE / "probes").glob("*.json")):
            with self.subTest(probe=path.name):
                spec = json.loads(path.read_text())
                result = self.run_spec(spec)
                expected_status = "INCONCLUSIVE" if path.name.startswith("11_") else "CERTIFIED"
                self.assertEqual(result["status"], expected_status)
                plans = {p["id"]: qvector(p["cost"]) for p in result["plans"]}
                frontier = {a for a, ca in plans.items() if not any(
                    cb != ca and all(y <= x for x, y in zip(ca, cb)) for cb in plans.values())}
                self.assertEqual(set(result["frontier"]), frontier)

    def test_disk_minimum_cut_reach_and_pl(self):
        result = self.run_spec(probe(1))
        self.assertEqual(one(result, "topological_no_retraction")["homology_degree"], 1)
        radial = one(result, "radial_repair")
        self.assertEqual((radial["cut_dimension"], radial["cut_cardinality"]), (0, 1))
        self.assertEqual(F(radial["reach_lower_squared"]), 1)
        margin = F(radial["safe_margin"])
        self.assertTrue(0 < 4*margin*margin < 1)
        self.assertTrue(one(result, "pl_no_retraction"))
        self.assertIn(one(result, "candidate_retraction_failure")["failure"],
                      ["image_not_legal", "legal_not_fixed"])
        self.assertEqual({p["strategy"] for p in result["plans"]}, {"radial_plain"})

    def test_fold_separates_two_kinds_of_repair(self):
        result = self.run_spec(probe(2))
        self.assertEqual(qvector(one(result, "quadratic_discriminant")["discriminant"]),
                         (4, 0, -4))
        self.assertTrue(one(result, "sign_enrichment_no_retraction"))
        fibre = one(result, "fibre_no_commuting_retraction")
        self.assertTrue(F(1, 4) < F(fibre["qmin"]) < 1)
        self.assertEqual(F(fibre["qmin"]), F(fibre["t"])**2)
        pair = one(result, "radial_fibre_failure")
        p, q = qvector(pair["first"]), qvector(pair["second"])
        self.assertEqual(p[0], q[0])
        self.assertNotEqual(p[0], 0)
        self.assertNotEqual(sum(v*v for v in p), sum(v*v for v in q))
        self.assertTrue(one(result, "coarsest_enrichment"))
        repair = one(result, "fibre_repair")
        self.assertEqual((repair["cut_dimension"], F(repair["safe_margin"])), (1, 0))
        frontier = {p["strategy"]: qvector(p["cost"]) for p in result["plans"]
                    if p["id"] in result["frontier"]}
        self.assertEqual(frontier, {"radial_enriched": (-1, 1, 0, 0, 0, 0),
                                    "fibre": (1, 0, 1, 0, 0, 0)})

    def test_curved_cue_separation_and_leak(self):
        spec = probe(3)
        result = self.run_spec(spec)
        self.assertEqual(F(one(result, "nested_target")["tau"]), F(1, 4))
        self.assertTrue(one(result, "affine_cue_impossible"))
        self.assertEqual(one(result, "cue_repair")["degree"], 2)
        point = one(result, "cue_leak")["point"]
        a, b, r = squared_radius(point)
        self.assertLessEqual(pair_sign(a-1, b, r), 0)
        self.assertGreater(pair_sign(a-F(1, 4), b, r), 0)
        self.assertGreaterEqual(pair_sign(F(point["base"][0])+F(1, 4),
                                          F(point["direction"][0]), r), 0)
        spec["cue"]["degree_limit"] = 1
        result = self.run_spec(spec)
        self.assertEqual(result["decisions"]["cue"]["status"], "OBSTRUCTED")
        self.assertFalse(by_rule(result, "cue_repair"))
        self.assertFalse(result["plans"])

    def test_anisotropic_optimal_chart_and_grid_endpoints(self):
        result = self.run_spec(probe(4))
        bound = one(result, "chart_bound")
        self.assertEqual(qvector(bound["support_squared"]), (F(1, 64), F(1, 4)))
        self.assertEqual(F(bound["supremum_squared"]), 1)
        self.assertIs(bound["attained"], True)
        self.assertTrue(any(qvector(c["scales"]) == (1, 1) and c["cell"] == [4, 4]
                            for c in by_rule(result, "grid_collision")))
        optimal, = [c for c in by_rule(result, "diagonal_chart") if c["optimal"]]
        self.assertEqual(qvector(optimal["scales"]), (8, 2))
        self.assertEqual(optimal["cells"], [[7, 4], [7, 5], [0, 4]])

    def test_translated_off_diagonal_three_dimensional_chart(self):
        result = self.run_spec(probe(5))
        geom = one(result, "quadratic_band")
        self.assertEqual(qvector(geom["center"]), (F(1, 2), -1, F(1, 3)))
        self.assertEqual(F(geom["matrix"][0][1]), F(-4, 3))
        self.assertEqual(one(result, "topological_no_retraction")["homology_degree"], 2)
        self.assertEqual(qvector(one(result, "chart_bound")["support_squared"]),
                         (F(1, 4), 1, F(1, 9)))
        optimal, = [c for c in by_rule(result, "diagonal_chart") if c["optimal"]]
        self.assertEqual(qvector(optimal["scales"]), (2, 1, 3))
        self.assertEqual(optimal["cells"], [[3, 3, 2], [0, 1, 2], [2, 2, 3]])

    def test_whole_wall_collision_despite_feasible_finite_task(self):
        result = self.run_spec(probe(6))
        self.assertTrue(by_rule(result, "diagonal_chart"))
        self.assertTrue(one(result, "curved_wall_grid_obstruction"))
        wall = one(result, "wall_collision")
        for key, side in [("inside", -1), ("outside", 1)]:
            a, b, r = squared_radius(wall[key])
            self.assertEqual(pair_sign(a-1, b, r), side)
            self.assertGreaterEqual(pair_sign(a-F(1, 4), b, r), 0)
            self.assertLessEqual(pair_sign(a-4, b, r), 0)
        self.assertTrue(one(result, "pl_no_retraction"))
        self.assertFalse(result["plans"])

    def test_irrational_supremum_strict_rational_approximation(self):
        spec = probe(7)
        result = self.run_spec(spec)
        bound = one(result, "chart_bound")
        self.assertEqual(F(bound["supremum_squared"]), 2)
        self.assertIs(bound["attained"], False)
        candidates = by_rule(result, "diagonal_chart")
        identity, = [c for c in candidates if c["purpose"] == "identity"]
        optimized = [c for c in candidates if c["purpose"] == "optimized"]
        self.assertEqual(qvector(identity["scales"]), (1, 1))
        self.assertEqual(F(identity["margin"]), 1)
        self.assertTrue(optimized)
        for c in optimized:
            margin = F(c["margin"])
            eps = F(spec["chart"]["epsilon"])
            self.assertGreater(margin, 1)
            self.assertLess(margin*margin, 2)
            self.assertGreater((margin + eps)**2, 2)
            self.assertFalse(c["optimal"])
        frontier_charts = {p["chart"] for p in result["plans"] if p["id"] in result["frontier"]}
        self.assertEqual(frontier_charts, {c["id"] for c in candidates})

    def test_policy_and_packing_obstructions(self):
        pack = self.run_spec(probe(8))
        obstruction = one(pack, "grid_packing_obstruction")
        self.assertEqual(obstruction["cell_counts"], [2, 2])
        self.assertEqual(obstruction["distinct_labels"], 5)
        self.assertFalse(pack["frontier"])
        disk = self.run_spec(probe(9))
        self.assertTrue(one(disk, "topological_no_retraction"))
        self.assertFalse(disk["plans"])
        self.assertEqual(disk["decisions"]["retraction"]["status"], "OBSTRUCTED")

    def test_exterior_band_allows_continuous_unenriched_view(self):
        result = self.run_spec(probe(10))
        repair = one(result, "fibre_repair")
        self.assertEqual(repair["cut_dimension"], -1)
        self.assertGreater(F(repair["safe_margin"]), 0)
        self.assertFalse(by_rule(result, "fibre_no_commuting_retraction"))
        self.assertEqual({p["strategy"] for p in result["plans"]}, {"fibre"})

    def test_unrecognized_cubic_and_independent_nonquadratic_fold(self):
        cubic = self.run_spec(probe(11))
        self.assertEqual(cubic["decisions"]["retraction"]["status"], "INCONCLUSIVE")
        self.assertFalse(cubic["plans"])
        folded = self.run_spec(probe(12))
        disc = one(folded, "quadratic_discriminant")
        self.assertEqual(qvector(disc["discriminant"]), (0, 4, 0, 0, -4))
        self.assertEqual(qvector(disc["resultant"]), (0, -4, 0, 0, 4))
        self.assertEqual(disc["derivative_signs"], [1, -1])
        intervals = [qvector(interval) for interval in disc["intervals"]]
        self.assertEqual(len(intervals), 2)
        self.assertTrue(all(lo < r < hi for (lo, hi), r in zip(intervals, [0, 1])))
        self.assertFalse(by_rule(folded, "fibre_no_commuting_retraction"))

    def test_coordinate_permutation_renaming_and_raw_term_order(self):
        original = probe(5)
        order = [2, 0, 1]
        transformed = reorder(original, order, ["time", "heading", "flux"])
        # The extra monomials change the input syntax but sum to zero.
        transformed["legal"]["eq"][0].extend([[7, [0, 3, 0]], [-7, [0, 3, 0]]])
        first, second = self.run_spec(original), self.run_spec(transformed)
        orig_geom, new_geom = one(first, "quadratic_band"), one(second, "quadratic_band")
        self.assertEqual(new_geom["center"], [orig_geom["center"][i] for i in order])
        self.assertEqual(new_geom["matrix"], [[orig_geom["matrix"][i][j] for j in order] for i in order])
        self.assertEqual(one(first, "chart_bound")["supremum_squared"],
                         one(second, "chart_bound")["supremum_squared"])
        self.assertEqual(sorted(p["cost"] for p in first["plans"]),
                         sorted(p["cost"] for p in second["plans"]))
        view = self.run_spec(reorder(probe(2), [1, 0], ["temperature", "weight"]))
        self.assertEqual(one(view, "coordinate_view")["coordinate"], 1)
        self.assertTrue(one(view, "sign_enrichment_no_retraction"))

    def test_affine_view_units_do_not_change_fibre_obstruction(self):
        spec = probe(2)
        spec["view"] = [[-3, [1, 0]], ["2/5", [0, 0]]]
        result = self.run_spec(spec)
        view = one(result, "coordinate_view")
        self.assertEqual((view["coordinate"], F(view["scale"]), F(view["offset"])),
                         (0, -3, F(2, 5)))
        self.assertTrue(one(result, "fibre_no_commuting_retraction"))
        self.assertEqual({p["strategy"] for p in result["plans"]}, {"fibre", "radial_enriched"})

    def test_fold_exhausted_subdivision_budget_is_inconclusive(self):
        spec = probe(12)
        spec["policy"] = {"budget": 1}
        result = self.run_spec(spec)
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(result["decisions"]["fold"]["status"], "INCONCLUSIVE")

    def test_wall_obstruction_independent_of_optional_chart_budget(self):
        spec = probe(7)
        spec["requests"] = ["wall"]
        spec["ambient"]["ge"][1][0][0] = "4"
        spec["policy"] = {"budget": 1}
        result = self.run_spec(spec)
        self.assertEqual(result["decisions"]["wall"]["status"], "OBSTRUCTED")
        self.assertTrue(one(result, "curved_wall_grid_obstruction"))

    def test_large_exact_rational_certificate_serialization(self):
        spec = probe(1)
        spec["requests"] = ["retraction"]
        huge = "1" + "0"*2200
        for constraints in (spec["legal"]["eq"], spec["ambient"]["ge"]):
            for polynomial in constraints:
                for term in polynomial:
                    if term[1] == [0, 2]:
                        term[0] = huge if F(term[0]) > 0 else "-" + huge
        result = self.run_spec(spec)
        cert = one(result, "radial_repair")
        self.assertEqual(cert["reach_lower_squared"], "1/1" + "0"*4400)

    def test_level_chart_needs_no_ambient_retraction_domain(self):
        spec = probe(7)
        del spec["ambient"]
        result = self.run_spec(spec)
        self.assertEqual(result["status"], "CERTIFIED")
        self.assertTrue(one(result, "quadratic_level"))

    def test_already_exact_cue_is_preserved_when_changes_forbidden(self):
        spec = probe(3)
        spec["cue"]["candidate"] = deepcopy(spec["cue"]["target"])
        spec["policy"] = {"allow_cue": False}
        result = self.run_spec(spec)
        self.assertEqual(result["decisions"]["cue"]["status"], "CERTIFIED")
        self.assertIs(one(result, "cue_repair")["changed"], False)

    def test_rational_unattained_joint_grid_supremum(self):
        spec = probe(13)
        result = self.run_spec(spec)
        bound = one(result, "grid_chart_optimum")
        self.assertEqual(F(bound["supremum_squared"]), F(50, 49)**2)
        self.assertIs(bound["attained"], False)
        optimized, = [c for c in by_rule(result, "diagonal_chart") if c["purpose"] == "optimized"]
        self.assertLess(F(optimized["margin"]), F(50, 49))
        self.assertGreater(F(optimized["margin"])+F(optimized["epsilon"]), F(50, 49))

    def test_grid_infeasible_without_a_packing_obstruction(self):
        spec = probe(13)
        spec["chart"]["points"] = [[0, 0], [0, 0]]
        result = self.run_spec(spec)
        self.assertEqual(result["decisions"]["chart"]["status"], "OBSTRUCTED")
        self.assertIs(one(result, "grid_chart_optimum")["feasible"], False)
        self.assertFalse(by_rule(result, "grid_packing_obstruction"))

    def test_fixed_chart_cannot_fit_legal_level(self):
        spec = probe(7)
        spec["chart"]["half_widths"] = ["1/2", 1]
        spec["policy"] = {"allow_chart": False}
        result = self.run_spec(spec)
        self.assertEqual(result["decisions"]["chart"]["status"], "OBSTRUCTED")
        cert = one(result, "fixed_chart_viewport_obstruction")
        self.assertEqual((cert["source"], cert["axis"], F(cert["value_squared"])),
                         ("legal_support", 0, F(1, 2)))

    def test_cli_large_integer_grid_cell(self):
        spec = probe(7)
        spec["chart"]["steps"][0] = "1/1" + "0"*4310
        spec["chart"]["points"] = [[0, 0]]
        spec["chart"]["labels"] = [0]
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)/"source.json"
            output = Path(directory)/"output.json"
            source.write_text(json.dumps(spec))
            run = subprocess.run([sys.executable, str(HERE/"engine.py"), str(source), "-o", str(output)],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            result = json.loads(output.read_text(), parse_int=lambda s: int(Decimal(s)))
            for cert in by_rule(result, "diagonal_chart"):
                self.assertEqual(cert["cells"][0][0], 10**4310)
            checked = subprocess.run([sys.executable, str(HERE/"checker.py"), str(source), str(output)],
                                     capture_output=True, text=True)
            self.assertEqual(checked.returncode, 0, checked.stderr)
            self.assertTrue(json.loads(checked.stdout)["ok"])
        self.assertFalse(by_rule(result, "quadratic_discriminant"))

    def test_single_level_pl_guard_and_empty_cue(self):
        spec = probe(1)
        spec["requests"] = ["pl"]
        spec["ambient"]["ge"][0] = spec["legal"]["eq"][0]
        result = self.run_spec(spec)
        self.assertFalse(by_rule(result, "pl_no_retraction"))
        spec = probe(3)
        spec["cue"]["candidate"] = [[-2, [0, 0]], [1, [1, 0]]]
        result = self.run_spec(spec)
        empty = one(result, "cue_empty")
        self.assertEqual(F(empty["constant"]), -2)
        self.assertEqual(F(empty["support_squared"]), 1)
        self.assertFalse(by_rule(result, "cue_leak"))

    def test_repair_maps_on_a_translated_tilted_ellipse(self):
        # Q(u,v)=u²+(u+v)² in displacements (u,v) from the given center.
        center = (2, -1)
        B = ((2, 1), (1, 1))

        def quadratic_level(image):
            u, v = [x-c for x, c in zip(qvector(image["base"]), center)]
            du, dv = qvector(image["direction"])
            r = F(image["radicand"])
            constant = u*u + (u+v)**2 + r*(du*du + (du+dv)**2)
            linear = 2*(u*du + (u+v)*(du+dv))
            self.assertEqual(pair_sign(constant-1, linear, r), 0)

        def coordinate_equals(image, i, expected):
            self.assertEqual(pair_sign(F(image["base"][i])-expected,
                                       F(image["direction"][i]), F(image["radicand"])), 0)

        # Interior fibres have two legal points. Extremal fibres each have one.
        legal = [(F(13, 5), F(-4, 5)), (F(13, 5), F(-12, 5)), (3, -2), (1, 0)]
        for point in legal:
            for image in (engine.radial_point(center, B, point),
                          engine.fibre_point(center, B, 0, point)):
                quadratic_level(image)
                for i in range(2):
                    coordinate_equals(image, i, point[i])

        for point in [(F(5, 2), -1), (F(3, 2), 0), (F(7, 2), -2), (F(1, 2), 1),
                      (3, -1), (1, -1)]:
            quadratic_level(engine.radial_point(center, B, point))
            fibre = engine.fibre_point(center, B, 0, point)
            quadratic_level(fibre)
            coordinate_equals(fibre, 0, max(1, min(3, point[0])))
            if point[0] >= 3:
                coordinate_equals(fibre, 1, -2)
            if point[0] <= 1:
                coordinate_equals(fibre, 1, 0)

        with self.assertRaises(ValueError):
            engine.radial_point(center, B, center)
        for removed in [center, (F(11, 4), F(-7, 4))]:
            with self.assertRaises(ValueError):
                engine.fibre_point(center, B, 0, removed)

    def test_cli_from_a_different_directory(self):
        path = HERE / "probes" / "01_disk.json"
        with tempfile.TemporaryDirectory() as work:
            result_path = Path(work) / "result.json"
            subprocess.run([sys.executable, str(HERE / "engine.py"), str(path), "-o", str(result_path)],
                           cwd=work, check=True, capture_output=True, text=True)
            result = json.loads(result_path.read_text())
            self.assertEqual(result["status"], "CERTIFIED")
            run = subprocess.run([sys.executable, str(HERE / "checker.py"), str(path), str(result_path)],
                                 cwd=work, check=True, capture_output=True, text=True)
            self.assertTrue(json.loads(run.stdout)["ok"])


if __name__ == "__main__":
    unittest.main()
