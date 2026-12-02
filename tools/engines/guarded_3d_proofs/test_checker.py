"""Checker tests use handwritten certificates, independently of synthesis."""
from copy import deepcopy
import unittest

from checker import verify
from guarded import cover_supports
from model import Problem


def sample_problem():
    return {'version': 'Q107/1', 'base_dimension': 2, 'parameters': ['s'], 'domain': True,
            'premises': {'A': {'sort': 'Point', 'coordinates': [0, 0]}},
            'policy': {'constructors': [], 'max_depth': 0, 'max_branches': 2},
            'guard_vocabulary': {'zero': {'op': '=', 'lhs': {'param': 's'}, 'rhs': 0}},
            'claim': {'binders': [{'name': 'X', 'sort': 'Point'}],
                      'predicate': {'op': '=', 'lhs': ['coord', 'X', 0], 'rhs': 0}}}


def proof():
    spec = sample_problem()
    cover = [{'guard': {'cells': [[False], [True]]},
              'dag': {'nodes': [{'id': 'a', 'premise': 'A'}], 'outputs': {'X': 'a'}}}]
    return {'version': 'Q107-certificate/1', 'status': 'PROVED', 'input': spec,
            'cover': cover, 'supports': cover_supports(Problem(spec), cover), 'search': {}}


def negative(spec):
    return {'version': 'Q107-certificate/1', 'status': 'NO_COVER_WITHIN_BUDGET',
            'input': spec, 'search': {'complete': True}}


class CheckerTests(unittest.TestCase):
    def test_positive(self):
        self.assertIs(verify(proof()), True)

    def test_reject_support_error_including_numeric_boolean(self):
        for bad in [False, 1]:
            cert = proof()
            cert['supports']['global']['table'][0]['valid'] = bad
            with self.assertRaises(ValueError):
                verify(cert)

    def test_missing_zero_wall(self):
        cert = proof()
        cert['cover'][0]['guard']['cells'] = [[False]]
        with self.assertRaises(ValueError):
            verify(cert)

    def test_empty_domain_and_empty_cover(self):
        cert = proof()
        cert['input']['axioms'] = {'H': False}
        cert['cover'] = []
        cert['supports'] = cover_supports(Problem(cert['input']), [])
        self.assertIs(verify(cert), True)
        self.assertEqual(cert['supports']['global']['minimal'], [['H']])
        self.assertEqual(cert['supports']['global']['minimal_consistent'], [])
        with self.assertRaises(ValueError):
            verify(negative(cert['input']))
        cert['input']['axioms']['H'] = True
        with self.assertRaises(ValueError):
            verify(cert)

    def test_entirely_false_guard_and_overlap(self):
        for cells in [[], [[True]]]:
            cert = proof()
            branch = deepcopy(cert['cover'][0])
            branch['guard']['cells'] = cells
            if not cells:
                cert['cover'] = [branch]
            else:
                cert['cover'].append(branch)
            with self.assertRaises(ValueError):
                verify(cert)
        cert = proof()
        cert['cover'].append(dict(cert['cover'][0], guard={'cells': []}))
        with self.assertRaises(ValueError):
            verify(cert)

    def test_nonleakage_on_both_channels(self):
        cert = proof()
        cert['input']['guard_vocabulary']['zero'] = cert['input']['claim']['predicate']
        with self.assertRaises(ValueError):
            verify(cert)
        cert = proof()
        cert['cover'][0]['guard'] = {'predicate': cert['input']['claim']['predicate']}
        with self.assertRaises(ValueError):
            verify(cert)

    def test_malformed_dag_version_status_and_float(self):
        for change in [lambda c: c.update(version='Q107-certificate/future'),
                       lambda c: c.update(status='INCONCLUSIVE'),
                       lambda c: c.update(cover='bad'),
                       lambda c: c['cover'][0]['dag'].update(outputs={'X': 'absent'}),
                       lambda c: c['input']['premises']['A'].update(coordinates=[0.0, 0])]:
            cert = proof()
            change(cert)
            with self.assertRaises(ValueError):
                verify(cert)

    def test_independent_exhaustion_checks_whole_output_tuple(self):
        spec = sample_problem()
        spec['premises']['B'] = {'sort': 'Point', 'coordinates': [1, 0]}
        spec['claim']['binders'].append({'name': 'Y', 'sort': 'Point'})
        spec['claim']['predicate'] = {'op': '=', 'lhs': ['-', ['coord', 'X', 0], ['coord', 'Y', 0]],
                                      'rhs': 2}
        self.assertIs(verify(negative(spec)), True)
        spec['claim']['predicate']['rhs'] = 1
        with self.assertRaises(ValueError):
            verify(negative(spec))

    def test_negative_independently_checks_cover_cardinality(self):
        s = sample_problem()
        s['premises']['B'] = {'sort': 'Point', 'coordinates': [1, 0]}
        s['claim']['predicate'] = {'op': 'iff', 'args': [
            {'op': '=', 'lhs': ['coord', 'X', 0], 'rhs': 0},
            {'op': '=', 'lhs': {'param': 's'}, 'rhs': 0}]}
        with self.assertRaises(ValueError):
            verify(negative(s))
        s['policy']['max_branches'] = 1
        self.assertIs(verify(negative(s)), True)
        # Increasing branch count cannot distinguish points of one unsplit cell.
        s['policy']['max_branches'] = 4
        s['guard_vocabulary'] = {}
        self.assertIs(verify(negative(s)), True)

    def test_negative_checks_depth_and_exhaustion(self):
        s = sample_problem()
        s['premises']['B'] = {'sort': 'Point', 'coordinates': [2, 0]}
        s['claim']['predicate']['rhs'] = 1
        s['policy'].update(constructors=['midpoint'])
        self.assertTrue(verify(negative(s)))
        with self.assertRaises(ValueError):
            verify(negative(s), budget=0)
        s['policy']['max_depth'] = 1
        with self.assertRaises(ValueError):
            verify(negative(s))


if __name__ == '__main__':
    unittest.main()
