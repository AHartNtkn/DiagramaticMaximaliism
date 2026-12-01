"""Concrete enumeration is a regression oracle, never the induction proof."""
from itertools import combinations, product
import importlib.util
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("q68_instance_synth",ROOT/"synth.py")
synth=importlib.util.module_from_spec(spec)
spec.loader.exec_module(synth)


class ConcreteInstanceTests(unittest.TestCase):
    def test_square_shell_bijection_and_neighbors_one_to_twelve(self):
        for n in range(1,13):
            old=set(product(range(n),repeat=2))
            new=set(product(range(n+1),repeat=2))
            shell=[(n,t) if t<n else (2*n-t,n) for t in range(2*n+1)]
            self.assertEqual(set(shell),new-old)
            self.assertEqual(len(shell),len(set(shell)))
            self.assertTrue(all(abs(a-c)+abs(b-d)==1 for (a,b),(c,d) in zip(shell,shell[1:])))
            self.assertEqual(sum(2*k-1 for k in range(1,n+1)),len(old))

    def test_non_square_affine_shell_disjoint_complete(self):
        for n in range(1,13):
            w,h=3*n+2,2*n+1
            old=set(product(range(w),range(h)))
            right=set(product(range(w,w+3),range(h)))
            top=set(product(range(w+3),range(h,h+2)))
            self.assertFalse(old&right or old&top or right&top)
            self.assertEqual(old|right|top,set(product(range(w+3),range(h+2))))

    def test_even_residue_growth_replaces_exactly_the_wrap(self):
        for n in range(1,13):
            m=2*n
            old={(i,(i+1)%m) for i in range(m)}
            new={(i,(i+1)%(m+2)) for i in range(m+2)}
            self.assertEqual(old-new,{(m-1,0)})
            self.assertEqual(new-old,{(m-1,m),(m,m+1),(m+1,0)})
            self.assertTrue(all(((a+b)%m+c)%m==(a+(b+c)%m)%m
                                for a,b,c in product(range(m),repeat=3)))

    def test_cartesian_cube_counts_and_embedding_to_twelve(self):
        for n in range(1,13):
            vertices=list(range(1<<n))
            edges={(x,x^(1<<d)) for x in vertices for d in range(n) if not (x&(1<<d))}
            count=synth.schematic_counts("cube",{"dimension":[1,0]},n)
            self.assertEqual(len(vertices),count["vertices"])
            self.assertEqual(len(edges),count["edges"])
            self.assertTrue(all((x^y).bit_count()==1 for x,y in edges))
            self.assertTrue(all(x<(1<<(n+1)) for x in vertices))

    def test_path_swaps_enumeration_and_hamming_isometry(self):
        for east in range(1,13):
            north=2
            words=[]
            for positions in combinations(range(east+north),east):
                p=set(positions)
                words.append(tuple(0 if i in p else 1 for i in range(east+north)))
            index={w:i for i,w in enumerate(words)}
            edges=set()
            coordinates=[]
            for i,w in enumerate(words):
                seen_e=0;heights=[]
                for symbol in w:
                    if symbol==0:
                        seen_e+=1
                    else:
                        heights.append(seen_e)
                coordinates.append(tuple(int(x<heights[y]) for y in range(north) for x in range(east)))
                for k in range(len(w)-1):
                    if w[k]!=w[k+1]:
                        v=list(w);v[k],v[k+1]=v[k+1],v[k]
                        edges.add(tuple(sorted((i,index[tuple(v)]))))
            expected=synth.schematic_counts("path_swaps",{"east":[1,0],"north":[0,2]},east)
            self.assertEqual(len(words),expected["vertices"])
            self.assertEqual(len(edges),expected["edges"])
            adjacent=[set() for _ in words]
            for a,b in edges:
                adjacent[a].add(b);adjacent[b].add(a)
                self.assertEqual(sum(x!=y for x,y in zip(coordinates[a],coordinates[b])),1)
            for start in range(len(words)):
                distances={start:0};front=[start]
                for a in front:
                    for b in adjacent[a]:
                        if b not in distances:
                            distances[b]=distances[a]+1;front.append(b)
                for target in range(len(words)):
                    hamming=sum(x!=y for x,y in zip(coordinates[start],coordinates[target]))
                    self.assertEqual(distances[target],hamming)

    def test_moser_and_polynomial_counterexamples(self):
        from math import comb
        actual=[1+comb(n,2)+comb(n,4) for n in range(1,7)]
        self.assertEqual(actual,[1,2,4,8,16,31])
        vals=[(n-1)*(n-2)*(n-3)*(n-4) for n in range(1,6)]
        self.assertEqual(vals,[0,0,0,0,24])


if __name__=="__main__":
    unittest.main()
