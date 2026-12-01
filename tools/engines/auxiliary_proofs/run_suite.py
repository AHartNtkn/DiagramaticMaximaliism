"""Reproduce discovery, isolated checks, ablations, renaming and forgeries."""
import argparse
from collections import Counter,defaultdict
from copy import deepcopy
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import checker
import engine

ROOT=Path(__file__).resolve().parent

def renamed(claim):
    c=deepcopy(claim); names=list(c.get('variables',{})); mapping={v:'parameter_'+str(i) for i,v in enumerate(names)}
    def binders(x):
        if isinstance(x,list):
            if x and x[0]=='sum': mapping.setdefault(x[1],'index_'+str(len(mapping)))
            for y in x: binders(y)
        elif isinstance(x,dict):
            for y in x.values(): binders(y)
    binders(c)
    def walk(x):
        if isinstance(x,str): return mapping.get(x,x)
        if isinstance(x,list): return [walk(y) for y in x]
        if isinstance(x,dict): return {mapping.get(k,k) if x is c.get('variables') else k:walk(v) for k,v in x.items()}
        return x
    return walk(c)

def forge_geometry(record):
    r=deepcopy(record); c=r['certificate']; t=c.get('type',c.get('kind'))
    if t=='real_sos': c.pop('geometry')
    elif t=='power_partition': c['geometry']['partition']['below']='empty'
    elif t=='real_counterexample': c['geometry']['left'][1][0]='999'
    elif t=='real_square_counterexample': c['geometry']['left_squared']='999'
    elif t=='lattice_border': c['cut']=['add',c['cut'],1]
    elif t=='lattice_grid': c['pieces'][0]['offset'][0]=['add',c['pieces'][0]['offset'][0],1]
    elif t=='profile_recurrence': c['edges']=c['edges'][1:]
    elif t in ('tile_leftover','profile_leftover'): c['unmatched']['cell_count']+=1
    elif t=='linear': c['geometry']['target'][0]='999'
    elif t=='exposed_faces':
        if c['mode']=='realization': c['points'][0][0]='999'
        else: c['rows'][0]=c['rows'][1]
    elif t=='count_degree_obstruction': c['degrees'][0]+=1
    else: raise ValueError('missing forgery rule')
    return engine._wrap(r,r['claim'],r['disabled_rules'])

def run(write=False):
    if write and (ROOT/'freeze-manifest.json').exists():
        raise RuntimeError('training evidence is frozen; replay without --write')
    stream=io.StringIO(); tests=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(tests)
    if not result.wasSuccessful():
        print(stream.getvalue()); raise RuntimeError('unit/forgery suite failed')
    training=json.loads((ROOT/'claims'/'training.json').read_text())['items']
    items=[]
    for item in training:
        record=engine.solve(item['claim'])
        if record['status']!=item['expected']: raise AssertionError((item['id'],record['status'],record.get('reason')))
        checker.verify_record(record,item['claim'])
        items.append({**item,'result':record})
    bundle={'schema':'q62.bundle.v1','items':items}
    isolated=[]
    with tempfile.TemporaryDirectory(prefix='q62-isolated-') as tmp:
        td=Path(tmp); shutil.copy2(ROOT/'checker.py',td/'checker.py')
        for item in items:
            (td/'claim.json').write_text(json.dumps(item['claim']))
            (td/'proof.json').write_text(json.dumps(item['result']))
            p=subprocess.run([sys.executable,'-I','checker.py','proof.json','--claim','claim.json'],cwd=td,text=True,capture_output=True)
            if p.returncode: raise AssertionError((item['id'],'isolated checker rejected',p.stdout,p.stderr))
            isolated.append({'id':item['id'],'returncode':p.returncode,**json.loads(p.stdout)})
        unlabelled={'items':[{'id':item['id'],'claim':item['claim'],
            'result':{k:item['result'][k] for k in ['claim','certificate']}} for item in items]}
        (td/'unlabelled.json').write_text(json.dumps(unlabelled))
        p=subprocess.run([sys.executable,'-I','checker.py','unlabelled.json','--geometry-only'],cwd=td,text=True,capture_output=True)
        if p.returncode: raise AssertionError(('unlabelled replay',p.stdout,p.stderr))
        unlabelled_receipt=json.loads(p.stdout)
    ablations=[]; impact={}
    for rule in engine.RULES:
        changes=defaultdict(lambda:{'changed_constructions':0,'lost_certificates':0,'remaining_certificates':0})
        for item in items:
            r=engine.solve(item['claim'],{rule})
            checker.verify_record(r,item['claim'])
            if rule in r['rules_used']: raise AssertionError('disabled rule fired')
            changed=engine.canonical(r.get('certificate'))!=engine.canonical(item['result'].get('certificate'))
            family=item['family']; changes[family]['changed_constructions']+=int(changed)
            changes[family]['lost_certificates']+=int(r['status']=='unknown')
            changes[family]['remaining_certificates']+=int(r['status']!='unknown')
            ablations.append({'id':item['id'],'family':family,'disabled':rule,'baseline':item['result']['status'],
                'status':r['status'],'changed_construction':changed,'rules_used':r['rules_used'],
                'certificate_sha256':checker._qhash(r.get('certificate'))})
        if sum(x['changed_constructions'] for x in changes.values())<2: raise AssertionError('discovery rule lacks multiple affected claims: '+rule)
        impact[rule]=dict(changes)
    renaming=[]
    for item in items:
        c=renamed(item['claim']); r=engine.solve(c)
        checker.verify_record(r,c)
        if r['status']!=item['result']['status']: raise AssertionError(('renaming changed outcome',item['id']))
        labelled=deepcopy(item['claim']); labelled.update(title='unrelated title',id='different identifier',name='no selected visual method')
        if engine.solve(labelled)!=item['result']: raise AssertionError('metadata influenced discovery')
        renaming.append({'id':item['id'],'status':r['status'],'renamed':c!=item['claim'],'metadata_irrelevant':True})
    forgeries=[]
    for item in items:
        base=item['result']
        candidates=[]
        swapped=deepcopy(base); swapped['status']='counterexample' if base['status']=='proved' else 'proved'
        candidates.append(('outcome',engine._wrap(swapped,swapped['claim'],swapped['disabled_rules'])))
        provenance=deepcopy(base); provenance['trace'][0]['trigger']={'invented':'unjustified'}
        candidates.append(('provenance',engine._wrap(provenance,provenance['claim'],provenance['disabled_rules'])))
        candidates.append(('geometry',forge_geometry(base)))
        for mutation,forged in candidates:
            try: checker.verify_record(forged,item['claim'])
            except (ValueError,KeyError,TypeError,IndexError):
                forgeries.append({'id':item['id'],'mutation':mutation,'rejected':True})
            else: raise AssertionError(('forgery accepted',item['id'],mutation))
    summary={'unit_tests':result.testsRun,'unit_failures':len(result.failures),'unit_errors':len(result.errors),
             'training_records':len(items),'outcomes':dict(Counter(x['result']['status'] for x in items)),
             'isolated_record_replays':len(isolated),'unlabelled_records':unlabelled_receipt['certified'],
             'ablation_runs':len(ablations),'rule_impacts':impact,'renaming_and_metadata_controls':len(renaming),
             'rejected_record_forgeries':len(forgeries),'standalone_imports':'stdlib only, no generator modules'}
    if write:
        out=ROOT/'results'; out.mkdir(exist_ok=True)
        for name,value in [('bundle.json',bundle),('verification.json',summary),('isolated-replays.json',isolated),
            ('ablations.json',ablations),('renaming.json',renaming),('forgeries.json',forgeries)]:
            (out/name).write_text(json.dumps(value,indent=2)+'\n')
        (out/'unit-tests.log').write_text(stream.getvalue())
    else:
        saved=json.loads((ROOT/'results'/'bundle.json').read_text())
        if engine.canonical(bundle)!=engine.canonical(saved): raise AssertionError('stored training results differ from replay')
    return summary

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--write',action='store_true'); a=p.parse_args()
    print(json.dumps(run(a.write),indent=2))

if __name__=='__main__': main()
