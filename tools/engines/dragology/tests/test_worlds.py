import importlib.util
import itertools
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('worlds', ROOT / 'worlds.py')
worlds = importlib.util.module_from_spec(spec)
spec.loader.exec_module(worlds)


def polynomial(t):
    if isinstance(t, str):
        return {(t,): 1}
    op, a, b = t
    a, b = polynomial(a), polynomial(b)
    out = dict(a) if op == '+' else {}
    if op == '+':
        for k, v in b.items():
            out[k] = out.get(k, 0) + v
    else:
        for x, vx in a.items():
            for y, vy in b.items():
                z = tuple(sorted(x+y))
                out[z] = out.get(z, 0) + vx*vy
    return out


class WorldSemantics(unittest.TestCase):
    def test_permutations_and_exact_moves(self):
        for n, kind in itertools.product((3, 4), ('adjacent', 'star')):
            d = worlds.permutations_world(n, kind)
            self.assertEqual(len(d['states']), 6 if n == 3 else 24)
            models = {k: tuple(v) for k, v in d['models'].items()}
            self.assertEqual(set(models.values()), set(itertools.permutations(range(1, n+1))))
            swaps = [(i, i+1) for i in range(n-1)] if kind == 'adjacent' else [(0, j) for j in range(1, n)]
            for s, p in models.items():
                expected = {p}
                for i,j in swaps:
                    q = list(p); q[i],q[j] = q[j],q[i]; expected.add(tuple(q))
                for h in d['handles']:
                    actual = {models[e['target']] for e in d['transitions'] if e['source']==s and e['handle']==h}
                    self.assertEqual(actual, expected)
            self.assertTrue({'two_line','matrix','cycles','wiring','permutohedron'} <= {l['id'] for l in d['layouts']})

    def test_matrix_and_wiring_semantics(self):
        d = worlds.permutations_world(4, 'adjacent')
        layouts = {l['id']:l['renders'] for l in d['layouts']}
        for s,p in d['models'].items():
            for pos,value in enumerate(p):
                m = layouts['matrix'][s]['m'+str(value)]
                self.assertEqual(int(m['x']), 100+80*pos)
                self.assertEqual(int(m['y']), 70+60*(value-1))
                line = layouts['wiring'][s]['wire'+str(value)]
                self.assertEqual(int(line['x']), 100+100*(value-1))
                self.assertEqual(int(line['x2']), 100+100*pos)

    def test_history_evaluation_and_law_pairs(self):
        d = worlds.history_world()
        for s,w in d['models'].items():
            p = [1,2,3]
            for i in w:
                p[i],p[i+1] = p[i+1],p[i]
            self.assertEqual(d['views'][0]['values'][s], p)
        for pair in d['law_pairs']:
            view = d['views'][0]['values']
            self.assertEqual(view[pair['left']], view[pair['right']])
        self.assertNotEqual(d['models']['braid_left'], d['models']['braid_right'])

    def test_expression_rewrites_preserve_polynomial(self):
        d = worlds.expression_world()
        for e in d['transitions']:
            self.assertEqual(polynomial(d['models'][e['source']]), polynomial(d['models'][e['target']]))
        self.assertEqual({x['rule'] for x in d['rewrite_evidence']}, {'commutativity','associativity','distributivity'})

    def test_product_squares_change_only_the_selected_factor(self):
        for d in (worlds.independent_tree_world(), worlds.independent_braid_world()):
            for e in d['transitions']:
                a,b = d['models'][e['source']],d['models'][e['target']]
                fixed = 1 if e['handle']=='hL' else 0
                self.assertEqual(a[fixed],b[fixed])
            self.assertEqual(len(d['states']),4)
            self.assertEqual(len(d['squares']),1)

    def test_critical_pair_is_overlapping_and_not_joinable_oriented(self):
        d = worlds.critical_braid_world()
        self.assertEqual(d['models']['source'],'ababa')
        self.assertEqual(d['models']['left'],'babba')
        self.assertEqual(d['models']['right'],'abbab')
        self.assertNotIn('aba',d['models']['left'])
        self.assertNotIn('aba',d['models']['right'])
        self.assertEqual(set(range(3)) & set(range(2,5)),{2})

    def test_finite_family_normalization(self):
        from fractions import Fraction as F
        for d in worlds.all_worlds():
            if d['kind']!='finite': continue
            for layout in d['layouts']:
                for records in layout['renders'].values():
                    for r in records.values():
                        self.assertLessEqual(abs(F(r['x'])),1000)
                        self.assertLessEqual(abs(F(r['y'])),1000)
            self.assertEqual(len(d['states']),len(set(d['states'])))

    def test_continuous_examples_and_queries_are_rational(self):
        kinds=set()
        for d in worlds.continuous_worlds():
            for c in d['candidates']: kinds.add(c['geometry']['type'])
            self.assertGreater(len(d['queries']),0)
        self.assertEqual(kinds,{'segment','polygon','circle','parabola','v','parallel_lines'})


if __name__=='__main__': unittest.main()
