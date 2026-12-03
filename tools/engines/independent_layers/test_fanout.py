import copy
import itertools
import random
import unittest

from fanout import compile_convention, load, ProbeDevice, Reader, flip, change_relation, gray_step


def matrix(n,kind='successor'):
    return [[int(i==j or kind=='successor' and j==i+1) for j in range(n)] for i in range(n)]


class DynamicTests(unittest.TestCase):
    def test_gray_successor_and_predecessor(self):
        for c in range(2049):
            g=c^(c>>1)
            up,p=gray_step(g,c&1,1)
            self.assertEqual(up,(c+1)^((c+1)>>1))
            self.assertEqual(p,(c+1)&1)
            self.assertEqual((g^up).bit_count(),1)
            if c:
                down,p=gray_step(g,c&1,-1)
                self.assertEqual(down,(c-1)^((c-1)>>1))
                self.assertEqual(p,(c-1)&1)

    def test_cold_all_small_rows(self):
        for n in range(1,5):
            rows=list(itertools.product((0,1),repeat=n))
            for kind in ('identity','successor'):
                for h in range(1,max(1,(n-1).bit_length())+1):
                    c=compile_convention(matrix(n,kind),h)
                    for a in rows:
                        for b in rows:
                            l,r=load(c,'left',a),load(c,'right',b)
                            reader=Reader(c,ProbeDevice(c,l,r))
                            out=reader.find()
                            witnesses={(i+1,j+1) for i in range(n) for j in range(n)
                                       if a[i] and b[j] and matrix(n,kind)[i][j]}
                            if witnesses:
                                self.assertIn(tuple(out['pair']),witnesses)
                            else:
                                self.assertEqual(out,{'kind':'negative'})
                            for i in range(1,n+1):
                                for j in range(1,n+1):
                                    self.assertEqual(reader.verify(i,j)['value'],(i,j) in witnesses)

    def test_warm_dense_and_singleton_bounds(self):
        for n in (8,31,64):
            for h in range(1,(n-1).bit_length()+1):
                c=compile_convention(matrix(n),h)
                for b in ([int(i%2==1) for i in range(n)],[int(i==n-1) for i in range(n)]):
                    l0,r=load(c,'left',[0]*n),load(c,'right',b)
                    acquisition=Reader(c,ProbeDevice(c,l0,r))
                    acquisition.acquire_right()
                    for a in ([0]*n,[int(i==n-2) for i in range(n)],[1]*n):
                        l=load(c,'left',a)
                        reader=Reader(c,ProbeDevice(c,l,r),{'left':{},'right':acquisition.cache['right']})
                        reader.prepare_warm()
                        out=reader.find()
                        if any(a[i] and b[j] and matrix(n)[i][j] for i in range(n) for j in range(n)):
                            self.assertEqual(out['kind'],'witness')
                        else:
                            self.assertEqual(out['kind'],'negative')
                        if sum(b)==1:
                            self.assertLessEqual(len(reader.probes),2)
                        if n%2==0 and sum(b)==n//2:
                            self.assertLessEqual(len(reader.probes),c['height']*c['branch'])

    def test_flips_are_canonical_and_counted(self):
        rng=random.Random(13502)
        for n in (1,3,8,17):
            for h in range(1,max(1,(n-1).bit_length())+1):
                c=compile_convention(matrix(n),h)
                for side in ('left','right'):
                    row=[rng.randrange(2) for _ in range(n)]
                    layer=load(c,side,row)
                    for name in range(1,n+1):
                        changed,work=flip(c,layer,name,in_place=False)
                        expected=row[:];expected[name-1]^=1
                        reference=load(c,side,expected)
                        self.assertEqual(changed['data'],reference['data'])
                        self.assertEqual(changed['grid'],reference['grid'])
                        self.assertEqual(changed['update_index'],reference['update_index'])
                        self.assertEqual(changed['metrics']['occupied_grid'],sum(changed['grid']))
                        if side=='left':
                            self.assertLessEqual(work['drawing_bit_writes'],c['height'])
                            self.assertEqual(work['private_counter_steps'],c['height']-1)
                        direct=copy.deepcopy(layer)
                        identity=id(direct)
                        direct,fast=flip(c,direct,name,in_place=True,audit=False)
                        self.assertEqual(id(direct),identity)
                        self.assertEqual(direct['data'],reference['data'])
                        self.assertEqual(fast['snapshot_copy_binary_bits'],0)
                        self.assertEqual(fast['audit_binary_bits_scanned'],0)

    def test_far_compatibility_edit_preserves_left(self):
        n=16
        c=compile_convention(matrix(n),4)
        a=[1]+[0]*(n-1);b=[0]*(n-1)+[1]
        l,r=load(c,'left',a),load(c,'right',b)
        old=Reader(c,ProbeDevice(c,l,r));old.acquire_right()
        self.assertEqual(old.find(),{'kind':'negative'})
        c2,l2,r2,work=change_relation(c,l,r,1,n,1)
        self.assertEqual(l2,l)
        raw={addr:bit for addr,bit in old.cache['right'].items() if addr>=c['tree_cells']}
        new=Reader(c2,ProbeDevice(c2,l2,r2),{'left':{},'right':raw})
        new.prepare_warm()
        self.assertEqual(new.find()['pair'],[1,n])
        self.assertEqual(r2['update_index'],load(c2,'right',b)['update_index'])
        self.assertLessEqual(work['drawing_bit_writes'],c['height'])

    def test_no_unobserved_partner_cache(self):
        c=compile_convention(matrix(4),2)
        reader=Reader(c,ProbeDevice(c,load(c,'left',[0]*4),load(c,'right',[0,1,0,1])))
        with self.assertRaises(ValueError):
            reader.prepare_warm()


if __name__=='__main__':
    unittest.main()
