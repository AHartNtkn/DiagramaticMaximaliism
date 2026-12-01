#!/usr/bin/env python3
"""Reproduce the full certificate, adversarial, quantization and freeze gates."""
import argparse
import ast
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import freeze


ROOT=Path(__file__).resolve().parent


def run(command,log=None):
    result=subprocess.run(command,cwd=ROOT,text=True,capture_output=True,check=False)
    if log is not None:Path(log).write_text(result.stdout+result.stderr)
    if result.returncode:
        raise ValueError('command failed: '+' '.join(map(str,command))+'\n'+result.stdout+result.stderr)
    return result.stdout,result.stderr


def checker_import_audit():
    """Audit direct syntax only; this is not a general proof about dynamic imports."""
    tree=ast.parse((ROOT/'checker.py').read_text())
    modules=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):modules.extend(a.name.split('.')[0] for a in node.names)
        elif isinstance(node,ast.ImportFrom):
            if node.level:raise ValueError('relative checker import')
            modules.append((node.module or '').split('.')[0])
        elif isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in {'eval','exec','__import__'}:
            raise ValueError('dynamic checker code loading')
    unexpected=set(modules)-sys.stdlib_module_names
    if unexpected:raise ValueError('non-stdlib checker imports: '+','.join(sorted(unexpected)))
    return sorted(set(modules))


def validate_node_summary(summary,system_count):
    if not isinstance(summary,dict) or summary.get('status')!='ok':
        raise ValueError('Node agreement failed')
    if type(summary.get('systems')) is not int or summary['systems']!=system_count:
        raise ValueError('Node tests did not cover the declared system list')
    if type(summary.get('checker_queries')) is not int or summary['checker_queries']<=0:
        raise ValueError('Node tests made no isolated checker queries')
    if type(summary.get('checks')) is not int or summary['checks']<summary['checker_queries']:
        raise ValueError('invalid Node assertion count')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-holdout',action='store_true')
    parser.add_argument('--pre-freeze',action='store_true')
    args=parser.parse_args()
    if args.pre_freeze and args.require_holdout:parser.error('choose one protocol phase')
    if not args.pre_freeze and not (ROOT/'freeze-manifest.json').is_file():
        raise ValueError('source freeze required; use --pre-freeze only for initial development')
    verification=ROOT/'verification';verification.mkdir(exist_ok=True)
    before=freeze.verify(ROOT) if (ROOT/'freeze-manifest.json').is_file() else None
    # Producer modules execute only after their frozen source digests are checked.
    import analyzer
    from exact import canonical
    import make_instances
    print('Checking Python unit and adversarial tests...',flush=True)
    out,err=run([sys.executable,'-m','unittest','discover','-s','tests','-v'],verification/'python-tests.log')
    match=re.search(r'Ran (\d+) tests?',out+err)
    if not match:raise ValueError('test count missing')
    test_count=int(match.group(1))
    modules=checker_import_audit()
    # Check the saved W1-W3 inputs against their frozen deterministic generator.
    for instance in make_instances.make_all():
        path=ROOT/'instances'/(instance['id']+'.json')
        if canonical(json.loads(path.read_text()))!=canonical(instance):
            raise ValueError('saved training instance differs: '+instance['id'])
    paths=sorted((ROOT/'instances').glob('*.json'))
    systems=[];w4=[];pairs=[];predicate_count=0;candidate_count=0;admitted_count=0;optima_count=0
    print('Recomputing exact reports and checking them in isolated processes...',flush=True)
    for ip in paths:
        instance=json.loads(ip.read_text());rp=ROOT/'reports'/ip.name
        report=json.loads(rp.read_text());computed=analyzer.analyze(instance)
        if canonical(report)!=canonical(computed):raise ValueError('saved report differs: '+instance['id'])
        out,_=run([sys.executable,'-I',str(ROOT/'checker.py'),str(ip),str(rp)])
        verdict=json.loads(out)
        if verdict['status']!='ok':raise ValueError('checker did not accept')
        valid=[c for c in report['candidates'] if c['valid']]
        raw=report['candidates'][0];best=next((c for c in valid if c['id']==report['best']),None)
        systems.append({'id':instance['id'],'world':instance['world'],'raw_mu':raw.get('mu'),
                        'best':report['best'],'best_mu':best['mu'] if best else '0',
                        'gain':str(F(best['mu'])/F(raw['mu'])) if best and raw.get('valid') else None,
                        'raw_grid_safe_N':raw.get('grid_safe_N'),'best_grid_safe_N':best['grid_safe_N'] if best else None})
        if instance['world']=='W4':w4.append(instance['id'])
        predicate_count+=len(instance['predicates']);candidate_count+=len(report['candidates']);admitted_count+=len(valid);optima_count+=len(report['optima'])
        pairs.extend([str(ip),str(rp)])
    if args.require_holdout and not w4:raise ValueError('no post-freeze W4 system')
    receipt=freeze.verify_holdout(ROOT) if w4 else None
    if w4 and (receipt is None or w4!=[receipt['id']]):raise ValueError('holdout list mismatch')
    print('Rebuilding the offline explorer and testing its shipped JavaScript...',flush=True)
    with tempfile.TemporaryDirectory(prefix='q75-replay-') as tmp:
        html=Path(tmp)/'explorer.html'
        run([sys.executable,str(ROOT/'build_explorer.py'),str(html)]+pairs)
        if html.read_bytes()!=(ROOT/'explorer.html').read_bytes():
            raise ValueError('saved explorer differs from deterministic rebuild')
        out,_=run(['node',str(ROOT/'node_tests.js'),str(html)],verification/'node-tests.log')
        node_result=json.loads(out.strip().splitlines()[-1])
        validate_node_summary(node_result,len(paths))
    after=freeze.verify(ROOT) if before else None
    if before!=after:raise ValueError('source freeze changed during replay')
    if receipt is not None and freeze.verify_holdout(ROOT)!=receipt:
        raise ValueError('holdout provenance changed during replay')
    node_version,_=run(['node','--version'])
    result={'status':'ok','python':sys.version.split()[0],'node':node_version.strip(),
            'python_tests':test_count,'isolated_system_replays':len(paths),'node_checks':node_result['checks'],
            'node_checker_queries':node_result['checker_queries'],'systems':systems,'predicates':predicate_count,
            'candidates':candidate_count,'admitted_candidates':admitted_count,'lp_optima':optima_count,
            'checker_static_stdlib_imports':modules,'checker_static_sibling_imports':[],
            'explorer_bytes':(ROOT/'explorer.html').stat().st_size,'explorer_sha256':freeze.sha(ROOT/'explorer.html'),
            'freeze':after,'holdout':receipt}
    (verification/'latest.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError) as exc:
        print(json.dumps({'status':'rejected','reason':str(exc)}),file=sys.stderr)
        raise SystemExit(1)
