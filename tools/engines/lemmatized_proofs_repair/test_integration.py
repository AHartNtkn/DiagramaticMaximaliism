import copy
import unittest

import checker
import engine
from extra_probes import torsion_control, mod_two_betti
from probes import all_probes


def renamed(value, mapping):
    if isinstance(value, str):
        return mapping.get(value, value)
    if isinstance(value, list):
        return [renamed(x, mapping) for x in value]
    if isinstance(value, dict):
        return {mapping.get(k, k): renamed(v, mapping) for k, v in value.items()}
    return value


class IntegrationTests(unittest.TestCase):
    def test_all_contrasting_probes(self):
        for name, (request, expected) in all_probes().items():
            with self.subTest(probe=name):
                before = copy.deepcopy(request)
                certificate = engine.solve(request)
                self.assertEqual(certificate['status'], expected)
                self.assertEqual(request, before)
                self.assertTrue(checker.verify(certificate, request)['valid'])

    def test_symbol_renaming_is_semantically_irrelevant(self):
        for name, (request, expected) in all_probes().items():
            if request['kind'] not in ('proof', 'convex_repair', 'curve', 'chart'):
                continue
            names = list(request.get('variables', request.get('coordinates', [])))
            for key in ('points', 'planes', 'quadrics'):
                if isinstance(request.get(key), dict):
                    names.extend(request[key])
            mapping = {old: 'renamed_symbol_%d' % i for i, old in enumerate(dict.fromkeys(names))}
            converted = renamed(request, mapping)
            with self.subTest(probe=name):
                result = engine.solve(converted)
                self.assertEqual(result['status'], expected)
                self.assertTrue(checker.verify(result, converted)['valid'])

    def test_rational_homology_does_not_claim_sufficiency(self):
        request = torsion_control()
        result = engine.solve(request)
        self.assertEqual(result['status'], 'INCONCLUSIVE')
        homology = result['result']['certificates'][0]
        self.assertEqual(homology['betti_K'], [1, 0, 0, 0])
        self.assertEqual(homology['betti_X'], [1, 0, 0, 0])
        self.assertTrue(checker.verify(result)['valid'])
        self.assertEqual(mod_two_betti(request['subcomplex']), [1, 1, 1])
        self.assertEqual(mod_two_betti(request['simplices']), [1, 0, 0, 0])


if __name__ == '__main__':
    unittest.main()
