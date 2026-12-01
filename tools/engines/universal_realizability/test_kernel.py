import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent

class KernelContract(unittest.TestCase):
    def test_implementation_exists(self):
        self.assertTrue((ROOT / 'checker.py').is_file(), 'standalone checker required')
        self.assertTrue((ROOT / 'kernel.py').is_file(), 'analyzer required')

    def test_malformed_unsupported_law_is_rejected(self):
        import kernel
        doc=json.loads((ROOT/'fixtures/algebra.json').read_text())
        doc['laws'].append({'id':'malformed','variables':['Absent'],'left':[],'right':[]})
        with self.assertRaises(ValueError):kernel.analyze(doc)

    def test_cochain_value_must_be_vector(self):
        import kernel
        doc=json.loads((ROOT/'fixtures/cohomology.json').read_text())
        doc['cochains'][3]['value']='1'
        with self.assertRaises(ValueError):kernel.analyze(doc)

    def test_structural_claim_types_are_exact(self):
        import kernel, checker
        doc=json.loads((ROOT/'fixtures/interactive.json').read_text())
        report=kernel.analyze(doc)
        report['atlases']['flat_disk']['effective']=1
        with self.assertRaises(ValueError):checker.verify(doc,report)

    def test_nonascii_rational_is_rejected(self):
        import checker
        with self.assertRaises(ValueError):checker.rational('١/٢')

    def test_empty_freeze_manifest_is_rejected(self):
        import tempfile
        import run_all
        previous=run_all.ROOT
        try:
            with tempfile.TemporaryDirectory() as d:
                root=Path(d);run_all.ROOT=root
                (root/'freeze-manifest.json').write_text('{"files":{}}')
                with self.assertRaises(ValueError):run_all.verify_freeze(True)
        finally:run_all.ROOT=previous

    def test_holdout_cannot_relabel_a_known_fixture(self):
        import tempfile
        import run_all
        previous=run_all.ROOT
        try:
            with tempfile.TemporaryDirectory() as d:
                root=Path(d);run_all.ROOT=root
                (root/'freeze-manifest.json').write_text(json.dumps({'files':{'fixtures/known.json':'hash'}}))
                (root/'holdout-receipt.json').write_text(json.dumps({'input_file':'fixtures/known.json'}))
                with self.assertRaisesRegex(ValueError,'pre-freeze known'):
                    run_all.verify_holdout({},[root/'fixtures/known.json',root/'fixtures/later.json'])
        finally:run_all.ROOT=previous

    def test_sharp_linf_packing(self):
        import checker
        m={'points':[[0,0],[0,1],[1,0],[1,1],['1/2','1/2']], 'labels':list(range(5)), 'charts':[0]*5}
        r=checker.metric_summary(m)
        self.assertEqual(r.get('packing_capacity'),9)
        self.assertEqual(r.get('sharp_mu_bound'),'1/4')
        self.assertEqual(r['mu'],'1/4')

    def test_every_finite_galois_subset_and_name_invariance(self):
        import checker
        from itertools import combinations
        doc=json.loads((ROOT/'fixtures/algebra.json').read_text())
        labels=[l['id'] for l in doc['laws']]
        doc['queries']=[list(q) for n in range(len(labels)+1) for q in combinations(labels,n)]
        report=checker.structural_summary(doc)
        closure={frozenset(q['input']):frozenset(q['closure']) for q in report['galois']}
        for a,ca in closure.items():
            self.assertLessEqual(a,ca)
            self.assertEqual(closure[ca],ca)
            for b,cb in closure.items():
                if a<=b:self.assertLessEqual(ca,cb)
        doc['name']='An arbitrary unseen name with no implementation meaning'
        other=checker.structural_summary(doc)
        for key in report:
            if key!='input_sha256':self.assertEqual(report[key],other[key])

    def test_all_s3_triangle_transports(self):
        import checker
        from itertools import permutations, product
        perms=list(permutations(range(3)))
        for p,q,r in product(perms,repeat=3):
            hol=[r[q[p[x]]] for x in range(3)]
            for disk in (False,True):
                a={'id':'x','vertices':3,'degree':3,'edges':[[0,1,list(p)],[1,2,list(q)],[2,0,list(r)]],'faces':[[0,1,2]] if disk else []}
                summary=checker.atlas_summary(a)
                self.assertEqual(summary['effective'],not disk or hol==[0,1,2])
                self.assertEqual(summary['trivial'],hol==[0,1,2])

    def test_fixtures_and_forgery_rejection(self):
        if not (ROOT / 'kernel.py').exists():
            self.fail('analyzer not implemented')
        import checker
        import kernel
        fixtures = sorted((ROOT / 'fixtures').glob('*.json'))
        self.assertGreaterEqual(len(fixtures), 4)
        for path in fixtures:
            doc = json.loads(path.read_text())
            report = kernel.analyze(doc)
            checker.verify(doc, report)
            for key in ('absorption', 'atlases', 'pareto', 'morphisms'):
                fake = copy.deepcopy(report)
                fake[key] = {'forged': True}
                with self.assertRaises(ValueError, msg=path.name + ':' + key):
                    checker.verify(doc, fake)
            for sid, cert in report['certificates'].items():
                fake = copy.deepcopy(report)
                field = 'x' if cert['status'] == 'feasible' else 'y'
                if fake['certificates'][sid][field]:
                    fake['certificates'][sid][field] = ['999'] * len(cert[field])
                    try:
                        checker.verify(doc, fake)
                    except ValueError:
                        break
            else:
                self.fail('fixture lacks a falsifiable arithmetic certificate: ' + path.name)

    def test_cycle_not_disk(self):
        if not (ROOT / 'checker.py').exists():
            self.fail('descent checker not implemented')
        import checker
        atlas = {'id':'a', 'vertices':3, 'degree':2, 'edges':[[0,1,[0,1]],[1,2,[0,1]],[2,0,[1,0]]], 'faces':[]}
        a = checker.atlas_summary(atlas)
        self.assertEqual(a['status'], 'nontrivial_holonomy')
        self.assertTrue(a['effective'])
        atlas['faces'] = [[0,1,2]]
        a = checker.atlas_summary(atlas)
        self.assertEqual(a['status'], 'invalid_cocycle')
        self.assertFalse(a['effective'])

    def test_prime_power_torsion(self):
        if not (ROOT / 'checker.py').exists():
            self.fail('integer checker not implemented')
        import checker
        sys = {'kind':'integer','A':[[4]],'b':[2]}
        checker.check_certificate(sys, {'status':'infeasible','y':[1],'modulus':4})
        with self.assertRaises(ValueError):
            checker.check_certificate(sys, {'status':'infeasible','y':[1],'modulus':2})
        with self.assertRaises(ValueError):
            checker.check_certificate(sys, {'status':'feasible','x':['1/2']})

    def test_seam_and_noninjective_lens(self):
        if not (ROOT / 'checker.py').exists():
            self.fail('metric/lens checker not implemented')
        import checker
        m = {'points':[['0'],['1'],['1/100'],['101/100']], 'labels':[0,1,2,3], 'charts':[0,0,1,1]}
        a = checker.metric_summary(m)
        self.assertEqual(a['delta'],'1/100')
        self.assertEqual(a['local_delta'],'1')
        self.assertEqual(a['cross_delta'],'1/100')
        self.assertEqual(a['mu'],'1/202')
        lens = {'views':2,'get':[0,1,0,1],'put':[[0,1],[0,1],[2,3],[2,3]]}
        a = checker.lens_summary(lens)
        self.assertTrue(a['lawful'])
        self.assertFalse(a['get_injective'])

    def test_isolated_checker_has_no_sibling_dependency(self):
        self.assertTrue((ROOT / 'checker.py').is_file())
        if not (ROOT / 'fixtures').exists():
            self.fail('fixtures required')
        import tempfile
        import kernel
        fixture = next((ROOT / 'fixtures').glob('*.json'))
        doc=json.loads(fixture.read_text())
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'checker.py').write_bytes((ROOT/'checker.py').read_bytes())
            (p/'input.json').write_text(json.dumps(doc))
            (p/'report.json').write_text(json.dumps(kernel.analyze(doc)))
            run=subprocess.run([sys.executable,'-I',str(p/'checker.py'),str(p/'input.json'),str(p/'report.json')],capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stdout+run.stderr)

if __name__ == '__main__':
    unittest.main()
