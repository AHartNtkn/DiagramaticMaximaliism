import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parent


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location('isolated_q63_checker_for_test',ROOT/'checker.py')
        cls.v=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.v)
        spec=importlib.util.spec_from_file_location('protocol_producer_for_test',ROOT/'protocol.py')
        cls.p=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.p)
        cls.data=json.loads((ROOT/'reports'/'training.json').read_text())

    def rejected(self,mutation):
        c=copy.deepcopy(self.data);mutation(c)
        with self.assertRaises((ValueError,TypeError,KeyError,IndexError)):
            self.v.verify_bundle(c)

    def test_integrated_bundle(self):
        r=self.v.verify_bundle(self.data)
        self.assertEqual(r['status'],'VERIFIED')
        self.assertEqual(len(r['comparisons']),7)

    def test_checker_copied_alone_under_I(self):
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d);shutil.copy2(ROOT/'checker.py',dest/'checker.py')
            shutil.copy2(ROOT/'reports'/'training.json',dest/'input.json')
            result=subprocess.run([sys.executable,'-I',str(dest/'checker.py'),str(dest/'input.json')],cwd=d,text=True,capture_output=True)
            self.assertEqual(result.returncode,0,result.stderr)
            report=json.loads(result.stdout)
            self.assertTrue(report['isolated_mode']);self.assertEqual(report['sibling_imports'],[])

    def test_checker_has_no_nonstdlib_imports(self):
        import ast
        tree=ast.parse((ROOT/'checker.py').read_text())
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                for item in node.names:self.assertIn(item.name.split('.')[0],sys.stdlib_module_names)
            if isinstance(node,ast.ImportFrom):
                self.assertEqual(node.level,0);self.assertIn(node.module.split('.')[0],sys.stdlib_module_names)

    def test_forged_pareto_cost_even_with_updated_frontier(self):
        def mutate(c):
            comp=c['comparisons'][0];comp['candidates'][0]['costs'][0]=0
            comp['frontier']=self.p.pareto(comp['candidates'])
        self.rejected(mutate)

    def test_forged_pareto_law(self):
        self.rejected(lambda c:c['comparisons'][0]['candidates'][0]['laws'].append('fabricated_absorption'))

    def test_forged_symmetry_source(self):
        self.rejected(lambda c:c['comparisons'][0]['candidates'][0]['symmetries'].pop())

    def test_forged_levi_bridge(self):
        self.rejected(lambda c:c['levi_bridge']['point_vertices'].__setitem__(0,c['levi_bridge']['block_vertices'][0]))

    def test_forged_reader_geometry(self):
        self.rejected(lambda c:c['readers'][0]['workloads'][0]['model']['scalar_probes'][0].__setitem__(0,'999'))

    def test_forged_reader_optimum(self):
        self.rejected(lambda c:c['readers'][0]['workloads'][0]['result']['reader'].__setitem__('scalar',1))

    def test_forged_reader_boolean_cost(self):
        self.rejected(lambda c:c['readers'][0]['workloads'][0]['result']['reader'].__setitem__('scalar_plus_spatial',True))

    def test_forged_spatial_lift(self):
        self.rejected(lambda c:c['spatial_graphs'][0]['points'][2].__setitem__(2,0))

    def test_forged_spatial_boolean_coordinate(self):
        self.rejected(lambda c:c['spatial_graphs'][0]['points'][0].__setitem__(0,False))

    def test_forged_motion_sign_certificate(self):
        self.rejected(lambda c:c['fano_motion']['positive_polynomials']['apex_outside']['bernstein_coefficients'].__setitem__(0,'-1'))

    def test_forged_motion_fiber_minimum(self):
        self.rejected(lambda c:c['fano_motion'].__setitem__('triangle_family_minimum_crossings',3))

    def test_missing_mandatory_control(self):
        self.rejected(lambda c:c['graphs'].pop())

    def test_json_rejects_float_nan_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.json'
            for content in ['{"x":1.0}','{"x":NaN}','{"x":0,"x":1}']:
                p.write_text(content)
                with self.assertRaises(ValueError):self.v.cli_load(p)

    def test_manifest_detects_byte_change(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/'f.py';p.write_text('print(1)\n')
            m=root/'freeze-manifest.json';m.write_text(json.dumps({'schema':'q63.freeze.v1','files':{'f.py':hashlib.sha256(p.read_bytes()).hexdigest()}}))
            self.assertEqual(self.v.cli_manifest(m)['files'],1)
            p.write_text('print(2)\n')
            with self.assertRaises(ValueError):self.v.cli_manifest(m)

    def test_warrant_task_changes_without_edit_change(self):
        a,b=self.data['finite_protocols'][1:]
        self.assertEqual(a['result']['edits'],b['result']['edits'])
        self.assertEqual(a['result']['warrant'][0],'Discriminative')
        self.assertEqual(b['result']['warrant'][0],'Incidental')

    def test_geometric_probe_boolean_alias_cannot_improve_reader_cost(self):
        c=copy.deepcopy(self.data)
        for reader in c['readers']:
            cert=reader['workloads'][1];model=cert['model']
            for column in model['scalar_probes']:
                for i,value in enumerate(column):
                    if type(value) is int and value in (0,1) and not model['states'][i]['answer']:
                        column[i]=bool(value)
            cert['result']=self.p.analyze_protocol(model)
        comparisons=self.v.bv_expected_comparisons(c)
        for row in comparisons:row['frontier']=self.p.pareto(row['candidates'])
        c['comparisons']=comparisons
        with self.assertRaises(ValueError):self.v.verify_bundle(c)

    def test_reader_dictionary_key_order_is_not_an_observation(self):
        a={'a':0,'b':1};b={'b':1,'a':0}
        self.assertEqual(self.p.reader_depth([a,b],[]),0)
        self.assertEqual(self.v.pv_reader([a,b],[]),0)

    def test_reader_distinguishes_declared_boolean_and_integer_answers(self):
        self.assertEqual(self.p.reader_depth([False,0],[[False,0]]),1)
        self.assertEqual(self.v.pv_reader([False,0],[[False,0]]),1)

    def test_motion_decomposition_rejects_boolean_count(self):
        self.rejected(lambda c:c['fano_motion']['decomposition'].__setitem__(1,True))

    def test_spatial_crossing_count_rejects_boolean(self):
        self.rejected(lambda c:c['spatial_graphs'][0].__setitem__('crossings',False))


if __name__=='__main__':unittest.main()
