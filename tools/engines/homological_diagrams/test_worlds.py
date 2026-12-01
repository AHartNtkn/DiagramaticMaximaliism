"""Topological and persistence behavior, independent of stored expected matrices."""
from fractions import Fraction
import importlib.util
from itertools import permutations
import json
from pathlib import Path
import random
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('q82_synth_world_tests', ROOT / 'synthesizer.py')
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


def load(name):
    path = ROOT / 'inputs' / (name + '.json')
    if not path.is_file():
        raise AssertionError('training input has not been encoded: ' + name)
    return p.synthesize(json.loads(path.read_text()))


class WorldTests(unittest.TestCase):
    def test_annulus_integral_free_class_and_cover(self):
        c = load('annulus')
        self.assertEqual(c['homology']['betti_Q'], [1, 1, 0])
        self.assertEqual(c['homology']['torsion'], [])
        self.assertEqual(c['mv']['betti_A_Q'], [1, 0, 0])
        self.assertEqual(c['mv']['betti_B_Q'], [1, 0, 0])
        self.assertEqual(c['mv']['component_sums'], [-1, 1])
        self.assertEqual(len(c['mv']['components']), 2)
        essential = next(q for q in c['queries'] if q['name'] == 'outer cycle')
        self.assertEqual(essential['Q']['kind'], 'separate')
        self.assertEqual(essential['F2']['kind'], 'separate')

    def test_projective_plane_exact_torsion_and_coefficient_change(self):
        c = load('rp2')
        self.assertEqual([len(c['complex'][k]) for k in ('vertices', 'edges', 'faces')], [6, 15, 10])
        self.assertEqual(c['homology']['betti_Q'], [1, 0, 0])
        self.assertEqual(c['homology']['betti_F2'], [1, 1, 1])
        self.assertEqual(c['homology']['torsion'], [2])
        gamma = next(q for q in c['queries'] if q['name'] == 'torsion gamma')
        twice = next(q for q in c['queries'] if q['name'] == 'twice gamma')
        self.assertEqual(gamma['Q']['kind'], 'bound')
        self.assertEqual(gamma['F2']['kind'], 'separate')
        self.assertEqual(gamma['Z']['kind'], 'obstruct')
        self.assertEqual(gamma['Z']['modulus'], 2)
        self.assertEqual(twice['Z']['kind'], 'bound')
        chain = [1, 1, 1, 1, 1, -1, -1, -1, 1, -1]
        self.assertEqual(p.mv(c['boundaries']['d2'], chain), [2 * x for x in gamma['z']])
        cut_edges = {(1, 4), (1, 5), (2, 3), (2, 5), (3, 4)}
        cut = [int(tuple(e) in cut_edges) for e in c['complex']['edges']]
        self.assertTrue(all(x % 2 == 0 for x in p.mm([cut], c['boundaries']['d2'], 10)[0]))
        self.assertEqual(sum(x * y for x, y in zip(cut, gamma['z'])) % 2, 1)

    def test_torus_has_two_free_classes_and_orientation(self):
        c = load('torus')
        self.assertEqual([len(c['complex'][k]) for k in ('vertices', 'edges', 'faces')], [9, 27, 18])
        self.assertEqual(c['homology']['betti_Q'], [1, 2, 1])
        self.assertEqual(c['homology']['betti_F2'], [1, 2, 1])
        self.assertEqual(c['homology']['torsion'], [])

    def test_closed_surface_links_are_cycles(self):
        for name in ('rp2', 'torus'):
            c = load(name)['complex']
            for edge in c['edges']:
                self.assertEqual(sum(set(edge) <= set(f) for f in c['faces']), 2)
            for vertex in c['vertices']:
                link = [tuple(v for v in f if v != vertex) for f in c['faces'] if vertex in f]
                vertices = sorted({v for e in link for v in e})
                self.assertEqual(len(p.components(vertices, link)), 1)
                self.assertTrue(all(sum(v in e for e in link) == 2 for v in vertices))

    def test_swap_chambers_and_exact_wall(self):
        c = load('swap')
        self.assertEqual(c['family']['walls'], ['0'])
        self.assertEqual([s['t'] for s in c['family']['samples']], ['-1/2', '-1/4', '0', '1/4', '1/2'])
        self.assertEqual(c['homology']['betti_Q'], [1, 0, 0])
        byname = {x['name']: x for x in c['persistence']}
        left, right = byname['family:-1/4'], byname['family:1/4']
        def long_cycle(x):
            return next(i['cycle'] for i in x['intervals'] if i['dim'] == 1 and i['death'] == '4')
        si = {tuple(s): i for i, s in enumerate(c['complex']['simplices'])}
        self.assertEqual(long_cycle(left), sorted(si[e] for e in ((0, 1), (1, 2), (0, 2))))
        self.assertEqual(long_cycle(right), sorted(si[e] for e in ((0, 2), (2, 3), (0, 3))))
        def diagram(x):
            return sorted((i['dim'], i['birth'], i['death'] or 'inf') for i in x['intervals'] if not i['zero'])
        self.assertEqual(diagram(left), diagram(right))
        self.assertEqual(p.matching_certificate(left, right)['distance'], '0')

    def test_sharp_stability_has_lower_bound(self):
        for name in ('annulus', 'rp2', 'torus', 'swap'):
            matching = load(name)['matchings'][0]
            self.assertEqual(matching['distance'], '1/4')
            self.assertEqual(matching['epsilon'], '1/4')
            self.assertLess(len(matching['strict_hall']['neighbors']), len(matching['strict_hall']['left']))

    def test_near_wall_representatives_jump_while_distances_shrink(self):
        c = load('swap')
        affine = [[Fraction(x) for x in pair] for pair in c['family']['affine']]
        for t in (Fraction(1, 10), Fraction(1, 1000), Fraction(1, 10**9)):
            x = p.persistence(c['complex'], [a - b * t for a, b in affine], 'left')
            y = p.persistence(c['complex'], [a + b * t for a, b in affine], 'right')
            self.assertEqual(p.matching_certificate(x, y)['distance'], '0')
            zx = next(i['cycle'] for i in x['intervals'] if i['dim'] == 1 and i['death'] == '4')
            zy = next(i['cycle'] for i in y['intervals'] if i['dim'] == 1 and i['death'] == '4')
            self.assertEqual(len(set(zx) ^ set(zy)), 4)

    def test_all_finite_witnesses_bound_the_reported_cycles(self):
        for name in ('annulus', 'rp2', 'torus', 'swap'):
            c = load(name)
            si = {tuple(s): i for i, s in enumerate(c['complex']['simplices'])}
            def boundary(chain):
                out = set()
                for k in chain:
                    s = c['complex']['simplices'][k]
                    if len(s) > 1:
                        for j in range(len(s)):
                            idx = si[tuple(s[:j] + s[j + 1:])]
                            out.symmetric_difference_update({idx})
                return sorted(out)
            for persistence in c['persistence']:
                for interval in persistence['intervals']:
                    self.assertEqual(boundary(interval['cycle']), [])
                    if interval['killer'] is not None:
                        self.assertEqual(boundary(interval['killer']), interval['cycle'])

    def test_bottleneck_algorithm_agrees_with_small_exhaustive_assignments(self):
        rng = random.Random(8203)
        for _ in range(35):
            diagrams = []
            for label in ('a', 'b'):
                intervals = []
                for _ in range(rng.randrange(3)):
                    birth = rng.randrange(5)
                    death = birth + rng.randrange(1, 6)
                    intervals.append({'dim': 1, 'birth': str(birth), 'death': str(death), 'zero': False})
                diagrams.append({'name': label, 'values': ['0' if label == 'a' else '100'], 'intervals': intervals})
            a, b = diagrams
            costs = p.bottleneck_costs(a, b)
            exact = min((max((costs[i][j] for i, j in enumerate(perm)), default=Fraction(0))
                         for perm in permutations(range(len(costs)))
                         if all(costs[i][j] is not None for i, j in enumerate(perm))), default=Fraction(0))
            self.assertEqual(Fraction(p.matching_certificate(a, b)['distance']), exact)


if __name__ == '__main__':
    unittest.main(verbosity=2)
