#!/usr/bin/env python3
"""Reproduce Q61 proofs-by-computation, applications, and negative controls."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import freeze
import gallery
from synthesize import write_products


ROOT=Path(__file__).resolve().parent


def command(arguments,logname):
    result=subprocess.run(arguments,cwd=ROOT,capture_output=True,text=True,check=False)
    (ROOT/'reports'/logname).write_text(result.stdout+result.stderr,encoding='utf-8')
    if result.returncode:
        raise RuntimeError('command failed: '+repr(arguments)+'\n'+result.stdout[-5000:]+result.stderr[-5000:])
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--development-only',action='store_true',help='exclude a later holdout source')
    args=parser.parse_args()
    (ROOT/'reports').mkdir(exist_ok=True);(ROOT/'generated').mkdir(exist_ok=True)
    (ROOT/'reports/reproduction.json').write_text(json.dumps(dict(status='running',recorded_utc=datetime.now(timezone.utc).isoformat()))+'\n')
    manifest_path=ROOT/'freeze-manifest.json'
    manifest=json.loads(manifest_path.read_text()) if manifest_path.exists() else None
    if manifest:
        errors=freeze.verify(ROOT,manifest)
        if errors: raise RuntimeError('frozen source changed: '+repr(errors))
    unit=command([sys.executable,'-m','unittest','discover','-s','tests','-v'],'unit-tests.txt')
    import re
    matches=re.findall(r'Ran ([0-9]+) tests?',unit.stderr)
    source_paths=[ROOT/'specs'/f'{name}.json' for name in ('algebra','order','probability','mechanical','polynomial_probe')]
    source_paths.extend(sorted((ROOT/'regressions').glob('*.json')))
    if not args.development_only and (ROOT/'holdout/spec.json').exists(): source_paths.append(ROOT/'holdout/spec.json')
    products=[write_products(json.loads(path.read_text()),ROOT/'generated') for path in source_paths]
    checked=command([sys.executable,'-I','checker.py','--require-exposure',*[p['certificate'] for p in products]],'checker.txt')
    checker_reports=[json.loads(line) for line in checked.stdout.splitlines() if line.strip()]
    if len(checker_reports)!=len(products) or any(r['status']!='accepted' for r in checker_reports):
        raise RuntimeError('incomplete checker output')
    experiments=command([sys.executable,'experiments.py'],'experiments.txt')
    experiment_summary=json.loads(experiments.stdout)
    finite_client=None
    if (ROOT/'verify_finite_client.py').exists():
        client=command([sys.executable,'-I','verify_finite_client.py'],'finite-client.txt')
        finite_records=[json.loads(line) for line in client.stdout.splitlines() if line.strip()]
        if not finite_records or finite_records[-1].get('status')!='ok':
            raise RuntimeError('incomplete finite client verification output')
        finite_client=finite_records[-1]
    client=command(['node','test_dom.mjs',*[p['certificate'] for p in products]],'node-dom.txt')
    node_report=json.loads(client.stdout)
    displayed=[p['html'] for p in products if p['id']!='polynomial_probe']
    (ROOT/'Q61-views.html').write_text(gallery.render(displayed),encoding='utf-8')
    if manifest:
        errors=freeze.verify(ROOT,manifest)
        if errors: raise RuntimeError('engine changed during reproduction: '+repr(errors))
    files={Path(p[key]).relative_to(ROOT).as_posix():hashlib.sha256(Path(p[key]).read_bytes()).hexdigest()
           for p in products for key in ('certificate','html')}
    files['Q61-views.html']=hashlib.sha256((ROOT/'Q61-views.html').read_bytes()).hexdigest()
    report=dict(status='ok',recorded_utc=datetime.now(timezone.utc).isoformat(),
                python=sys.version.split()[0],node=subprocess.check_output(['node','--version'],text=True).strip(),
                unit_tests=int(matches[-1]) if matches else None,
                certificates=checker_reports,experiments=experiment_summary,
                finite_client=finite_client,node_dom=node_report,
                freeze_verified=bool(manifest),freeze_aggregate=manifest['aggregate_sha256'] if manifest else None,
                holdout_included=not args.development_only and (ROOT/'holdout/spec.json').exists(),
                generated_sha256=files)
    (ROOT/'reports/reproduction.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(dict(status='ok',unit_tests=report['unit_tests'],certificates=len(products),
                          mutation_rejections=experiment_summary['mutation_rejections'],
                          incomplete_gesture_diagnoses=experiment_summary['incomplete_gesture_diagnoses'],
                          node_dom=node_report,finite_client=finite_client,
                          freeze_verified=bool(manifest),holdout_included=report['holdout_included']),sort_keys=True))


if __name__=='__main__':
    try:
        main()
    except Exception as error:
        (ROOT/'reports').mkdir(exist_ok=True)
        (ROOT/'reports/reproduction.json').write_text(json.dumps(dict(status='failed',recorded_utc=datetime.now(timezone.utc).isoformat(),exception_type=type(error).__name__,error=str(error)),indent=2)+'\n')
        raise
