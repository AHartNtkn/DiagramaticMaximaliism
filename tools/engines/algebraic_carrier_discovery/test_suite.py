"""Mathematical integration and renaming tests; no integrity/security scaffolding."""
from pathlib import Path
from itertools import product
import argparse
import copy
import json
import sys
from time import perf_counter_ns
import unittest

import probes


def run(spec):
    from engine import compile_spec
    from checker import check
    report = compile_spec(spec)
    if check(spec, report) is not True:
        raise AssertionError('independent checker did not confirm certificate')
    return report


def candidates(report):
    return [(name, c) for name, family in report['families'].items() for c in family['candidates']]


class MathematicalIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.specs = probes.all_probes()
        cls.reports = {name: run(spec) for name, spec in cls.specs.items()}

    def test_s4_four_strands(self):
        cs = [c for _, c in candidates(self.reports['s4'])
              if c['domain']['kind'] == 'permutation']
        self.assertTrue(any(c['dimension'] == 4 for c in cs))

    def test_exact_lattice_dimensions(self):
        for name, dimension in [('chain3x4', 2), ('boolean4', 4)]:
            cs = self.reports[name]['families']['lattice']['candidates']
            self.assertTrue(any(c['dimension'] == dimension for c in cs))

    def test_nondistributive_exclusions(self):
        for name in ['m3xc2', 'n5']:
            report = self.reports[name]['families']['lattice']
            self.assertEqual(report['candidates'], [])
            self.assertTrue(report['obstructions'])

    def test_projective_fields_and_characteristics(self):
        for name, prime in [('fano', 2), ('pg23', 3)]:
            report = self.reports[name]['families']['projective']
            self.assertTrue(any(c['domain']['characteristic'] == prime and c['dimension'] == 3
                                for c in report['candidates']))
            self.assertTrue(report['obstructions'])

    def test_two_group_families(self):
        kinds = {c['domain']['kind'] for _, c in candidates(self.reports['d6xc2'])}
        self.assertIn('permutation', kinds)
        self.assertIn('orthogonal_blocks', kinds)
        frontier_kinds = set()
        for identifier in self.reports['d6xc2']['frontier']:
            family, index = identifier.split(':')
            frontier_kinds.add(self.reports['d6xc2']['families'][family]['candidates'][int(index)]['domain']['kind'])
        self.assertIn('permutation', frontier_kinds)
        self.assertIn('orthogonal_blocks', frontier_kinds)

    def test_affine_control_and_r8_collisions(self):
        cs = self.reports['affine3x3']['families']['affine']['candidates']
        self.assertTrue(any(c['domain'] == {'kind': 'Fp', 'p': 3} and c['dimension'] == 2 for c in cs))
        self.assertTrue(self.reports['r8_affine_obstruction']['families']['affine']['obstructions'])

    def test_compression_and_pareto_costs(self):
        for name, report in self.reports.items():
            n = len(self.specs[name]['elements'])
            for _, candidate in candidates(report):
                self.assertLess(candidate['dimension'], n)
                self.assertEqual(len(candidate['coordinates']), n)
                self.assertEqual(candidate['cost'][0], candidate['dimension'])
                self.assertEqual(candidate['absorbed'], list(range(len(self.specs[name]['equations']))))

    def test_renaming_preserves_family_successes(self):
        for name in ['s4', 'chain3x4', 'fano', 'pg23', 'affine3x3']:
            first = self.reports[name]
            second = run(probes.rename(self.specs[name], 713))
            signature = lambda r: {(c['domain']['kind'], c['dimension']) for _, c in candidates(r)}
            self.assertEqual(signature(first), signature(second), name)

    def test_renaming_preserves_resource_vectors(self):
        spec = probes.elementary_abelian(3, 2)
        first = run(spec)
        second = run(probes.rename(spec, 713))
        signature = lambda r: {(c['domain']['kind'], tuple(c['cost'])) for _, c in candidates(r)}
        self.assertEqual(signature(first), signature(second))

    def test_no_float_in_certificates(self):
        def walk(value):
            if isinstance(value, dict):
                return all(walk(v) for v in value.values())
            if isinstance(value, list):
                return all(walk(v) for v in value)
            return not isinstance(value, float)
        for report in self.reports.values():
            self.assertTrue(walk(report))

    def test_false_source_law_rejected(self):
        from engine import compile_spec
        spec = probes.chain_product([3])
        spec['equations'].append(probes.equation(2, ['v', 0], ['v', 1]))
        with self.assertRaises(ValueError):
            compile_spec(spec)

    def test_source_term_size_contract_agrees(self):
        from input_schema import validate
        from checker import validate_source
        spec = probes.chain_product([2])
        term = ['v', 0]
        for _ in range(8):
            term = ['op', 'a', term, term]
        spec['equations'] = [probes.equation(1, term, term)]
        for validator in (validate, validate_source):
            with self.assertRaises(ValueError):
                validator(spec)

    def test_source_image_does_not_prove_ambient_law(self):
        self.assertTrue(any(c['domain']['kind'] == 'orthogonal_blocks'
                            for _, c in candidates(self.reports['s4'])))
        spec = probes.symmetric(4)
        x = ['v', 0]
        power = x
        for _ in range(11):
            power = ['op', 'm', power, x]
        # x^12=e holds on S4, but not on its unrestricted orthogonal domain.
        spec['equations'].append(probes.equation(1, power, ['op', 'u']))
        report = run(spec)
        self.assertTrue(any(c['domain']['kind'] == 'permutation' for _, c in candidates(report)))
        self.assertFalse(any(c['domain']['kind'] == 'orthogonal_blocks' for _, c in candidates(report)))


def benchmarks(directory, stress=False):
    directory.mkdir(parents=True, exist_ok=True)
    records = []
    for name, spec in probes.all_probes(stress).items():
        start = perf_counter_ns()
        report = run(spec)
        total = perf_counter_ns()-start
        (directory/(name+'.spec.json')).write_text(json.dumps(spec, indent=2)+'\n')
        (directory/(name+'.certificate.json')).write_text(json.dumps(report, indent=2)+'\n')
        records.append({'probe': name, 'size': len(spec['elements']),
                        'compiler_ns': report['runtime_ns'], 'compiler_and_checker_ns': total,
                        'frontier': report['frontier'],
                        'dimensions': [{'family': f, 'kind': c['domain']['kind'], 'dimension': c['dimension']}
                                       for f, c in candidates(report)]})
        print(json.dumps(records[-1]), flush=True)
    (directory/'BENCHMARKS.json').write_text(json.dumps(records, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--benchmarks', type=Path)
    parser.add_argument('--stress', action='store_true')
    args, remaining = parser.parse_known_args()
    if args.benchmarks:
        benchmarks(args.benchmarks, args.stress)
    else:
        unittest.main(argv=[sys.argv[0], *remaining])
