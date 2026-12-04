import copy
import itertools
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import checker
import engine
import render


EXAMPLES = Path(__file__).with_name('examples')


def example(filename):
    return json.loads((EXAMPLES / filename).read_text())


class ReplacementDiagrams(unittest.TestCase):
    def test_mixed_replacements(self):
        table = example('level-mask.json')
        design = engine.synthesize(table)
        self.assertEqual(checker.check(table, design)['expanded_table_rows_checked'], 1296)
        leaf = next(n['id'] for n in design['nodes'] if n.get('leaf') == 0)
        donor = engine.load_example(design, [0, 0, 0, 0])
        for v, expected in ((2, {0, 1}), (3, {1, 2}), (1, {0, 3, 4, 5})):
            recipient = engine.load_example(design, [5, 3, 1, v])
            inverse = engine.accepted_states(design, recipient, leaf, 1)
            actual = {row['0'] for row in engine.enumerate_realizations(design, leaf, inverse['states'])}
            self.assertEqual(actual, expected)
            self.assertEqual(engine.substitute(design, donor, recipient, leaf)['output'], int(0 in expected))
        table['values'][0] ^= 1
        with self.assertRaises(checker.CheckError):
            checker.check(table, design)

    def test_unfamiliar_law_and_every_leaf_exterior(self):
        table = example('profile-mask.json')
        design = engine.synthesize(table)
        self.assertEqual(design['status'], 'compact_quotient')
        checker.check(table, design)
        self.assertEqual({n['certificate']['kind'] for n in design['nodes'] if 'certificate' in n}, {'fold','orbit'})
        t = next(n['id'] for n in design['nodes'] if n.get('leaf') == 1)
        for r, cap, shift, ref in itertools.product(range(5), repeat=4):
            loaded = engine.load_example(design, [r, 0, cap, shift, ref])
            allowed = engine.accepted_states(design, loaded, t, 1, include_witnesses=False)
            actual = {a['1'] for a in engine.enumerate_realizations(design, t, allowed['states'])}
            expected = {v for v in range(5) if (ref-shift-min(cap,(r+(2,2,0,3,0)[(v-r)%5])%5))%5 in (0,2)}
            self.assertEqual(actual, expected)

    def test_latent_refinement_and_basic_fallback(self):
        table = example('latent.json')
        fallback = engine.synthesize(table)
        self.assertEqual(fallback['status'], 'exact_fallback')
        checker.check(table, fallback)
        with self.assertRaises(ValueError):
            render.render(fallback, 'latent')
        refined = engine.synthesize(table, 4, complete=True)
        self.assertEqual(refined['status'], 'compact_refinement')
        checker.check(table, refined)
        leaf = next(n['id'] for n in refined['nodes'] if n.get('leaf') == 0)
        recipient = engine.load_example(refined, [0,0])
        with self.assertRaises(ValueError):
            engine.accepted_states(refined, recipient, leaf, 2)

    def test_recognizers(self):
        # Complete extensional oracle for all ternary three-by-three folds.
        orders = list(itertools.permutations(range(3)))
        folds = {tuple(p[min(i,j)] for i in a for j in b) for a in orders for b in orders
                 for p in itertools.product(range(3), repeat=3)}
        for values in itertools.product(range(3), repeat=9):
            rows = [values[i:i+3] for i in (0,3,6)]
            self.assertEqual(engine.recognize_fold(rows) is not None, values in folds)
        for n in range(1,6):
            permutations = [tuple(x) for x in engine._beta_candidates(n)]
            self.assertCountEqual(permutations, itertools.permutations(range(n)))
        # A wide modular sum works on the first permutation. Requesting the
        # next one would materialize factorially many candidates in advance.
        def identity_only(n):
            yield list(range(n))
            self.fail('Requested a second permutation before testing the first')
        size = 13
        rows = [[(x+y)%size for y in range(size)] for x in range(size)]
        with patch.object(engine, '_beta_candidates', identity_only):
            self.assertEqual(engine.recognize_orbit(rows)['kind'], 'orbit')

    def test_complete_reader_certificate(self):
        table = example('level-mask.json')
        design = engine.synthesize(table)
        for field in ('alpha_rank', 'gamma_key'):
            incomplete = copy.deepcopy(design)
            next(n['certificate'] for n in incomplete['nodes'] if n.get('certificate',{}).get('kind')=='orbit').pop(field)
            with self.assertRaises(checker.CheckError):
                checker.check(table, incomplete)
        incomplete = copy.deepcopy(design)
        incomplete.pop('parents')
        with self.assertRaises(checker.CheckError):
            checker.check(table, incomplete)
        data = json.loads(Path(render.TEMPLATE).read_text().split('<script id="gallery-data" type="application/json">',1)[1].split('</script>',1)[0])
        checker.check(table, data['cases']['example']['design'])


if __name__ == '__main__':
    unittest.main()
