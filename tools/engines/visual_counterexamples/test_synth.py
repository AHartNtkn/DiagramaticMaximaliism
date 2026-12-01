import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent

class SynthEndToEnd(unittest.TestCase):
    def run_claim(self, claim):
        with tempfile.TemporaryDirectory() as td:
            a, b = Path(td)/'claim.json', Path(td)/'result.json'
            a.write_text(json.dumps(claim))
            p = subprocess.run([sys.executable,str(ROOT/'synth.py'),str(a),str(b)],capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr)
            return json.loads(b.read_text())

    def polynomial(self, terms=None):
        return dict(schema='q74-claim-v1',id='strip',title='Diagonal deception',kind='polynomial',
            terms=terms or [dict(c='1',e=[0,0]),dict(c='-1',e=[2,0]),dict(c='2',e=[1,1]),dict(c='-1',e=[0,2])],
            domain=[['-2','2'],['-2','2']], search_height=3,deceptive=['0','0'])

    def test_polynomial_exact_front(self):
        r=self.run_claim(self.polynomial())
        self.assertEqual(r['status'],'refuted')
        self.assertEqual(r['search'],dict(candidates=121,negative=46))
        self.assertEqual([c['quality'] for c in r['front']],
            [dict(simplicity=1,margin='3',depth=1),dict(simplicity=3,margin='8',depth=1)])
        self.assertEqual(r['front'][0]['witness'],['-1','1'])
        self.assertEqual(r['front'][0]['path']['threshold'],dict(kind='rational',value='1/2'))
        self.assertEqual(r['front'][0]['basin']['radius'],'3/34')

    def test_true_control_does_not_refute(self):
        c=self.polynomial([dict(c='1',e=[0,0]),dict(c='1',e=[2,0]),dict(c='-2',e=[1,1]),dict(c='1',e=[0,2])])
        r=self.run_claim(c)
        self.assertEqual(r['status'],'proved')
        self.assertEqual(r['front'],[])
        self.assertEqual(r['proof']['kind'],'sos')

    def test_graph_critical_triangle(self):
        r=self.run_claim(dict(schema='q74-claim-v1',id='graphs',title='Degree two',kind='graph',max_vertices=5,max_degree=2))
        self.assertEqual(r['status'],'refuted')
        c=r['front'][0]
        self.assertEqual(c['witness']['n'],3)
        self.assertEqual(c['quality'],dict(simplicity=3,margin='1',depth=1))
        self.assertEqual(c['path']['threshold'],dict(kind='step',index=1))
        self.assertEqual(len(c['structure']['edge_deletions']),3)

    def test_polygon_threshold(self):
        c=dict(schema='q74-claim-v1',id='helly',title='Pairwise is insufficient',kind='polygons',
            bound='3',parameter=['-2','2'],deceptive='-1',search_height=3,
            polygons=[[['1','0','0','0']],[['0','1','0','0']],[['-1','-1','0','-1']]])
        r=self.run_claim(c)
        self.assertEqual(r['status'],'refuted')
        self.assertEqual(r['front'][0]['witness']['parameter'],'1')
        self.assertEqual(r['front'][0]['quality']['margin'],'1/3')
        self.assertEqual(r['front'][0]['path']['threshold'],dict(kind='rational',value='1/2'))

    def test_polygon_earliest_circuit_is_not_maximum_final_gap(self):
        c=dict(schema='q74-claim-v1',id='changing-dual',title='Competing separating circuits',kind='polygons',
            bound='10',parameter=['-1','2'],deceptive='0',search_height=1,
            polygons=[[['1','0','0','0']],[['0','1','0','0']],
                      [['-1','-1','1/10','-1'],['-1','-1','4','-5']]])
        r=self.run_claim(c)
        a=r['front'][0]
        self.assertEqual(a['path']['threshold'],dict(kind='rational',value='1/10'))
        self.assertNotEqual(a['path']['multipliers'],a['structure']['multipliers'])

if __name__=='__main__':
    unittest.main()
