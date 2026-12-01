import ast
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import checker
from symbolic import digest
from synthesize import synthesize

ROOT = Path(__file__).resolve().parents[1]


class KernelContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec=json.loads((ROOT/'specs'/'flow_radial.json').read_text())
        cls.certificate=synthesize(cls.spec)

    def test_checker_imports_no_sibling_module(self):
        tree=ast.parse((ROOT/'checker.py').read_text())
        siblings={p.stem for p in ROOT.glob('*.py')}
        imports=[]
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):imports.extend(x.name.split('.')[0] for x in node.names)
            elif isinstance(node,ast.ImportFrom):imports.append((node.module or '').split('.')[0])
        self.assertFalse(set(imports)&siblings)

    def test_public_checker_binds_raw_input_digest(self):
        changed=copy.deepcopy(self.spec);changed['equations'][0]+='+1'
        with self.assertRaises(ValueError):checker.verify(changed,self.certificate)

    def test_public_checker_preserves_cancelled_denominator_domain(self):
        changed=copy.deepcopy(self.spec)
        changed['equations'][0]='('+changed['equations'][0]+')*(x-1)/(x-1)'
        certificate=copy.deepcopy(self.certificate);certificate['input_sha256']=digest(changed)
        with self.assertRaises(ValueError):checker.verify(changed,certificate)
        self.assertEqual(synthesize(changed)['status'],'uncertified')

    def test_empty_or_unknown_certificate_obligations_are_rejected(self):
        for field in ['trace','witness']:
            changed=copy.deepcopy(self.certificate);changed[field]=[] if field=='trace' else {}
            with self.subTest(field=field),self.assertRaises(ValueError):checker.verify(self.spec,changed)
        changed=copy.deepcopy(self.certificate);changed['unverified_claim']='all systems solved'
        with self.assertRaises(ValueError):checker.verify(self.spec,changed)

    def test_isolated_diagnostic_verdicts_are_deterministic(self):
        diagnostic=synthesize(self.spec,['differentiate'])
        self.assertEqual(diagnostic['status'],'uncertified')
        with tempfile.TemporaryDirectory(prefix='q60-diagnostic-replay-') as temporary:
            directory=Path(temporary)
            shutil.copy2(ROOT/'checker.py',directory/'checker.py')
            (directory/'input.json').write_text(json.dumps(self.spec))
            (directory/'candidate.json').write_text(json.dumps(diagnostic))
            verdicts=[]
            for _ in range(3):
                result=subprocess.run([sys.executable,'-I','checker.py','input.json','candidate.json','--out','verdict.json'],
                                      cwd=directory,capture_output=True,text=True,timeout=30)
                self.assertEqual(result.returncode,1)
                verdicts.append(json.loads((directory/'verdict.json').read_text()))
            self.assertTrue(all(verdict==verdicts[0] for verdict in verdicts))
            self.assertEqual(verdicts[0]['error'],"missing witness fields: ['trace', 'witness']")


if __name__ == '__main__':
    unittest.main()
