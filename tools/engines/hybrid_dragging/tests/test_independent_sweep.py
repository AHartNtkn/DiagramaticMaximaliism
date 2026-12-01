"""Reproduce the independent review's exact 160-case polynomial sweep.

The seed, sampling order, root pool, and factor construction are the original
review generator. Expected roots and multiplicities come from its known factors;
the expected sign set is evaluated exactly between those known roots. Neither
oracle calls the producer's or checker's polynomial arithmetic. JavaScript runs
once for the full batch. Run from Q72 with:

    python3 -m unittest discover -s tests -p test_independent_sweep.py -v

This finite sweep is a regression check, not a universal correctness proof.
"""
from fractions import Fraction as F
import json
from pathlib import Path
import random
import subprocess
import unittest

import checker
import synthesizer


ROOT = Path(__file__).resolve().parents[1]
CASE_COUNT = 160
SEED = 72012026


def multiply_coefficients(left, right):
    """Independent elementary convolution of ascending coefficient vectors."""
    product = [F(0)] * (len(left) + len(right) - 1)
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            product[i + j] += x * y
    return product


def known_factor_cases():
    rng = random.Random(SEED)
    cases = []
    for index in range(CASE_COUNT):
        pool = [F(-1), F(0), F(1), F(2), F(1, 2), F(1, 3),
                F(2, 3), F(1, 2**20), F(1) - F(1, 2**20)]
        pool += [F(rng.randint(-20, 40), rng.randint(1, 37)) for _ in range(7)]
        roots = rng.sample(sorted(set(pool)), rng.randint(1, 4))
        polynomial = [F(rng.choice([-3, -1, 1, 5]))]
        multiplicities = {}
        for root in roots:
            multiplicity = rng.randint(1, 3)
            multiplicities[root] = multiplicity
            for _ in range(multiplicity):
                polynomial = multiply_coefficients(polynomial, [-root, 1])
        if index % 2:
            # t^2 + 1 is strictly positive on the entire real line.
            polynomial = multiply_coefficients(polynomial, [1, 0, 1])
        cases.append((polynomial, multiplicities))
    return cases


def expected_signs(polynomial, roots):
    cuts = sorted({F(0), F(1)} | {root for root in roots if 0 <= root <= 1})
    witnesses = cuts + [(a + b) / 2 for a, b in zip(cuts, cuts[1:])]
    signs = set()
    for point in witnesses:
        value = sum(coefficient * point**i for i, coefficient in enumerate(polynomial))
        signs.add((value > 0) - (value < 0))
    return sorted(signs)


class IndependentPolynomialSweep(unittest.TestCase):
    def test_160_known_factor_cases_match_producer_checker_and_javascript(self):
        cases = known_factor_cases()
        self.assertEqual(len(cases), CASE_COUNT)
        self.assertEqual(max(len(poly) - 1 for poly, _ in cases), 14)
        analyses = []
        coefficient_vectors = []
        for index, (polynomial, multiplicities) in enumerate(cases):
            with self.subTest(case=index):
                result = checker.analyze(polynomial)
                self.assertEqual(synthesizer.analyze(polynomial), result)
                expected_roots = sorted((root, multiplicity)
                                        for root, multiplicity in multiplicities.items()
                                        if 0 <= root <= 1)
                self.assertEqual(len(result['roots']), len(expected_roots))
                for recorded, (root, multiplicity) in zip(result['roots'], expected_roots):
                    lo, hi = map(F, recorded['interval'])
                    if recorded['exact'] is not None:
                        self.assertEqual(F(recorded['exact']), root)
                        self.assertEqual((lo, hi), (root, root))
                    else:
                        self.assertLess(lo, root)
                        self.assertLess(root, hi)
                    self.assertEqual(recorded['multiplicity'], multiplicity)
                    expected_event = ('endpoint' if root in (0, 1) else
                                      'crossing' if multiplicity % 2 else 'tangency')
                    self.assertEqual(recorded['event'], expected_event)
                self.assertEqual(result['signs'], expected_signs(polynomial, multiplicities))
                analyses.append(result)
                coefficient_vectors.append([str(coefficient) for coefficient in polynomial])

        # Exactly one Node process checks the entire collection. The runtime uses
        # its own BigInt rational and polynomial implementation.
        script = (
            "const R=require(process.argv[1]);"
            "const fs=require('node:fs');"
            "const cases=JSON.parse(fs.readFileSync(0,'utf8'));"
            "process.stdout.write(JSON.stringify(cases.map(p=>R.analyzePolynomial(p))));"
        )
        process = subprocess.run(
            ['node', '-e', script, str(ROOT / 'runtime.js')],
            input=json.dumps(coefficient_vectors), text=True, capture_output=True,
            timeout=20,
        )
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        javascript = json.loads(process.stdout)
        self.assertEqual(len(javascript), CASE_COUNT)
        for index, (actual, expected) in enumerate(zip(javascript, analyses)):
            with self.subTest(javascript_case=index):
                self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
