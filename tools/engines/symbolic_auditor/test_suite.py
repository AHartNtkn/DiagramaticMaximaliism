#!/usr/bin/env python3
"""Read-only replay: unit tests, exact generation, isolated checks, and hashes."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent

def snapshot():
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(ROOT.rglob('*')) if p.is_file()}

def run(script,data,optimized=False):
    command=[sys.executable,'-B','-I']+(['-O'] if optimized else [])+[str(ROOT/script)]
    return subprocess.run(command,input=data,text=True,capture_output=True,check=False)

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)

class Integration(unittest.TestCase):
    def test_engine_checker_source_contract(self):
        probe_tokens=[p.stem for p in (ROOT/'probes').glob('*.json')]
        for filename in ('engine.py','checker.py'):
            source=(ROOT/filename).read_text()
            tree=ast.parse(source)
            self.assertFalse(any(isinstance(n,ast.Assert) for n in ast.walk(tree)))
            self.assertFalse(any(isinstance(n,ast.Constant) and isinstance(n.value,float) for n in ast.walk(tree)))
            for n in ast.walk(tree):
                if isinstance(n,ast.ImportFrom):
                    self.assertEqual(n.level,0)
                    self.assertIn(n.module.split('.')[0],sys.stdlib_module_names)
                elif isinstance(n,ast.Import):
                    for alias in n.names:
                        self.assertIn(alias.name.split('.')[0],sys.stdlib_module_names)
                elif isinstance(n,ast.Call) and isinstance(n.func,ast.Name):
                    self.assertNotIn(n.func.id,('eval','exec','compile','__import__'))
            for token in probe_tokens:
                self.assertNotIn(token,source)

    def test_all_probe_generation_and_isolated_verification(self):
        for source in sorted((ROOT/'probes').glob('*.json')):
            expected=json.loads((ROOT/'certificates'/source.name).read_text())
            with self.subTest(probe=source.name):
                generated=run('engine.py',source.read_text())
                self.assertEqual(generated.returncode,0,generated.stdout+generated.stderr)
                self.assertEqual(json.loads(generated.stdout),expected)
                outputs=[]
                for optimized in (False,True):
                    checked=run('checker.py',canonical(expected),optimized)
                    self.assertEqual(checked.returncode,0,checked.stdout+checked.stderr)
                    self.assertEqual(json.loads(checked.stdout)['status'],'ACCEPTED_CERTIFICATE')
                    outputs.append(checked.stdout)
                self.assertEqual(*outputs)

    def test_contrasting_probe_expectations(self):
        records={p.stem:json.loads(p.read_text())['result'] for p in (ROOT/'certificates').glob('*.json')}
        first=records['01-continuous-cues']['audits'][0]
        bycue={c['id']:c for c in first['cues']}
        self.assertEqual(bycue['alignment']['reachability_status'],'REFUTED_BY_LEGAL_DRAG')
        self.assertTrue(bycue['nonnegative_norm']['universal_on_legal']['holds'])
        second=records['02-repairs-and-pareto']
        byid={c['id']:c for c in second['audits']}
        self.assertTrue(byid['product']['views'][0]['commutes'])
        self.assertFalse(byid['curve']['views'][0]['commutes'])
        self.assertTrue(byid['product']['views'][0]['projected_legal_retraction']['holds'])
        self.assertTrue(byid['curve']['views'][0]['projected_legal_retraction']['holds'])
        self.assertEqual(second['comparisons'][0]['verdict'],'incomparable')
        self.assertTrue(byid['curve']['margins'][0]['zero_infimum_certified'])
        self.assertTrue(byid['product']['margins'][0]['quantization_safe'])
        third={p['id']:p for p in records['03-irrational-strata']['proofs']}
        self.assertEqual(third['root_nonstrict']['status'],'CERTIFIED_FREE_THEOREM')
        self.assertEqual(third['root_excluded']['status'],'CERTIFIED_FREE_THEOREM')
        self.assertEqual(third['root_strict']['status'],'COUNTEREXAMPLE')
        self.assertEqual(len(third['root_strict']['coverage']['counterexample_cell_ids']),2)
        fourth={p['id']:p for p in records['04-premise-synthesis']['proofs']}
        self.assertEqual(fourth['ambient_axiom_retained']['minimal_supports'],[['metric_nonnegative']])
        self.assertEqual(fourth['ambient_axiom_dropped']['status'],'REJECTED_INSUFFICIENT_SUBSTRATE')
        self.assertEqual(fourth['forbidden_answer_plot']['status'],'REJECTED_POST_HOC_PLOT')
        self.assertEqual(fourth['no_native_cubic']['status'],'REJECTED_NO_CONSTRUCTION')
        fifth={p['id']:p for p in records['05-curved-degeneracy']['proofs']}
        self.assertEqual(fifth['curved_nonstrict']['status'],'CERTIFIED_FREE_THEOREM')
        self.assertEqual(fifth['curved_strict']['status'],'COUNTEREXAMPLE')
        self.assertTrue(fifth['curved_strict']['boundary_only'])
        sixth=records['06-continuous-base-return']['audits'][0]['history_paths'][0]
        self.assertEqual(sixth['status'],'OBSERVABLE_BASE_RETURN')
        self.assertEqual(sixth['base_start'],sixth['base_end'])
        self.assertNotEqual(sixth['observation_start'],sixth['observation_end'])

    def test_extended_probe_expectations(self):
        records={p.stem:json.loads(p.read_text())['result'] for p in (ROOT/'certificates').glob('*.json')}
        spatial=records['07-finite-dimension-and-rational-views']
        self.assertTrue(spatial['audits'][0]['views'][0]['commutes'])
        self.assertTrue(spatial['audits'][0]['repair']['valid'])
        self.assertEqual(spatial['proofs'][0]['status'],'CERTIFIED_FREE_THEOREM')
        metrics={a['id']:a for a in records['08-infima-observations-and-quantizers']['audits']}
        open_line=metrics['metric_open_interval']
        infima={m['id']:m for m in open_line['slack_infima']}
        self.assertEqual(infima['open_edge']['status'],'ZERO_INFIMUM_UNATTAINED')
        self.assertEqual(infima['positive_offset']['infimum']['value'],'1')
        self.assertFalse(infima['positive_offset']['infimum']['attainment']['exists'])
        self.assertEqual(open_line['quantizers'][0]['status'],'TASK_COLLISION')
        self.assertEqual(open_line['task_separations'][0]['status'],'ZERO_INFIMUM_UNATTAINED')
        self.assertEqual(metrics['metric_continuous_fibers']['quantizers'][0]['status'],'TASK_ADEQUATE_QUANTIZER')
        self.assertEqual(metrics['metric_separated_levels']['task_separations'][0]['infimum_analysis']['infimum']['value'],'4')
        paths={a['id']:a for a in records['09-declared-gesture-families']['audits']}
        curved=paths['declared_curved_path']
        self.assertEqual(curved['cues'][0]['reachability_status'],'REFUTED_BY_DECLARED_GESTURE_FAMILY')
        self.assertTrue(curved['gesture_families'][0]['validation']['task_preservation']['holds'])
        families={f['id']:f for f in paths['declared_parameterized_paths']['gesture_families']}
        self.assertTrue(all(not e['state_locus']['strata'] for e in families['stationary_on_wall']['commanded_events']))
        vertical=next(e for e in families['vertical_drag']['commanded_events'] if e['cue']=='below_middle')
        self.assertEqual(vertical['state_locus']['dimension'],1)
        self.assertEqual({s['dimension'] for s in vertical['state_locus']['strata']},{0,1})
        self.assertEqual(families['automatic_base_return']['memory']['status'],'OBSERVABLE_BASE_RETURN')

    def test_freeze_manifest_when_present(self):
        manifest=ROOT/'FREEZE.json'
        if manifest.exists():
            frozen=json.loads(manifest.read_text())
            for name,expected in frozen['files'].items():
                self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),expected,name)

    def test_blind_holdout_replay_when_present(self):
        receipt=ROOT/'holdout'/'FIRST_RUN.json'
        if not receipt.exists():
            return
        data=json.loads(receipt.read_text())
        self.assertEqual(data['attempt'],1)
        self.assertEqual(data['status'],'PASS')
        for source in sorted((ROOT/'holdout').glob('input-*.json')):
            certificate=ROOT/'holdout'/source.name.replace('input-','certificate-')
            expected=json.loads(certificate.read_text())
            generated=run('engine.py',source.read_text())
            self.assertEqual(generated.returncode,0,generated.stdout+generated.stderr)
            self.assertEqual(json.loads(generated.stdout),expected)
            outputs=[]
            for optimized in (False,True):
                checked=run('checker.py',canonical(expected),optimized)
                self.assertEqual(checked.returncode,0,checked.stdout+checked.stderr)
                outputs.append(checked.stdout)
            self.assertEqual(*outputs)

def main():
    before=snapshot()
    loader=unittest.TestLoader()
    suite=loader.discover(str(ROOT/'tests'),pattern='*.py')
    suite.addTests(loader.loadTestsFromTestCase(Integration))
    result=unittest.TextTestRunner(verbosity=1).run(suite)
    unchanged=before==snapshot()
    report={'status':'PASS' if result.wasSuccessful() and unchanged else 'FAIL',
            'unit_and_integration_tests':result.testsRun,'failures':len(result.failures),
            'errors':len(result.errors),'package_unchanged':unchanged,
            'probe_files':len(list((ROOT/'probes').glob('*.json'))),
            'holdout_input_files':len(list((ROOT/'holdout').glob('input-*.json'))) if (ROOT/'holdout').exists() else 0}
    print(canonical(report))
    return 0 if report['status']=='PASS' else 1

if __name__=='__main__':
    sys.exit(main())
