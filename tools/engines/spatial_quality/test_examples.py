"""Contracts for the three same-input ranking inversions and layout control."""

import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


class ExampleContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if importlib.util.find_spec('examples') is None:
            raise AssertionError('example generator is absent')
        import examples
        from analyze import analyze_finite
        cls.api = examples
        cls.pairs = examples.make_pairs(2)
        cls.reports = {
            world: tuple(analyze_finite(spec) for spec in pair)
            for world, pair in cls.pairs.items()
        }

    def test_same_inputs_and_semantic_queries(self):
        self.assertEqual(set(self.pairs), {'relational', 'order', 'geometry'})
        for world, (table, geometry) in self.pairs.items():
            with self.subTest(world=world):
                self.assertEqual(table['query'], geometry['query'])
                self.assertEqual(
                    [(c['id'], c['instance']) for c in table['cases']],
                    [(c['id'], c['instance']) for c in geometry['cases']],
                )
                self.assertEqual(len(table['cases']), 16)
                table_report, geometry_report = self.reports[world]
                self.assertEqual(table_report['data']['answers'], geometry_report['data']['answers'])
                self.assertEqual(set(table_report['data']['answers']), {False, True})

    def test_exact_ranking_inversions(self):
        for world, (table, geometry) in self.reports.items():
            with self.subTest(world=world):
                self.assertEqual(table['sequential']['cost'], 2)
                self.assertEqual(geometry['sequential']['cost'], 4)
                self.assertEqual(table['parallel']['cost'], 2)
                self.assertEqual(geometry['parallel']['cost'], 1)
                self.assertEqual(
                    [row[0] for row in geometry['data']['primitive_rows']],
                    geometry['data']['answers'],
                )
                self.assertTrue(all(
                    row == table['data']['primitive_rows'][0]
                    for row in table['data']['primitive_rows']
                ))

    def test_single_scalar_edits_and_complete_reachability(self):
        for world, pair in self.pairs.items():
            for display, spec in zip(('table', 'geometry'), pair):
                with self.subTest(world=world, display=display):
                    self.assertEqual(len(spec['edges']), 64)
                    cases = {c['id']: c['instance'] for c in spec['cases']}
                    for left, right in spec['edges']:
                        a, b = cases[left], cases[right]
                        fields = sorted(a)
                        self.assertEqual(sum(
                            x != y for field in fields
                            for x, y in zip(a[field], b[field])
                        ), 1)
                    report = self.reports[world][0 if display == 'table' else 1]
                    self.assertTrue(all(len(states) == 16 for states in report['gestures']['reachable'].values()))

    def test_layout_artifact_has_same_input_counterexample_and_empty_certificate(self):
        from analyze import analyze_finite
        spec = self.api.layout_artifact_control()
        report = analyze_finite(spec)
        self.assertEqual(spec['cases'][0]['instance'], spec['cases'][1]['instance'])
        self.assertEqual(spec['cases'][0]['symbols'], spec['cases'][1]['symbols'])
        self.assertEqual(report['sequential']['cost'], 0)
        self.assertEqual(report['parallel']['cost'], 0)
        first = report['classification'][0]
        self.assertEqual(first['certificates'], [[]])
        crossing = next(c for c in first['cues'] if c['primitive'] == 'geom:crossing')
        self.assertEqual(crossing['class'], 'incidental')
        self.assertEqual(crossing['layout_counterexample'], 'uncrossed')
        self.assertIsNone(crossing['specialization_counterexample'])

    def test_renderer_and_query_are_independent(self):
        from specification import finite_rows
        for world, (_, geometry) in self.pairs.items():
            with self.subTest(world=world):
                altered = copy.deepcopy(geometry)
                altered['cases'][0]['instance'] = copy.deepcopy(geometry['cases'][-2]['instance'])
                self.assertEqual(altered['cases'][0]['scene'], geometry['cases'][0]['scene'])
                old = finite_rows(geometry)
                new = finite_rows(altered)
                self.assertEqual(old['primitive_rows'], new['primitive_rows'])
                self.assertNotEqual(old['answers'][0], new['answers'][0])

    def test_json_emission_and_parameter_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = self.api.write_examples(directory, 2)
            self.assertEqual(len(paths), 7)
            for path in paths:
                with Path(path).open(encoding='utf-8') as stream:
                    spec = json.load(stream)
                self.assertEqual(spec['mode'], 'finite')
                self.assertEqual(Path(path).stem, spec['name'])
        for n in (0, -1, True, 1.5):
            with self.subTest(n=n):
                with self.assertRaises(ValueError):
                    self.api.make_pairs(n)


if __name__ == '__main__':
    unittest.main()
