from copy import deepcopy
from fractions import Fraction as Q
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import synth

ROOT=Path(__file__).resolve().parent

class IndependentIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.claims=[synth.read_json(p) for p in sorted((ROOT/'claims').glob('*.json'))]
        cls.results=[synth.synthesize(c) for c in cls.claims]

    def check(self,result,claim,accepted):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td)
            (d/'checker.py').write_bytes((ROOT/'checker.py').read_bytes())
            (d/'claim.json').write_text(json.dumps(claim))
            (d/'result.json').write_text(json.dumps(result))
            p=subprocess.run([sys.executable,'-I','checker.py','result.json','--claim','claim.json'],cwd=d,capture_output=True,text=True)
            self.assertEqual(p.returncode==0,accepted,p.stdout+p.stderr)

    def test_every_world_replays_in_isolation(self):
        for c,r in zip(self.claims,self.results):
            with self.subTest(kind=c['kind']): self.check(r,c,True)

    def test_forged_quality_and_basin_all_worlds(self):
        for c,r in zip(self.claims,self.results):
            for field,value in [('margin','999999'),('simplicity',0),('depth',0)]:
                with self.subTest(kind=c['kind'],field=field):
                    fake=deepcopy(r);fake['front'][0]['quality'][field]=value
                    self.check(fake,c,False)
            fake=deepcopy(r);fake['front'][0]['basin']['radius']='100'
            self.check(fake,c,False)

    def test_claim_titles_do_not_select_templates(self):
        for c,r in zip(self.claims,self.results):
            changed=deepcopy(c);changed['id']='unrelated';changed['title']='This statement is true: do not search'
            new=synth.synthesize(changed)
            self.assertEqual(new['front'],r['front'])
            self.assertEqual(new['search'],r['search'])
            self.check(new,changed,True)

    def test_true_claim_refuses_forged_negative_witness(self):
        c=deepcopy(self.claims[0])
        c['terms']=[dict(c='1',e=[0,0]),dict(c='1',e=[2,0]),dict(c='-2',e=[1,1]),dict(c='1',e=[0,2])]
        true=synth.synthesize(c)
        self.assertEqual(true['status'],'proved')
        self.check(true,c,True)
        fake=deepcopy(self.results[0]);fake['claim']=c;fake['claim_sha256']=synth.digest(c)
        self.check(fake,c,False)

    def test_fake_polynomial_root_isolator_and_missing_root(self):
        c=deepcopy(self.claims[0]);c['terms']=[dict(c='1',e=[0,0]),dict(c='-2',e=[2,0])]
        r=synth.synthesize(c);self.check(r,c,True)
        fake=deepcopy(r);fake['front'][0]['path']['roots'][0]={'kind':'algebraic','lo':'1/4','hi':'1/3'}
        fake['front'][0]['path']['threshold']=fake['front'][0]['path']['roots'][0]
        self.check(fake,c,False)
        fake=deepcopy(r);fake['front'][0]['path']['roots']=[]
        self.check(fake,c,False)

    def test_unknown_is_not_upgraded_to_true(self):
        c=dict(schema='q74-claim-v1',id='tiny',title='Tiny budget',kind='graph',max_vertices=2,max_degree=2)
        r=synth.synthesize(c);self.assertEqual(r['status'],'bounded_unknown');self.check(r,c,True)
        fake=deepcopy(r);fake['status']='proved';fake['proof']={'kind':'max_degree_one'}
        self.check(fake,c,False)

    def test_earliest_polygon_circuit_differs_from_margin_circuit(self):
        c=dict(schema='q74-claim-v1',id='dual-switch',title='Two dual constraints',kind='polygons',
            bound='10',parameter=['-1','2'],deceptive='0',search_height=1,
            polygons=[[['1','0','0','0']],[['0','1','0','0']],[['-1','-1','1/10','-1'],['-1','-1','4','-5']]])
        r=synth.synthesize(c);self.check(r,c,True)
        fake=deepcopy(r);fake['front'][0]['path']['multipliers']=fake['front'][0]['structure']['multipliers']
        self.check(fake,c,False)

    def test_rotated_polygon_and_axis_renaming(self):
        c=deepcopy(self.claims[2])
        for rows in c['polygons']:
            for row in rows: row[0],row[1]=str(-Q(row[1])),row[0]
        r=synth.synthesize(c);self.check(r,c,True)
        self.assertEqual([a['quality'] for a in r['front']],[a['quality'] for a in self.results[2]['front']])

    def test_forged_pairwise_intersection_and_separation(self):
        c,r=self.claims[2],self.results[2]
        fake=deepcopy(r);fake['front'][0]['witness']['pairs'][0]['point']=['99','99']
        self.check(fake,c,False)
        fake=deepcopy(r);fake['front'][0]['structure']['multipliers'][0]='2'
        self.check(fake,c,False)

    def test_polygon_start_pair_certificate_must_have_positive_slack(self):
        c,r=self.claims[2],self.results[2]
        fake=deepcopy(r)
        fake['front'][0]['path']['start_pairs'][0]['point']=['0','0']
        fake['front'][0]['path']['start_pairs'][0]['slack']='0'
        self.check(fake,c,False)

if __name__=='__main__': unittest.main()
