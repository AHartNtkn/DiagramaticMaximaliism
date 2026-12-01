#!/usr/bin/env python3
"""Reproduce every Q72 executable gate, without network or third-party packages."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import freeze


ROOT=Path(__file__).resolve().parent


def command(args):
    result=subprocess.run(args,cwd=ROOT,text=True,capture_output=True)
    if result.returncode:
        raise RuntimeError('Command failed: '+' '.join(args)+'\n'+result.stdout+result.stderr)
    return result.stdout,result.stderr


def source_audit():
    tree=ast.parse((ROOT/'checker.py').read_text())
    imports=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):imports.extend(a.name.split('.')[0] for a in node.names)
        if isinstance(node,ast.ImportFrom):
            if node.level:raise AssertionError('Checker has a relative import')
            imports.append((node.module or '').split('.')[0])
    if not all(name in sys.stdlib_module_names for name in imports):
        raise AssertionError('Checker has a non-stdlib import')
    core=['algebra.py','synthesizer.py','checker.py','runtime.js','generate_html.py']
    forbidden=['delaunay4','delaunay5','strands3','strands4','polygon_lp','branch_cover','marker_exchange']
    for file in core:
        text=(ROOT/file).read_text()
        for word in forbidden:
            if word in text:raise AssertionError('Domain-specific name in core source: '+file+': '+word)
    return {'checker_imports':sorted(set(imports)),'sibling_imports':[],
            'world_name_dispatch_found':False,'audited_core_files':core}


def holdout_audit():
    record_path=ROOT/'holdout-record.json'
    if not record_path.exists():return {'present':False}
    record=json.loads(record_path.read_text())
    manifest=ROOT/'freeze-manifest.json'
    if record['freeze_manifest_sha256']!=hashlib.sha256(manifest.read_bytes()).hexdigest():
        raise AssertionError('Holdout selection is not bound to this frozen source manifest')
    frozen=json.loads(manifest.read_text())
    raw=ROOT/record['input_path']
    if str(raw.relative_to(ROOT)) in frozen['control_inputs']:
        raise AssertionError('Claimed holdout was already a declared control')
    if record['input_sha256']!=hashlib.sha256(raw.read_bytes()).hexdigest():
        raise AssertionError('Holdout input changed after its recorded encoding')
    if record['selected_utc']<=frozen['created_utc']:
        raise AssertionError('Holdout selection timestamp is not later than source freeze')
    return {'present':True,'id':record['id'],'input_path':record['input_path'],
            'input_sha256':record['input_sha256'],'freeze_manifest_sha256':record['freeze_manifest_sha256'],
            'source_changes_after_freeze':False}


def reproduce(allow_unfrozen=False):
    manifest=ROOT/'freeze-manifest.json'
    if manifest.exists():freeze_result=freeze.verify(ROOT,manifest)
    elif allow_unfrozen:freeze_result={'verified':False,'reason':'Explicit pre-freeze development run'}
    else:raise ValueError('A source freeze is required; use --allow-unfrozen only before holdout selection')
    stdout,stderr=command(['python3','-m','unittest','discover','-s','tests','-v'])
    match=re.search(r'Ran (\d+) tests?',stdout+stderr)
    if not match:raise AssertionError('No unit-test summary found')
    tests=int(match.group(1))
    print('PASS unit tests:',tests,flush=True)
    command(['python3','synthesizer.py','--all'])
    out,_=command(['python3','-I','checker.py'])
    cert_count=len(list((ROOT/'worlds').glob('*.json')))
    if 'PASS all '+str(cert_count)+' independent certificate checks' not in out:
        raise AssertionError('Isolated checker did not confirm every raw input')
    print('PASS isolated certificates:',cert_count,flush=True)
    command(['python3','mutation_suite.py'])
    mutations=json.loads((ROOT/'reports'/'mutations.json').read_text())
    print('PASS mutation rejections:',mutations['rejected'],flush=True)
    command(['node','replay.js','--report','reports/node-replay.json'])
    node=json.loads((ROOT/'reports'/'node-replay.json').read_text())
    if not node['passed']:raise AssertionError('Node pointer replay failed')
    print('PASS Node pointer and segment replay:',len(node['worlds']),flush=True)
    command(['python3','generate_html.py'])
    command(['python3','quality.py'])
    quality=json.loads((ROOT/'reports'/'pareto.json').read_text())
    geometry={}
    for raw in sorted((ROOT/'worlds').glob('*.json')):
        cert=json.loads((ROOT/'certificates'/raw.name).read_text())
        geometry[raw.stem]={'walls':len(cert['walls']),'samples':len(cert['samples']),
          'positive_clearance_patches':sum(Fraction(s['patch_radius'])>0 for s in cert['samples']),
          'paths':len(cert['paths']),'path_edges':sum(len(p['edges']) for p in cert['paths']),
          'joint_events':sum(len(e['joint']['events']) for p in cert['paths'] for e in p['edges']),
          'legal_paths':sum(p['legal'] for p in cert['paths']),
          'homotopies':len(cert['homotopies']),'homotopies_certified':sum(h['selected'] is not None for h in cert['homotopies']),
          'homotopy_candidates':sum(len(h['candidates']) for h in cert['homotopies']),
          'corners':len(cert['corners']),'corner_assertions_holding':sum(c['holds'] for c in cert['corners']),
          'trace_samples':sum(len(t['states']) for t in cert['traces'])}
    if manifest.exists():freeze_result=freeze.verify(ROOT,manifest)
    report={'schema':'q72-verification-1','passed':True,'unit_tests':tests,
            'isolated_certificate_checks':cert_count,'mutation_rejections':mutations['rejected'],
            'source_audit':source_audit(),'freeze':freeze_result,'holdout':holdout_audit(),
            'worlds':geometry,
            'node':{'worlds':len(node['worlds']),
                    'exact_samples':sum(w['exact_samples'] for w in node['worlds']),
                    'pointer_samples':sum(w['pointer_samples'] for w in node['worlds']),
                    'certificate_edges':sum(w['edge_events_checked'] for w in node['worlds']),
                    'live_pointer_segments':sum(w['live_segments_checked'] for w in node['worlds']),
                    'playbacks':sum(len(w['playback']) for w in node['worlds'])},
            'pareto_retained_designs':sum(len(w['nondominated']) for w in quality['worlds']),
            'html_bytes':(ROOT/'demo.html').stat().st_size,
            'runtime':{'python':sys.version.split()[0],'node':command(['node','--version'])[0].strip()}}
    (ROOT/'reports'/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'passed':True,'unit_tests':tests,'worlds':cert_count,'freeze_verified':freeze_result['verified'],
                      'holdout_included':report['holdout']['present']},indent=2),flush=True)
    return report


def clean_room():
    if not (ROOT/'freeze-manifest.json').exists():raise ValueError('Freeze before clean-room reproduction')
    expected={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted((ROOT/'certificates').glob('*.json'))}
    expected['demo.html']=hashlib.sha256((ROOT/'demo.html').read_bytes()).hexdigest()
    expected['reports/node-replay.json']=hashlib.sha256((ROOT/'reports'/'node-replay.json').read_bytes()).hexdigest()
    expected['reports/pareto.json']=hashlib.sha256((ROOT/'reports'/'pareto.json').read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory(prefix='q72-clean-room-') as temp:
        dest=Path(temp)/'Q72'
        shutil.copytree(ROOT,dest,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        result=subprocess.run(['python3',str(dest/'run_all.py')],cwd=temp,text=True,capture_output=True)
        if result.returncode:raise RuntimeError('Clean-room replay failed\n'+result.stdout+result.stderr)
        for file,digest in expected.items():
            if hashlib.sha256((dest/file).read_bytes()).hexdigest()!=digest:
                raise AssertionError('Clean-room output differs: '+file)
        checker=Path(temp)/'isolated-checker.py';shutil.copy2(dest/'checker.py',checker)
        isolated=[]
        for raw in sorted((dest/'worlds').glob('*.json')):
            checked=subprocess.run(['python3','-I',str(checker),str(raw),str(dest/'certificates'/raw.name)],
                                   cwd=temp,text=True,capture_output=True)
            if checked.returncode:raise RuntimeError('Checker copied alone failed: '+raw.name+checked.stderr)
            isolated.append(raw.name)
        receipt={'schema':'q72-clean-room-1','passed':True,'reproduced_output_files':len(expected),
                 'byte_identical_outputs':list(expected),'checker_copied_without_siblings':True,
                 'isolated_raw_inputs':isolated,'commands_output':result.stdout}
    (ROOT/'reports'/'clean-room.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'clean_room_passed':True,'byte_identical_outputs':len(expected),'isolated_checks':len(isolated)}))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--allow-unfrozen',action='store_true')
    parser.add_argument('--clean-room',action='store_true')
    args=parser.parse_args()
    try:
        reproduce(args.allow_unfrozen)
        if args.clean_room:clean_room()
    except (ValueError,AssertionError,RuntimeError,OSError) as error:
        parser.exit(1,str(error)+'\n')


from fractions import Fraction
if __name__=='__main__':main()
