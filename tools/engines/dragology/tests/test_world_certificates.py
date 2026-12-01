import importlib.util
import itertools
import pathlib
import unittest
from fractions import Fraction as F

ROOT=pathlib.Path(__file__).resolve().parents[1]
def module(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/(name+'.py'))
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
worlds=module('worlds');analyzer=module('analyzer')


class WorldCertificates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data={d['id']:d for d in worlds.all_worlds()}
        cls.reports={name:analyzer.analyze(d) for name,d in cls.data.items()}

    def candidate(self,system,layout):
        return next(c for c in self.reports[system]['candidates'] if c['id']==layout)

    def test_S4_aliases_and_repaired_margin(self):
        bad=self.candidate('permutation_S4_adjacent','two_line')
        good=self.candidate('permutation_S4_adjacent','matrix_rail_6')
        self.assertEqual(bad['objectives']['separated_contexts'],0)
        context=next(c for c in bad['contexts'] if c['source']=='1234' and c['handle']=='h1')
        self.assertEqual(context['anchors']['1234'],context['anchors']['1324'])
        self.assertEqual(context['anchors']['1234'],context['anchors']['1243'])
        self.assertEqual(good['objectives']['separated_contexts'],96)
        self.assertEqual(F(good['delta2']),36)
        self.assertEqual(F(good['margin2']),9)

    def test_S3_alias_count_is_not_S4_count(self):
        c=self.candidate('permutation_S3_adjacent','two_line')
        self.assertEqual(len(c['contexts']),18)
        self.assertEqual(c['objectives']['separated_contexts'],6)

    def test_spatial_reader_bridge_and_depth(self):
        for n in (3,4):
            key=f'permutation_S{n}_adjacent'
            self.assertEqual(self.candidate(key,'two_line')['reader']['parallel_depth'],n-1)
            for layout in ('matrix','wiring'):
                c=self.candidate(key,layout)
                self.assertEqual(c['reader']['parallel_depth'],1)
                calls=[x for x in c['reader']['calls'] if x['family']=='spatial' and x['available']]
                self.assertEqual(len(calls),1)
                for state,value in calls[0]['values'].items():
                    expected=self.data[key]['reader']['answers'][state]
                    self.assertEqual(value,expected if layout=='matrix' else not expected)

    def test_native_matching_survives_auxiliary_drag_rail(self):
        for n,g in itertools.product((3,4),('adjacent','star')):
            key=f'permutation_S{n}_{g}'
            for layout in ('wiring','wiring_rail_2','wiring_rail_6'):
                c=self.candidate(key,layout)
                self.assertEqual(c['native']['status'],'verified')
                self.assertEqual(c['objectives']['ambient_laws'],4)
                for entry in c['native']['states']:
                    p=self.data[key]['models'][entry['state']]
                    self.assertEqual(entry['bijection'],[p.index(i) for i in range(1,n+1)])

    def test_native_matching_groupoid_equations(self):
        perms=list(itertools.permutations(range(4)))
        def compose(a,b):return tuple(b[i] for i in a)
        identity=tuple(range(4))
        for a in perms:
            inv=tuple(a.index(i) for i in range(4))
            self.assertEqual(compose(a,inv),identity)
            self.assertEqual(compose(inv,a),identity)
            self.assertEqual(compose(a,identity),a)
            self.assertEqual(compose(identity,a),a)
            for b in perms:
                for c in perms:
                    self.assertEqual(compose(compose(a,b),c),compose(a,compose(b,c)))

    def test_history_absorption_conflicts_with_separation(self):
        c=self.candidate('permutation_histories','evaluated_endpoint')
        g=self.candidate('permutation_histories','history_sheet_30')
        self.assertEqual(c['objectives']['absorbed_equations'],3)
        self.assertEqual(c['objectives']['separated_contexts'],0)
        self.assertEqual(g['objectives']['absorbed_equations'],0)
        self.assertEqual(g['objectives']['separated_contexts'],6)
        self.assertIn('evaluated_endpoint',self.reports['permutation_histories']['pareto'])

    def test_tree_locality_is_separate_from_separability(self):
        name='independent_tree_rewrites'
        global_=self.candidate(name,'global_tree_layout')
        fixed=self.candidate(name,'fixed_regions')
        repair=self.candidate(name,'local_disambiguated')
        self.assertFalse(global_['squares'][0]['certified'])
        self.assertTrue(fixed['squares'][0]['certified'])
        self.assertEqual(fixed['objectives']['separated_contexts'],0)
        self.assertTrue(repair['squares'][0]['certified'])
        self.assertEqual(repair['objectives']['separated_contexts'],8)
        self.assertEqual(F(repair['margin2']),2025)

    def test_expression_semantic_equality_and_tree_anchor_failure(self):
        bad=self.candidate('expression_rules','naive_tree')
        eq=self.candidate('expression_rules','evaluated_polynomial')
        good=self.candidate('expression_rules','tree_rail_24')
        self.assertEqual(bad['objectives']['separated_contexts'],0)
        self.assertEqual(eq['objectives']['absorbed_equations'],4)
        self.assertEqual(eq['objectives']['ambient_laws'],0)
        self.assertEqual(good['objectives']['separated_contexts'],6)

    def test_zero_multiple_and_unique_view_fibres(self):
        c=self.candidate('coupled_constraint_lifts','witness_retained')
        pair=next(v for v in c['views'] if v['id']=='pair')
        self.assertEqual([q['count'] for q in pair['queries']],[2,0])
        h=self.candidate('permutation_histories','evaluated_endpoint')
        ev=next(v for v in h['views'] if v['id']=='evaluated_permutation')
        self.assertEqual([q['count'] for q in ev['queries']],[2,0])
        syntax=next(v for v in h['views'] if v['id']=='retained_word')
        self.assertTrue(all(len(f['states'])==1 for f in syntax['fibres']))

    def test_complete_continuous_negative_controls(self):
        p=self.candidate('folded_parabola','parabola')
        self.assertEqual(p['reach'],'1/2')
        self.assertFalse(p['medial']['endpoint_included'])
        self.assertTrue(p['cut_locus_closure']['endpoint_included'])
        self.assertEqual(p['queries'][1]['multiplicity'],1)
        self.assertEqual(p['queries'][2]['multiplicity'],2)
        c=self.candidate('circle_and_cover','double_R1')
        self.assertEqual(c['reach'],'1')
        self.assertEqual(c['parameter_fibre'],2)
        self.assertEqual(c['queries'][0]['multiplicity'],'infinity')
        self.assertEqual(self.candidate('corner_v','positive_rays')['reach'],'0')
        self.assertEqual(self.candidate('ordered_pair_polytope','triangle')['reach'],'infinity')


if __name__=='__main__':unittest.main()
