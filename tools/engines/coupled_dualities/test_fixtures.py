import json
import unittest
from fractions import Fraction
from pathlib import Path

from fixtures import controls


class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = controls()

    def test_ready_to_replay(self):
        stored = Path(__file__).with_name("fixtures") / "controls.json"
        self.assertEqual(json.loads(stored.read_text()), self.data)
        ids = [r['id'] for key, records in self.data.items()
               if key != 'version' for r in records]
        self.assertEqual(len(set(ids)), len(ids))
        self.assertTrue(all(i.startswith('n') and i[1:].isdigit() for i in ids))

    def test_primitive_recurrence(self):
        def scalar(v):
            return [int(x) for x in v]
        for alg, poly in zip(self.data['algebras'], [[1, 0, -10, 0, 1],
                                           [9, 9, 0, 3, 6, 3, 1]]):
            unit = scalar(alg['unit'])
            p = scalar(alg['primitive'])
            prod = [[scalar(v) for v in row] for row in alg['product']]
            v = unit
            result = [0] * len(unit)
            for c in poly:
                result = [r + c*x for r, x in zip(result, v)]
                v = [sum(a*b*prod[i][j][k] for i,a in enumerate(p)
                         for j,b in enumerate(v)) for k in range(len(unit))]
            self.assertEqual(result, [0] * len(unit))

    def test_operations_and_actions(self):
        groups = {g['id']:g['table'] for g in self.data['operations']}
        for table in groups.values():
            ix = list(range(len(table)))
            self.assertEqual(table[0], ix)
            self.assertTrue(all(row[0] == i and sorted(row) == ix for i,row in enumerate(table)))
            for i in ix:
                for j in ix:
                    self.assertEqual(table[table[i][j]],[table[i][table[j][k]] for k in ix])
        for act in self.data['actions']:
            rows = act['table']
            group = groups[act['operation']]
            for g, row in enumerate(rows):
                self.assertEqual(sorted(row), list(range(len(act['points']))))
                for h, other in enumerate(rows):
                    self.assertEqual(rows[group[g][h]], [row[x] for x in other])

    def test_field_actions_and_roots(self):
        ops = {g['id']:g['table'] for g in self.data['operations']}
        def vector(v):
            return tuple(map(int,v))
        def image(matrix,v):
            return tuple(sum(a*b for a,b in zip(row,v)) for row in matrix)
        for a, expected in zip(self.data['algebras'], [0,1]):
            roots = list(map(vector,a['roots']))
            field_mats = [list(map(vector,m)) for m in a['matrices']]
            self.assertEqual(len(set(map(tuple,field_mats))), len(field_mats))
            product = [[vector(v) for v in row] for row in a['product']]
            n = len(product)
            def multiply(v,w):
                return tuple(sum(v[i]*w[j]*product[i][j][l] for i in range(n)
                                 for j in range(n)) for l in range(n))
            for g,mat in enumerate(field_mats):
                root_indices = [roots.index(image(mat,x)) for x in roots]
                self.assertEqual(root_indices,self.data['actions'][expected]['table'][g])
                cols = list(zip(*mat))
                for h,other in enumerate(field_mats):
                    self.assertEqual([image(mat,c) for c in zip(*other)],
                                     list(zip(*field_mats[ops[a['operation']][g][h]])))
                for i in range(n):
                    for j in range(n):
                        self.assertEqual(image(mat,product[i][j]),multiply(cols[i],cols[j]))
            for root in roots:
                value = (0,)*n
                for coefficient in reversed(a['root_polynomial']):
                    value = tuple(u+v for u,v in zip(multiply(value,root),vector(coefficient)))
                self.assertEqual(value, (0,)*n)

    def test_matrix_witnesses_and_sample_traces(self):
        def mult(x,y):
            coeff = [0]*7
            for i,a in enumerate(x):
                for j,b in enumerate(y):
                    coeff[i+j] += a*b
            for i in (6,5,4):
                coeff[i-2] += coeff[i]
                coeff[i-4] -= coeff[i]
            return tuple(coeff[:4])
        def matrix_product(a,b):
            return [[tuple(map(sum,zip(*(mult(x,y) for x,y in zip(row,col)))))
                     for col in zip(*b)] for row in a]
        group_tables = {g['id']:g['table'] for g in self.data['operations']}
        actions = {a['id']:a['table'] for a in self.data['actions']}
        for pairing in self.data['pairings']:
            table = group_tables[pairing['operation']]
            classes = pairing['class_map']
            self.assertEqual([Fraction(w) for w in pairing['weights']],
                             [Fraction(classes.count(i),len(table)) for i in range(len(pairing['cols']))])
            for value,rep in zip(pairing['values'],pairing['representations']):
                mats = [[[tuple(map(int,x)) for x in row] for row in m] for m in rep]
                for i,left in enumerate(mats):
                    trace = tuple(map(sum,zip(*(left[k][k] for k in range(len(left))))))
                    self.assertEqual(trace,tuple(map(int,value[classes[i]])))
                    for j,right in enumerate(mats):
                        self.assertEqual(matrix_product(left,right),mats[table[i][j]])
            for sample in pairing['samples']:
                for i,perm in enumerate(actions[sample['action']]):
                    self.assertEqual(sample['values'][classes[i]],
                                     [str(sum(x == y for x,y in enumerate(perm))), '0','0','0'])

    def test_embeddings_and_natural_characters(self):
        tables = {r['id']:r for r in self.data['pairings']}
        self.assertEqual([len(t['cols']) for t in tables.values()], [3,5,2,3,4])
        for map_, fusion in zip(self.data['linear_maps'],
                                [[0,1], [0,2,2], [0,2,1,2]]):
            self.assertEqual([[int(k[0]) for k in row] for row in map_['matrix']],
                             [[int(i == j) for j in range(len(tables[map_['source']]['cols']))]
                              for i in fusion])
        for pairing, expected in zip(tables.values(), [[3,1,0], [4,0,0,2,0]]):
            self.assertEqual([int(k[0]) for k in pairing['samples'][1]['values']], expected)
        self.assertEqual(tables[next(iter(tables))]['weights'], ['1/6','1/2','1/3'])

    def test_path_circle_and_one_point_edit(self):
        crown, path = self.data['relations']
        self.assertEqual(len(crown['right']), 7)
        self.assertEqual(len(path['right']), 8)
        forms = lambda t: {tuple(col) for col in zip(*t['matrix'])}
        for m, valid in zip(self.data['maps'], [True,False]):
            self.assertEqual(all(tuple(u[i] for i in m['table']) in forms(crown)
                                 for u in forms(path)), valid)
        f,g = [r['table'] for r in self.data['maps']]
        self.assertEqual(sum(a != b for a,b in zip(f,g)), 1)


if __name__ == "__main__":
    unittest.main()
