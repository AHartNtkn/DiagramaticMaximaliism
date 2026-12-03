import copy
import random
import unittest
from engine import Instance, Solver
from fixtures import mixed, homogeneous, flag_comb, pair
from structure import compile_ruler, CutIndex, verify_ruler

class StructuralTests(unittest.TestCase):
    def test_strict_mixed_and_direct(self):
        for raw in [mixed(n) for n in (1,2,4,32)] + [homogeneous(12),flag_comb(12)]:
            instance=Instance.from_dict(raw)
            model=compile_ruler(instance)
            self.assertIsNotNone(model)
            self.assertTrue(verify_ruler(instance,model))
            solver=Solver(instance)
            for t in range(model.cut_count):
                assignment=model.assignment(t)
                for bag in instance.nodes.values():
                    self.assertIn(tuple(assignment[v] for v in bag.variables),bag.rows)
            index=CutIndex(model)
            self.assertEqual(index.count(),model.cut_count)
            self.assertEqual(set(model.variables),set(instance.variables))

    def test_edits_domains_and_withdrawals(self):
        rng=random.Random(134)
        for raw in (mixed(4),flag_comb(3),homogeneous(4)):
            instance=Instance.from_dict(raw)
            model=compile_ruler(instance)
            index=CutIndex(model)
            solver=Solver(instance)
            for _ in range(150):
                var=rng.choice(instance.variables)
                bit=rng.choice([None,0,1])
                index.set_commitment(var,bit)
                solver.set_commitment(var,bit)
                self.assertEqual(bool(index.count()),solver.feasible())
                for v in instance.variables:
                    self.assertEqual(index.domain(v),solver.domain(v))
                expected=[t for t in range(model.cut_count) if all(model.value(v,t)==b for v,b in index.commitments.items())]
                self.assertEqual(index.count(),len(expected))
                self.assertEqual(index.first(),min(expected) if expected else None)
                self.assertEqual(index.last(),max(expected) if expected else None)

    def test_source_mutations_destroy_claim(self):
        for n in (1,2,4):
            for i in range(n):
                for offset,row in ((0,'011'),(1,'101')):
                    raw=mixed(n)
                    raw['nodes'][2*i+offset]['rows']=raw['nodes'][2*i+offset]['rows']+[row]
                    solver=Solver(Instance.from_dict(raw))
                    solver.set_commitment('x0',0)
                    solver.set_commitment(f'x{n}',1)
                    self.assertTrue(solver.feasible())

    def test_predefined_pair_and_mutation(self):
        for changed in (False,True):
            solver=Solver(Instance.from_dict(pair(changed)))
            self.assertEqual(solver.domain('x'),(0,1))
            solver.set_commitment('w',1)
            self.assertEqual(solver.domain('x'),(0,1) if changed else (0,))
            solver.set_commitment('x',1)
            self.assertEqual(solver.feasible(),changed)

    def test_transport(self):
        rng=random.Random(5134)
        original=mixed(9)
        ins=Instance.from_dict(original)
        names=list(ins.variables)
        shuffled=names[:];rng.shuffle(shuffled)
        rename={a:'v_'+str(i) for i,a in enumerate(shuffled)}
        nodes=[]
        node_map={u:'n_'+str(i) for i,u in enumerate(reversed(list(ins.nodes)))}
        for bag in original['nodes']:
            perm=list(range(3));rng.shuffle(perm)
            rows=[''.join(r[j] for j in perm) for r in bag['rows']]
            rng.shuffle(rows)
            nodes.append({'id':node_map[bag['id']],'vars':[rename[bag['vars'][j]] for j in perm],'rows':rows})
        rng.shuffle(nodes)
        transformed={'nodes':nodes,'edges':[[node_map[u],node_map[v]] for u,v in reversed(original['edges'])]}
        model=compile_ruler(Instance.from_dict(transformed))
        self.assertIsNotNone(model)
        a=CutIndex(compile_ruler(ins));b=CutIndex(model)
        for v,bit in [('x0',0),('x9',1),('x0',None),('y4',0)]:
            a.set_commitment(v,bit);b.set_commitment(rename[v],bit)
            self.assertEqual(a.count(),b.count())
            for name in ins.variables:
                self.assertEqual(a.domain(name),b.domain(rename[name]))

    def test_high_degree_discovery_does_not_expand_incidence_lists(self):
        # A guarded sequence raises if discovery scans a long incidence list.
        # len() is constant; private-elimination candidates need at most 2 ids.
        class BoundedIteration(tuple):
            def __iter__(self):
                if len(self)>2:
                    raise AssertionError('unbounded incidence scan in local rewrite')
                return super().__iter__()
        raw={'nodes':[{'id':'O','vars':['c','a','b'],'rows':['001','010','100','111']}], 'edges':[]}
        for i in range(80):
            raw['nodes'].append({'id':str(i),'vars':['a','b',f'd{i}'],'rows':['000','100','110','111']})
            raw['edges'].append(['O',str(i)])
        ins=Instance.from_dict(raw)
        ins.members={v:BoundedIteration(us) for v,us in ins.members.items()}
        counters={}
        self.assertIsNone(compile_ruler(ins,counters))
        self.assertGreater(counters['table_bit_inspections'],0)
        self.assertGreater(counters['mark_inspections'],0)

    def test_source_checker_rejects_false_elimination_annotation(self):
        instance=Instance.from_dict(mixed(2))
        model=compile_ruler(instance)
        bad=copy.deepcopy(model)
        bad.proof['groups'][0]['eliminated']='unknown_name'
        self.assertFalse(verify_ruler(instance,bad))
        bad=copy.deepcopy(model)
        bad.proof['groups'][0]['eliminated']=model.states[0]
        self.assertFalse(verify_ruler(instance,bad))

    def test_logarithmic_records(self):
        index=CutIndex(compile_ruler(Instance.from_dict(mixed(256))))
        index.set_commitment('x0',0)
        self.assertEqual(index.count(),1)
        self.assertLess(index.last_update_stats['affected_records'],100)
        self.assertLess(index.last_update_stats['mark_inspections'],500)

if __name__=='__main__':
    unittest.main()
