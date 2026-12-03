import itertools
import unittest

from layouts import compile_relation, load, Reader, ProbeDevice, flip, change_relation, row_runs


def relation(n, kind):
    return [[int(j == i or (kind == 'successor' and j == i + 1))
             for j in range(n)] for i in range(n)]


class ContractTests(unittest.TestCase):
    def test_all_rows_all_modes_small(self):
        for n in range(1, 5):
            rows = list(itertools.product((0, 1), repeat=n))
            for kind in ('identity', 'successor'):
                matrix = relation(n, kind)
                for mode in ('bitmap', 'edges', 'relationtree', 'runrank', 'rectangles'):
                    c = compile_relation(matrix, mode, k=n if mode == 'runrank' else None)
                    layers = {s: [load(c, s, r) for r in rows] for s in ('left', 'right')}
                    for ia, a in enumerate(rows):
                        for ib, b in enumerate(rows):
                            dev = ProbeDevice(c, layers['left'][ia], layers['right'][ib])
                            reader = Reader(c, dev)
                            out = reader.find()
                            witnesses = [(i + 1, j + 1) for i in range(n) for j in range(n)
                                         if a[i] and b[j] and matrix[i][j]]
                            if witnesses:
                                self.assertEqual(out['kind'], 'witness')
                                self.assertIn(tuple(out['pair']), witnesses)
                            else:
                                self.assertEqual(out, {'kind': 'negative'})
                            for i in range(1, n + 1):
                                for j in range(1, n + 1):
                                    self.assertEqual(reader.verify(i, j)['value'],
                                                     bool(a[i-1] and b[j-1] and matrix[i-1][j-1]))

    def test_only_off_diagonal_witness_and_edits(self):
        n = 12
        c = compile_relation(relation(n, 'successor'), 'relationtree')
        a = [int(i < 6) for i in range(n)]
        b = [int(i >= 6) for i in range(n)]
        left, right = load(c, 'left', a), load(c, 'right', b)
        self.assertEqual(Reader(c, ProbeDevice(c, left, right)).find()['pair'], [6, 7])
        erased, work = flip(c, right, 7)
        self.assertEqual(Reader(c, ProbeDevice(c, left, erased)).find(), {'kind':'negative'})
        self.assertLessEqual(work['payload_cells_written'], 1 + 2 * (n.bit_length() + 1))
        restored, _ = flip(c, erased, 7)
        self.assertEqual(restored['data'], right['data'])
        c2, l2, r2, work = change_relation(c, left, right, 6, 7, 0)
        self.assertEqual(l2['data'], left['data'])
        self.assertEqual(l2['grid'], left['grid'])
        self.assertEqual(Reader(c2, ProbeDevice(c2, l2, r2)).find(), {'kind':'negative'})

    def test_replacement_cache(self):
        c = compile_relation(relation(8, 'successor'), 'relationtree')
        left = load(c, 'left', [0,1,0,0,0,0,0,0])
        r1 = load(c, 'right', [0,0,1,0,0,0,0,0])
        r2 = load(c, 'right', [0,0,0,0,0,0,1,0])
        old = Reader(c, ProbeDevice(c, left, r1))
        self.assertEqual(old.find()['pair'], [2,3])
        fresh = Reader(c, ProbeDevice(c, left, r2), {'left':old.cache['left'], 'right':{}})
        self.assertEqual(fresh.find(), {'kind':'negative'})

    def test_run_promise_and_zero(self):
        c = compile_relation(relation(5, 'successor'), 'runrank', k=1)
        with self.assertRaises(ValueError):
            load(c, 'left', [1,0,1,0,0])
        c0 = compile_relation(relation(1, 'identity'), 'runrank', k=0)
        a = load(c0, 'left', [0])
        b = load(c0, 'right', [0])
        r = Reader(c0, ProbeDevice(c0, a, b))
        self.assertEqual(r.find(), {'kind':'negative'})
        self.assertEqual(len(r.probes), 0)

    def test_explicit_arbitrary_relation(self):
        matrix = [[0,1,0,1],[1,0,0,0],[0,1,0,1],[0,0,1,0]]
        for mode in ('bitmap','edges','relationtree','runrank','rectangles','auto'):
            c=compile_relation(matrix,mode,k=4 if mode=='runrank' else None)
            a,b=load(c,'left',[0,0,1,0]),load(c,'right',[0,0,0,1])
            self.assertEqual(Reader(c,ProbeDevice(c,a,b)).find()['pair'],[3,4])


if __name__ == '__main__':
    unittest.main()
