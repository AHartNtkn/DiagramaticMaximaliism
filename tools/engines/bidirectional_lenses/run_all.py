"""Reproduce exact compilation, unit tests, isolated checking and Node UI tests.

Default execution requires the source manifest. --pre-freeze is used only for
the disclosed controls before the fourth mathematical system is selected.
Native graphical-browser testing is optional; Node runtime and event tests are
mandatory and do not depend on a browser installation.
"""
import argparse
import ast
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pre-freeze',action='store_true')
    parser.add_argument('--browser',action='store_true')
    parser.add_argument('--report',default='verification-report.json')
    args=parser.parse_args()
    import build_inputs
    import engine
    import freeze
    steps=[]

    def command(name,argv):
        start=time.monotonic()
        out=subprocess.run(argv,cwd=ROOT,text=True,capture_output=True)
        step={'name':name,'command':argv,'exit_code':out.returncode,
              'seconds':round(time.monotonic()-start,3),'stdout':out.stdout,'stderr':out.stderr}
        steps.append(step)
        if out.returncode:
            print(out.stdout,end='');print(out.stderr,end='',file=sys.stderr)
            raise RuntimeError('Verification failed: '+name)
        print(json.dumps({'gate':name,'status':'passed','seconds':step['seconds']}),flush=True)
        return out.stdout

    initial_freeze=None if args.pre_freeze else freeze.verify()
    controls=build_inputs.build_source()
    control_path=ROOT/'fixtures/controls.json'
    if args.pre_freeze:
        control_path.parent.mkdir(exist_ok=True)
        control_path.write_text(json.dumps(controls,sort_keys=True,indent=2)+'\n')
    elif engine.canonical(json.loads(control_path.read_text()))!=engine.canonical(controls):
        raise ValueError('Frozen disclosed input is not reproduced by its frozen encoder')
    sources=[controls]
    holdout=ROOT/'fixtures/holdout.json'
    if holdout.exists():
        if args.pre_freeze:
            raise ValueError('Pre-freeze execution may not use a selected holdout')
        sources.append(json.loads(holdout.read_text()))
    merged={'schema':'q73-source-v1','worlds':sum((s.get('worlds',[]) for s in sources),[]),
            'lp_models':sum((s.get('lp_models',[]) for s in sources),[])}
    ids=[w['id'] for w in merged['worlds']]
    if len(ids)!=len(set(ids)):
        raise ValueError('Duplicate world ids across controls and holdout')
    (ROOT/'build').mkdir(exist_ok=True);(ROOT/'certificates').mkdir(exist_ok=True)
    (ROOT/'build/all.json').write_text(json.dumps(merged,sort_keys=True,separators=(',',':'))+'\n')
    command('compile_all',[sys.executable,'compiler.py','build/all.json','certificates/all.cert.json','--html','workbench.html'])
    command('compile_controls',[sys.executable,'compiler.py','fixtures/controls.json','certificates/controls.cert.json'])
    command('python_tests',[sys.executable,'-m','unittest','discover','-v'])
    cli=[sys.executable,'-I','-O','checker.py','build/all.json','certificates/all.cert.json']
    if initial_freeze is not None:
        cli.extend(['--manifest','freeze-manifest.json'])
    isolated=json.loads(command('isolated_checker',cli))
    node=json.loads(command('node_exact_replay',['node','test_node.js','build/all.json','certificates/all.cert.json']))
    ui=json.loads(command('node_ui_events',['node','test_ui.js','build/all.json']))
    if holdout.exists():
        command('independent_holdout',[sys.executable,'-I','holdout/verify.py'])
    tree=ast.parse((ROOT/'checker.py').read_text())
    imports=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import):
            imports.extend(a.name.split('.')[0] for a in n.names)
        elif isinstance(n,ast.ImportFrom):
            if n.level or n.module is None:
                raise ValueError('Isolated checker imports a relative module')
            imports.append(n.module.split('.')[0])
    if any(name not in sys.stdlib_module_names for name in imports):
        raise ValueError('Isolated checker has a non-stdlib import')
    html=(ROOT/'workbench.html').read_text()
    if re.search(r'<(?:script|link|img|iframe)[^>]+(?:src|href)\s*=\s*["\'](?:https?:)?//',html,re.I):
        raise ValueError('Offline editor has an external resource dependency')
    if any(token in html for token in ('fetch(', 'XMLHttpRequest(', 'new WebSocket(')):
        raise ValueError('Offline editor has an unexpected network operation')
    browser={'status':'not_run','scope':'Optional native graphical test; Node event and exact replay gates are mandatory.'}
    if args.browser:
        browser=json.loads(command('native_browser',['node','test_browser.js','workbench.html','qa']))
    final_freeze=None if args.pre_freeze else freeze.verify()
    if initial_freeze!=final_freeze:
        raise ValueError('Source freeze changed during replay')
    report={'status':'passed','completed_utc':datetime.now(timezone.utc).isoformat(),
            'python':sys.version,'node':subprocess.check_output(['node','--version'],text=True).strip(),
            'freeze':final_freeze,'holdout_included':holdout.exists(),'isolated_checker':isolated,
            'node_exact':node,'node_ui':ui,'native_browser':browser,
            'checker_imports':sorted(set(imports)),'offline_html_bytes':(ROOT/'workbench.html').stat().st_size,
            'steps':steps}
    (ROOT/args.report).write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','holdout_included','freeze','node_exact','node_ui','native_browser')},sort_keys=True))


if __name__=='__main__':
    main()
