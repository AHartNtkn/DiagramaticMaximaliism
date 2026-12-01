"""Independent review probes for frame invariance, disks and phase form entries."""
import copy
from fractions import Fraction
from pathlib import Path
from itertools import combinations
import json, random, sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
import checker, exact_core
src=json.loads((base/'inputs/training.json').read_text())
cert=json.loads((base/'certificates/training.json').read_text())
gen=random.Random(84)
def cert_equal(a,b): return checker.canonical(a)==checker.canonical(b)
def run(m):
    a=exact_core.analyze_mesh(m); b=checker.mesh_result(m)
    assert cert_equal(a,b)
    return a
t=0
for m,orig in zip(src['meshes'],cert['meshes']):
    for reflect in (False,True):
        cp=copy.deepcopy(m)
        for face in cp['faces']:
            n=len(face['vertices']); shift=gen.randrange(n)
            for k in ('vertices','angles'):
                v=face[k]
                if reflect:v.reverse()
                v[:]=v[shift:]+v[:shift]
        gen.shuffle(cp['faces'])
        now=run(cp)
        for before,after in zip(orig['loops'],now['loops']):
            h=Fraction(before['holonomy'])
            want= -h if reflect and before['kind']=='strip' else h
            assert Fraction(after['holonomy'])==want%2
            assert before['nonzero_homology']==after['nonzero_homology']
        assert now['vertices']==orig['vertices']
        t+=1
print('cyclic rechart and reflected orientations of training meshes',t)
m=src['meshes'][2]
def accepts(f,data):
    try: return f(data)['loops'][0]
    except ValueError: return False
good,bad=0,0
for k in range(1,len(m['vertices'])):
    for vs in combinations(m['vertices'],k):
        copy_m=dict(m,loops=[dict(id='subset',kind='dual_boundary',vertices=list(vs))])
        a,b=accepts(exact_core.analyze_mesh,copy_m),accepts(checker.mesh_result,copy_m)
        assert cert_equal(a,b)
        if a:
            good+=1
            assert Fraction(a['holonomy'])==Fraction(k,2)%2
        else:bad+=1
print('nonempty proper cube dual selections',good,'valid',bad,'rejected')
for m,orig in zip(src['maps'],cert['maps']):
    cp=copy.deepcopy(m)
    if cp['dimension']==4:
        # Test all 16 basis pairs, including diagonal and reversed pairs.
        vectors=[['1' if j==i else '0' for j in range(4)] for i in range(4)]
        cp['pairs']=[dict(u=u,v=v) for u in vectors for v in vectors]
        a=exact_core.analyze_map(cp);b=checker.map_result(cp)
        assert cert_equal(a,b)
        assert [pair['after'] for pair in a['pairings']]==sum(a['pullback'],[])
    else:
        # Read the same cyclic polygon starting at every different vertex.
        for _ in m['polygon']:
            p=cp['polygon'];p[:]=p[1:]+p[:1]
            a=exact_core.analyze_map(cp);b=checker.map_result(cp)
            assert cert_equal(a,b)
            assert a['areas']==orig['areas']
print('all existing planar polygon start positions and all basis pairings of three 4D maps passed')
