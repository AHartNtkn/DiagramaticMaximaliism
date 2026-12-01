"""Transport exact controls through finite reindexings and rational basis changes."""
import copy
import json
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as Q
from pathlib import Path

import checker
import engine


HERE = Path(__file__).resolve().parent


def by_id(rows):
    return {r['id']: r for r in rows}


def take(values, new_to_old):
    return [values[i] for i in new_to_old]


def rectangle(values, rows, cols):
    return [take(values[i], cols) for i in rows]


def vecmask(mask, new_to_old):
    return sum(1 << old for i, old in enumerate(new_to_old) if mask & (1 << i))


def table_reindex(table, rows, cols, outputs):
    return [[outputs.index(table[i][j]) for j in cols] for i in rows]


def permutation(rng, n):
    perm = list(range(n))
    if rng is not None and n > 1:
        while perm == list(range(n)):
            rng.shuffle(perm)
    return perm


def reindexed(original, seed=None):
    """First transport slots, then independently reorder top-level record lists."""
    data = copy.deepcopy(original)
    rng = None if seed is None else random.Random(seed)
    mappings = {}
    def perm(r, key):
        order = permutation(rng, len(r[key]))
        mappings[r['id'],key] = order
        r[key] = take(r[key],order)
        return order

    for r in data['relations']:
        r['matrix'] = rectangle(r['matrix'],perm(r,'left'),perm(r,'right'))
    for r in data['operations']:
        g = perm(r,'elements')
        r['table'] = table_reindex(r['table'],g,g,g)
    for r in data['actions']:
        pts = perm(r,'points')
        r['table'] = table_reindex(r['table'],mappings[r['operation'],'elements'],pts,pts)
    for r in data['algebras']:
        basis = perm(r,'basis')
        group = mappings[r['operation'],'elements']
        perm(r,'roots')
        for key in ['unit','primitive']:
            r[key] = take(r[key],basis)
        for key in ['roots','root_polynomial']:
            r[key] = [take(v,basis) for v in r[key]]
        r['product'] = [[take(r['product'][i][j],basis) for j in basis] for i in basis]
        r['matrices'] = [rectangle(r['matrices'][g],basis,basis) for g in group]
    raw_pairs = by_id(data['pairings'])
    for r in data['pairings']:
        group = mappings[r['operation'],'elements']
        rows,cols = perm(r,'rows'),perm(r,'cols')
        r['values'] = rectangle(r['values'],rows,cols)
        r['weights'] = take(r['weights'],cols)
        r['class_map'] = [cols.index(r['class_map'][g]) for g in group]
        r['representations'] = [take(r['representations'][i],group) for i in rows]
        perm(r,'samples')
        for sample in r['samples']:
            sample['values'] = take(sample['values'],cols)
    for r in data['linear_maps']:
        s,t = r['source'],r['target']
        r['matrix'] = rectangle(r['matrix'],mappings[t,'cols'],mappings[s,'cols'])
        gs,gt = (mappings[raw_pairs[x]['operation'],'elements'] for x in (s,t))
        r['embedding'] = [gs.index(r['embedding'][i]) for i in gt]
    for r in data['maps']:
        x,y = (mappings[r[key],'left'] for key in ('source','target'))
        r['table'] = [y.index(r['table'][i]) for i in x]
    for key in data:
        if key != 'version':
            data[key] = take(data[key],permutation(rng,len(data[key])))
    return data,mappings


def replace_names(value, lookup):
    if isinstance(value, dict):
        return {k:replace_names(v,lookup) for k,v in value.items()}
    if isinstance(value, list):
        return [replace_names(v,lookup) for v in value]
    if isinstance(value, str):
        if value in lookup:
            return lookup[value]
        prefix,sep,tail = value.rpartition('/')
        if sep and prefix in lookup:
            return lookup[prefix]+'/'+tail
    return value


def freeze(value):
    return json.dumps(value, sort_keys=True, separators=(',',':'), ensure_ascii=True)


def inverse_values(values, perm):
    return take(values,[perm.index(i) for i in range(len(perm))])


def inverse_rect(values, rows, cols):
    return [inverse_values(row,cols) for row in inverse_values(values,rows)]


def coordinates(matrix, v):
    return [sum(a*Q(b) for a,b in zip(row,v)) for row in matrix]


def spans(rows):
    """Canonical row span over Q, independent of row order and basis choice."""
    reduced = [list(map(Q,row)) for row in rows]
    lead = 0
    for j in range(len(reduced[0]) if reduced else 0):
        pivot = next((i for i in range(lead,len(reduced)) if reduced[i][j]),None)
        if pivot is None:
            continue
        reduced[lead],reduced[pivot] = reduced[pivot],reduced[lead]
        row = [x/reduced[lead][j] for x in reduced[lead]]
        reduced[lead] = row
        for i,v in enumerate(reduced):
            if i != lead:
                reduced[i] = [x-v[j]*y for x,y in zip(v,row)]
        lead += 1
    return [[str(x) for x in row] for row in reduced[:lead]]


def normalize(raw, result, orders, basis_changes=None):
    """Map all indexed mathematical results back into the original enumerations."""
    basis_changes = basis_changes or {}
    original = {key:by_id(value) for key,value in raw.items() if key != 'version'}
    view = {}
    def record(section, r, value):
        view[section,r['id']] = value
    def gperm(oid):
        return orders[oid,'elements']
    def alg_coords(a, v):
        v = inverse_values(v,orders[a,'basis'])
        if a in basis_changes:
            return list(map(str,coordinates(basis_changes[a],v)))
        return v
    for r in result['relations']:
        x,y = orders[r['id'],'left'],orders[r['id'],'right']
        points = [(vecmask(a,x),vecmask(b,y)) for a,b in r['concepts']]
        record('relations',r,(sorted(points),sorted((points[i],points[j]) for i,j in r['covers'])))
    for r in result['topologies']:
        x = orders[r['id'],'left']
        data = {k:sorted(vecmask(u,x) for u in r[k]) for k in ['opens','closed','quotient']}
        data['order'] = inverse_values([vecmask(u,x) for u in r['order']],x)
        data['valid'] = r['valid']
        record('topologies',r,data)
    for r in result['groups']:
        g = gperm(r['id'])
        remap = lambda p: inverse_values([g[i] for i in p],g)
        data = {k:sorted(vecmask(m,g) for m in r[k]) for k in ['subgroups','normal','characteristic']}
        data.update(valid=r['valid'],identity=g[r['identity']],inverses=remap(r['inverses']),
                    conjugations=inverse_values([remap(p) for p in r['conjugations']],g),
                    automorphisms=sorted(remap(p) for p in r['automorphisms']),
                    orbits=sorted(sorted(vecmask(m,g) for m in orbit) for orbit in r['orbits']))
        data['quotients'] = {}
        for quotient in r['quotients']:
            cosets = [vecmask(m,g) for m in quotient['cosets']]
            data['quotients'][vecmask(quotient['kernel'],g)] = sorted(
                (a,b,cosets[quotient['table'][i][j]]) for i,a in enumerate(cosets)
                for j,b in enumerate(cosets))
        record('groups',r,data)
    for r in result['actions']:
        p = orders[r['id'],'points']
        g = gperm(original['actions'][r['id']]['operation'])
        record('actions',r,(r['valid'],sorted(vecmask(u,p) for u in r['orbits']),
                            inverse_values([vecmask(m,p) for m in r['fixed']],g)))
    for r in result['algebras']:
        a = r['id']
        g = gperm(original['algebras'][a]['operation'])
        roots = orders[a,'roots']
        root_moves = [inverse_values([roots[i] for i in row],roots) for row in r['root_permutations']]
        fixed = {}
        for space in r['fixed_spaces']:
            factors = sorted((vecmask(m,roots),[alg_coords(a,v) for v in poly])
                             for m,poly in zip(space['root_orbits'],space['factors']))
            fixed[vecmask(space['subgroup'],g)] = (
                spans([alg_coords(a,v) for v in space['basis']]),space['degree'],
                vecmask(space['pointwise_stabilizer'],g),vecmask(space['setwise_stabilizer'],g),
                space['normal'],factors)
        record('algebras',r,(r['primitive_polynomial'],fixed,inverse_values(root_moves,g)))
    for r in result['pairings']:
        a = r['id']
        rows,cols = orders[a,'rows'],orders[a,'cols']
        g = gperm(original['pairings'][a]['operation'])
        data = {k:r[k] for k in ['orthonormal','complete','characters']}
        data.update(row_gram=inverse_rect(r['row_gram'],rows,rows),
                    column_gram=inverse_rect(r['column_gram'],cols,cols),
                    idempotents=inverse_rect(r['central_idempotents'],rows,g),
                    samples={s['id']:(inverse_values(s['coefficients'],rows),
                             inverse_values(s['reconstruction'],cols),
                             s['residual_norm'],s['permutation_character']) for s in r['samples']})
        record('pairings',r,data)
    for r in result['linear_maps']:
        m = original['linear_maps'][r['id']]
        s,t = m['source'],m['target']
        record('linear_maps',r,(r['restriction_valid'],r['reciprocity'],
             inverse_rect(r['adjoint'],orders[s,'cols'],orders[t,'cols']),
             inverse_rect(r['coefficients'],orders[t,'rows'],orders[s,'rows'])))
    top = by_id(result['topologies'])
    for r in result['maps']:
        m = original['maps'][r['id']]
        x,y = orders[m['source'],'left'],orders[m['target'],'left']
        pairs = sorted((vecmask(u,y),vecmask(v,x)) for u,v in zip(top[m['target']]['opens'],r['preimages']))
        # Multiple failures can exchange first-lexicographic position. These fixtures
        # have exactly one bad target open and one violated ordered pair.
        bad_v = None if r['bad_open'] is None else vecmask(r['bad_open'],y)
        bad_pair = None if r['bad_order'] is None else take(x,r['bad_order'])
        record('maps',r,(pairs,r['continuous'],r['monotone'],r['quotient_map'],
                          sorted(vecmask(m,y) for m in r['quotient_opens']),bad_v,bad_pair))
    spatial = by_id(result['spatial'])
    for task in result['tasks']:
        parent,variant = task['id'].rsplit('/',1)
        if variant == 'gram':
            perm = orders[parent,'rows']
            width = len(task['a'])//(len(perm)**2)
        elif variant == 'order':
            m = original['maps'][parent]
            perm = orders[m['source'],'left']
            width = 1
        else:
            perm = gperm(parent)
            variant = str(vecmask(int(variant),perm))
            width = 1
        n = len(perm)
        def task_values(key):
            cells = task[key]
            return inverse_rect([[cells[(i*n+j)*width:(i*n+j+1)*width] for j in range(n)]
                                 for i in range(n)],perm,perm)
        geom = spatial[task['id']]
        metrics = [{k:v for k,v in layout.items() if k not in ['points','rectangles','values']}
                   for layout in geom['layouts']]
        view['tasks',parent+'/'+variant] = (task['kind'],task_values('a'),task_values('b'),
                                            geom['truth'],metrics,geom['frontier'])
    view['ledger',0] = result['ledger']
    return view


def isolated(raw, cert):
    with tempfile.TemporaryDirectory() as tmp:
        paths = [Path(tmp)/f'{name}.json' for name in ('raw','cert')]
        for p,doc in zip(paths,(raw,cert)):
            p.write_text(freeze(doc),encoding='utf8')
        run = subprocess.run([sys.executable,'-I',str(HERE/'checker.py'),*map(str,paths)],
                             capture_output=True,text=True)
        if run.returncode:
            raise AssertionError(run.stderr)
        return json.loads(run.stdout)['valid']


def shear(n, sign):
    matrix = [[Q(i==j) for j in range(n)] for i in range(n)]
    matrix[0][1] = Q(sign,2)
    return matrix


def conjugate_matrix(matrix, old_from_new, new_from_old):
    columns = [coordinates(new_from_old,coordinates(matrix,v)) for v in zip(*old_from_new)]
    return [list(r) for r in zip(*columns)]


def shear_algebra(a):
    n = len(a['basis'])
    p,pinv = shear(n,1),shear(n,-1)
    basis = list(zip(*p))
    def newcoords(v):
        return list(map(str,coordinates(pinv,v)))
    def multiply(v,w):
        return [sum(v[i]*w[j]*Q(a['product'][i][j][k]) for i in range(n) for j in range(n))
                for k in range(n)]
    product = [[newcoords(multiply(v,w)) for w in basis] for v in basis]
    a['product'] = product
    a['matrices'] = [[[str(x) for x in row] for row in conjugate_matrix(
                       [[Q(x) for x in row] for row in m],p,pinv)] for m in a['matrices']]
    for key in ['primitive','unit']:
        a[key] = newcoords(a[key])
    for key in ['roots','root_polynomial']:
        a[key] = [newcoords(v) for v in a[key]]
    return p


class InvarianceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = json.loads((HERE/'fixtures'/'controls.json').read_text())
        cls.cert = engine.synthesize(cls.raw)
        _,cls.identity = reindexed(cls.raw)
        cls.expected = normalize(cls.raw,cls.cert['results'],cls.identity)

    def test_every_identifier_opaque(self):
        def names(v):
            if isinstance(v,dict):
                for child in v.values(): yield from names(child)
            elif isinstance(v,list):
                for child in v: yield from names(child)
            elif isinstance(v,str) and v.startswith('n') and v[1:].isdigit():
                yield v
        lookup = {s:f'λ/"\n{index}∑/gram' for index,s in enumerate(sorted(set(names(self.raw))))}
        renamed = replace_names(self.raw,lookup)
        cert = engine.synthesize(renamed)
        self.assertTrue(isolated(renamed,cert))
        self.assertEqual(cert['results'],replace_names(self.cert['results'],lookup))
        self.assertNotEqual(cert['input_sha256'],self.cert['input_sha256'])

    def test_reenumeration(self):
        for seed in [19,221,2069]:
            with self.subTest(seed=seed):
                moved,orders = reindexed(self.raw,seed)
                cert = engine.synthesize(moved)
                self.assertTrue(isolated(moved,cert))
                measured = normalize(moved,cert['results'],orders)
                self.assertEqual(set(self.expected),set(measured))
                for key,value in self.expected.items():
                    self.assertEqual(value,measured[key],key)

    def test_rational_basis_changes(self):
        raw = copy.deepcopy(self.raw)
        a = raw['algebras'][0]
        change = shear_algebra(a)
        self.assertNotEqual(a['matrices'],self.raw['algebras'][0]['matrices'])
        p = raw['pairings'][0]
        rep = p['representations'][2]
        for i,mat in enumerate(rep):
            # Rational-entry standard representation. Apply similarity in Q.
            coefficients = [[Q(cell[0]) for cell in row] for row in mat]
            self.assertTrue(all(cell[1:] == ['0','0','0'] for row in mat for cell in row))
            transformed = conjugate_matrix(coefficients,shear(2,1),shear(2,-1))
            rep[i] = [[[str(x),'0','0','0'] for x in row] for row in transformed]
        self.assertNotEqual(rep,self.raw['pairings'][0]['representations'][2])
        cert = engine.synthesize(raw)
        self.assertTrue(isolated(raw,cert))
        self.assertEqual(self.expected,normalize(raw,cert['results'],self.identity,{a['id']:change}))
        self.assertEqual(self.cert['results']['pairings'],cert['results']['pairings'])
        self.assertNotEqual(self.cert['results']['algebras'][0]['fixed_spaces'],
                            cert['results']['algebras'][0]['fixed_spaces'])

    def test_quotient_actions_on_normal_fixed_fields(self):
        fields = by_id(self.cert['results']['algebras'])
        groups = by_id(self.cert['results']['groups'])
        for raw in self.raw['algebras']:
            field = fields[raw['id']]
            group = groups[raw['operation']]
            matrices = [[[Q(x) for x in row] for row in matrix] for matrix in raw['matrices']]
            normal_spaces = {s['subgroup']:s for s in field['fixed_spaces'] if s['normal']}
            self.assertEqual(set(normal_spaces),{q['kernel'] for q in group['quotients']})
            for q in group['quotients']:
                space = normal_spaces[q['kernel']]
                basis = space['basis']
                self.assertEqual(space['pointwise_stabilizer'],q['kernel'])
                self.assertEqual(space['setwise_stabilizer'],(1 << len(matrices))-1)
                cosets = [[i for i in range(len(matrices)) if mask & (1<<i)] for mask in q['cosets']]
                images = []
                for members in cosets:
                    common = [coordinates(matrices[members[0]],v) for v in basis]
                    self.assertEqual(spans(common),basis)
                    for g in members:
                        self.assertEqual([coordinates(matrices[g],v) for v in basis],common)
                    images.append(common)
                self.assertEqual(len(set(freeze([[str(x) for x in row] for row in image])
                                         for image in images)),len(cosets))
                for i,left in enumerate(cosets):
                    for j,_ in enumerate(cosets):
                        expected = images[q['table'][i][j]]
                        for g in left:
                            self.assertEqual([coordinates(matrices[g],v) for v in images[j]],
                                             expected)

    def test_one_subgroup_membership_changes_the_query(self):
        groups = by_id(self.cert['results']['groups'])
        spatial = by_id(self.cert['results']['spatial'])
        s3 = groups['n0030']
        self.assertEqual((1^9).bit_count(),1)
        for subgroup,normal in [(1,True),(9,False)]:
            self.assertIn(subgroup,s3['subgroups'])
            self.assertEqual(subgroup in s3['normal'],normal)
            picture = spatial['n0030/'+str(subgroup)]
            self.assertEqual(picture['truth'],normal)
            reflected = next(x for x in picture['layouts'] if x['native']=='reflection')
            points = {(Q(x),Q(y)) for x,y in reflected['points']}
            self.assertEqual(points == {(-x,y) for x,y in points},normal)
        v4 = groups['n0010']
        self.assertEqual(v4['normal'],v4['subgroups'])
        self.assertEqual(v4['characteristic'],[1,15])
        self.assertEqual(s3['characteristic'],[1,7,63])

    def test_one_pairing_entry_changes_gram_geometry(self):
        raw = copy.deepcopy(self.raw)
        p = raw['pairings'][0]
        p['values'][0][0][0] = '2'
        cert = engine.synthesize(raw)
        self.assertTrue(isolated(raw,cert))
        before,after = (c['results']['pairings'][0] for c in (self.cert,cert))
        self.assertTrue(before['characters'] and before['orthonormal'])
        self.assertFalse(after['characters'] or after['orthonormal'])
        self.assertEqual(after['row_gram'][0][0],['3/2','0','0','0'])
        self.assertEqual(after['central_idempotents'],[])
        self.assertFalse(by_id(cert['results']['spatial'])[p['id']+'/gram']['truth'])
        stale = copy.deepcopy(self.cert)
        stale['input_sha256'] = cert['input_sha256']
        with self.assertRaisesRegex(ValueError,'certificate mismatch'):
            checker.check(raw,stale)

    def test_one_map_entry_changes_continuity(self):
        raw = copy.deepcopy(self.raw)
        m = raw['maps'][0]
        m['table'][0] = 0
        self.assertEqual(m['table'],raw['maps'][1]['table'])
        cert = engine.synthesize(raw)
        self.assertTrue(isolated(raw,cert))
        before,after = (c['results']['maps'][0] for c in (self.cert,cert))
        self.assertEqual((before['continuous'],before['monotone'],before['bad_open'],
                          before['bad_order']),(True,True,None,None))
        self.assertEqual((after['continuous'],after['monotone'],after['bad_open'],
                          after['bad_order']),(False,False,3,[0,3]))
        for c,truth in [(self.cert,True),(cert,False)]:
            picture = by_id(c['results']['spatial'])[m['id']+'/order']
            layout = next(x for x in picture['layouts'] if x['native'] == 'enclosure')
            rects = [tuple(map(Q,z)) for z in layout['rectangles']]
            contained = all(any(l<=Q(x)<=r and b<=Q(y)<=t for l,b,r,t in rects)
                            for x,y in layout['points'])
            self.assertEqual((picture['truth'],contained),(truth,truth))
        stale = copy.deepcopy(self.cert)
        stale['input_sha256'] = cert['input_sha256']
        with self.assertRaisesRegex(ValueError,'certificate mismatch'):
            checker.check(raw,stale)

    def test_forged_single_cells(self):
        cases = [
            (('algebras',0,'fixed_spaces',0,'basis',0,0),'17'),
            (('algebras',1,'fixed_spaces',0,'factors',0,0,0),'17'),
            (('groups',1,'subgroups',0),0),
            (('pairings',0,'row_gram',0,0,0),'17'),
            (('pairings',0,'central_idempotents',0,0,0),'17'),
            (('linear_maps',1,'adjoint',0,0,0),'17'),
            (('maps',1,'bad_order',1),1),
            (('spatial',0,'layouts',2,'points',0,0),'17'),
            (('spatial',0,'layouts',0,'parallel'),17),
            (('ledger',0,'tier'),'U'),
        ]
        for path,value in cases:
            with self.subTest(path=path):
                altered = copy.deepcopy(self.cert)
                slot = altered['results']
                for key in path[:-1]:
                    slot = slot[key]
                self.assertNotEqual(slot[path[-1]],value)
                slot[path[-1]] = value
                with self.assertRaisesRegex(ValueError,'certificate mismatch in '+path[0]):
                    checker.check(self.raw,altered)


if __name__ == '__main__':
    unittest.main()
