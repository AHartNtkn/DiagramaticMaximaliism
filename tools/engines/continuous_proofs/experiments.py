#!/usr/bin/env python3
"""Reproduce controls, actual stage ablations, adversarial checks and isolation."""
import argparse
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch
from engine import derive
from checker import check,CheckError
from symbolic import Passes
from synthesize import load,write,run

ROOT=Path(__file__).resolve().parent
CONTROLS=['quadratic','weighted','probability','quartic']


def accepted(spec,certificate):
    try:
        result=check(spec,certificate)
        return result['accepted'],None
    except (ValueError,KeyError,TypeError) as exc:return False,str(exc)


def experiment(out,draw=True):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    report={'controls':[],'ablations':[],'altered_shared_operation':[],'mutations':[],'isolated':[]}
    specs={name:load(ROOT/'specs'/f'{name}.json') for name in CONTROLS}
    certs={}
    for name,spec in specs.items():
        result=run(spec,out/name,draw=draw)
        if not result['accepted']:raise RuntimeError(name+': '+result['error'])
        certs[name]=load(out/name/'certificate.json')
        report['controls'].append({'name':name,'accepted':True,'obligations':len(result['obligations'])})
    for stage in ['pullback','critical','levels']:
        for name,spec in specs.items():
            cert=derive(spec,disabled={stage});ok,error=accepted(spec,cert)
            report['ablations'].append({'stage':stage,'control':name,'accepted':ok,'error':error})
        failed=sum(not row['accepted'] for row in report['ablations'] if row['stage']==stage)
        if failed<2:raise AssertionError('ablation did not affect multiple mathematical controls')
    original=Passes.level
    def offset(self,expr,coordinate,ref):
        result=original(self,expr,coordinate,ref)
        return result+1 if result is not None else None
    for name in ['quadratic','probability','quartic']:
        with patch.object(Passes,'level',offset):cert=derive(specs[name])
        ok,error=accepted(specs[name],cert)
        report['altered_shared_operation'].append({'control':name,'accepted':ok,'error':error})
        if ok:raise AssertionError('shared level output was not consumed: '+name)
    def mutation(name,label,edit):
        cert=copy.deepcopy(certs[name]);edit(cert);ok,error=accepted(specs[name],cert)
        report['mutations'].append({'control':name,'mutation':label,'accepted':ok,'error':error})
        if ok:raise AssertionError('mutation accepted: '+label)
    mutation('quadratic','change a conic coefficient',lambda c:c['quadratics'][0]['symmetric'].__setitem__('B','0'))
    mutation('quadratic','replace equality polynomial',lambda c:c['quadratics'][0].__setitem__('equality','1'))
    mutation('quadratic','close excluded endpoint',lambda c:c['quadratics'][0]['symmetric'].__setitem__('t_domain',['t >= 0','t <= 1']))
    mutation('weighted','erase variance',lambda c:c['quadratics'][0]['variance'].__setitem__('factor','0'))
    mutation('probability','change Venn inverse',lambda c:c['probabilities'][0]['atom_inverse'][0].__setitem__(0,'91'))
    mutation('probability','erase conditional-independence determinant',lambda c:c['probabilities'][0]['conditional_minors'].__setitem__(0,'0'))
    mutation('probability','falsify XOR interaction',lambda c:c['probabilities'][0]['witnesses'][0].__setitem__('interaction','1'))
    mutation('probability','move transcendental root bracket',lambda c:c['probabilities'][0]['slices'][0]['analytic']['edges'][0].__setitem__('root_bracket',['1/4','1/3']))
    mutation('probability','alter derivative sign coefficient',lambda c:c['probabilities'][0]['slices'][0]['analytic']['directions'][0]['positive_chart']['coefficients'][0].__setitem__('coefficient','-100'))
    mutation('quartic','reverse dissipation',lambda c:c['flows'][1].__setitem__('lie','gamma*p**2'))
    mutation('quartic','omit equilibrium',lambda c:c['flows'][0]['equilibria'].pop())
    mutation('quartic','change turning relation',lambda c:c['flows'][0]['mechanical'].__setitem__('turning_equation','q**4/4-q**2/2+E'))
    mutation('quartic','alter characteristic polynomial',lambda c:c['flows'][1]['equilibria'][0].__setitem__('characteristic','lambda**2-1'))
    mutation('quartic','forge resultant',lambda c:c['flows'][0]['singular']['elimination'][0].__setitem__('resultant','0'))
    mutation('quartic','alter energy topology',lambda c:c['flows'][0]['mechanical']['topology']['strata'][2].__setitem__('level_components',1))
    mutation('quartic','widen stable-manifold claim radius',lambda c:c['flows'][1]['mechanical']['basin_tube'].__setitem__('radius_squared','2'))
    for name,spec in specs.items():
        with tempfile.TemporaryDirectory(prefix='cg-isolated-') as directory:
            directory=Path(directory);shutil.copyfile(ROOT/'checker.py',directory/'checker.py')
            # stage_trace is operational provenance, not a mathematical premise.
            cert=copy.deepcopy(certs[name]);cert['stage_trace']={k:[] for k in cert['stage_trace']}
            write(directory/'spec.json',spec);write(directory/'certificate.json',cert)
            process=subprocess.run([sys.executable,'-I',str(directory/'checker.py'),str(directory/'spec.json'),
                                    str(directory/'certificate.json')],capture_output=True,text=True,cwd=directory,timeout=90)
            ok=process.returncode==0
            report['isolated'].append({'control':name,'accepted':ok,'files_present':['checker.py','spec.json','certificate.json'],
                                       'stderr':process.stderr})
            if not ok:raise AssertionError(process.stdout+process.stderr)
    write(out/'experiments.json',report)
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'results')
    parser.add_argument('--no-render',action='store_true')
    args=parser.parse_args();report=experiment(args.out,not args.no_render)
    print(json.dumps({key:len(value) for key,value in report.items()},sort_keys=True))


if __name__=='__main__':main()
