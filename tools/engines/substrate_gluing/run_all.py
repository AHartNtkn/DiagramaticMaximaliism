#!/usr/bin/env python3
"""Reproduce every Q81 claim, interactive agreement, and forged-certificate rejection."""
import argparse
import ast
from html.parser import HTMLParser
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import forgeries
import freeze
import worlds

ROOT=Path(__file__).resolve().parent


def run(command,cwd=ROOT,input_text=None,allowed=(0,)):
    p=subprocess.run(command,cwd=cwd,input=input_text,capture_output=True,text=True,timeout=60)
    if p.returncode not in allowed:
        raise ValueError('command failed: '+repr(command)+'\n'+p.stdout+'\n'+p.stderr)
    return p


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def checker_import_audit(path):
    tree=ast.parse(Path(path).read_text());modules=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):modules += [n.name.split('.')[0] for n in node.names]
        elif isinstance(node,ast.ImportFrom):
            if node.level or node.module is None:raise ValueError('checker has a relative import')
            modules.append(node.module.split('.')[0])
        elif isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in ('__import__','exec','eval'):
            raise ValueError('checker has dynamic code/import execution')
    nonstdlib=sorted(set(modules)-sys.stdlib_module_names)
    if nonstdlib:raise ValueError('checker nonstdlib import: '+str(nonstdlib))
    return {'stdlib_modules':sorted(set(modules)),'sibling_imports':[],'dynamic_execution':False}


class Resources(HTMLParser):
    def __init__(self):super().__init__();self.external=[]
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('src','href','srcset','action') and v and not v.startswith('#'):
                self.external.append([tag,k,v])


def require(condition,message):
    if not condition:raise ValueError(message)


def install_or_compare(path,content,build):
    path=Path(path)
    if build:
        path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(content)
    else:
        require(path.is_file(),'missing delivered artifact: '+str(path)+'; use --build to generate it')
        require(path.read_bytes()==content,'delivered artifact differs from exact rebuild: '+str(path))


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-holdout',action='store_true')
    parser.add_argument('--build',action='store_true',help='Explicitly rebuild outputs; default verifies existing bytes before replay')
    args=parser.parse_args(argv)
    try:
        manifest_path=ROOT/freeze.NAME
        frozen=read(manifest_path) if manifest_path.exists() else None
        if frozen:freeze.verify_manifest(ROOT,frozen)
        if args.require_holdout:require(frozen is not None,'holdout replay requires source freeze')
        # Never silently repair a delivered input or output during verification.
        paths=[]
        with tempfile.TemporaryDirectory(prefix='q81-fixtures-') as tmp:
            for generated in sorted(worlds.write_worlds(tmp)):
                target=ROOT/'inputs'/generated.name
                install_or_compare(target,generated.read_bytes(),args.build);paths.append(target)
        if frozen:freeze.verify_manifest(ROOT,frozen)
        receipt_path=ROOT/'holdout/selection-receipt.json'
        receipt=freeze.verify_holdout(ROOT) if receipt_path.exists() else None
        if args.require_holdout:require(receipt is not None,'blind holdout is absent')
        if receipt:paths.append(ROOT/receipt['input_path'])
        suite=run([sys.executable,'-m','unittest','discover','-s',str(ROOT),'-p','test_*.py','-q'])
        count=re.search(r'Ran (\d+) tests?',suite.stderr)
        require(count is not None,'unit runner did not report a test count')
        audit=checker_import_audit(ROOT/'checker.py')
        out=ROOT/'certificates';out.mkdir(exist_ok=True)
        records=[];pairs=[];replays=[]
        with tempfile.TemporaryDirectory(prefix='q81-isolated-') as tmp:
            isolated=Path(tmp)/'checker.py';shutil.copyfile(ROOT/'checker.py',isolated)
            require(freeze.sha(isolated)==freeze.sha(ROOT/'checker.py'),'checker copy differs')
            for n,inp in enumerate(paths):
                spec=read(inp)
                target=out/(inp.stem+'.json')
                require(target not in [p[1] for p in pairs],'duplicate input basename')
                generated=Path(tmp)/f'generated-{n}.json'
                run([sys.executable,'-I',str(ROOT/'engine.py'),str(inp),'--out',str(generated)])
                install_or_compare(target,generated.read_bytes(),args.build)
                cert=read(target)
                check=run([sys.executable,'-I',str(isolated),str(inp),str(target)],cwd=tmp)
                require(json.loads(check.stdout)=={'ok':True,'id':spec['id']},'unexpected checker result')
                records.append((spec,cert));pairs.append((inp,target))
                replays.append({'id':spec['id'],'input':inp.relative_to(ROOT).as_posix(),
                                'certificate':target.relative_to(ROOT).as_posix(),'checker_exit':0})
            attacks=forgeries.make_forgeries(records);rejections=[]
            for i,attack in enumerate(attacks):
                ip=Path(tmp)/f'attack-{i}-input.json';cp=Path(tmp)/f'attack-{i}-certificate.json'
                ip.write_text(json.dumps(attack['spec']));cp.write_text(json.dumps(attack['certificate']))
                check=run([sys.executable,'-I',str(isolated),str(ip),str(cp)],cwd=tmp,allowed=(1,))
                rejections.append({'name':attack['name'],'input_id':attack['spec']['id'],
                                   'checker_exit':check.returncode,'rejected':True})
        html=ROOT/'workbench.html'
        command=[sys.executable,str(ROOT/'workbench.py'),'--inputs',*[str(p[0]) for p in pairs],
                 '--certificates',*[str(p[1]) for p in pairs],'--out',str(html)]
        with tempfile.TemporaryDirectory(prefix='q81-html-repeat-') as tmp:
            generated=Path(tmp)/'generated.html';build_command=list(command);build_command[-1]=str(generated);run(build_command)
            install_or_compare(html,generated.read_bytes(),args.build)
            repeated=Path(tmp)/'workbench.html';again=list(command);again[-1]=str(repeated);run(again)
            require(html.read_bytes()==repeated.read_bytes(),'HTML build is nondeterministic')
        page=Resources();page.feed(html.read_text())
        require(not page.external,'HTML references external resources')
        urls=set(re.findall(r'https?://[^\s"\'<>]+',html.read_text()))
        require(urls<= {'http://www.w3.org/2000/svg'},'non-SVG URLs in offline page: '+repr(sorted(urls)))
        node=[shutil.which('node') or 'node',str(ROOT/'test_workbench.js'),str(html)]
        for inp,cert in pairs:node += [str(inp),str(cert)]
        interactive=json.loads(run(node).stdout)
        require(interactive['worlds']==len(pairs),'not all worlds reached the UI tests')
        if frozen:freeze.verify_manifest(ROOT,frozen)
        if receipt:freeze.verify_holdout(ROOT)
        report={'status':'ok','mode':'build_and_verify' if args.build else 'verify_delivered_artifacts','python':sys.version.split()[0],
                'node':run([shutil.which('node') or 'node','--version']).stdout.strip(),
                'unit_tests':int(count.group(1)),'isolated_replays':replays,'forgery_rejections':rejections,
                'checker_import_audit':audit,'interactive':interactive,
                'offline_html':{'path':'workbench.html','bytes':html.stat().st_size,'sha256':freeze.sha(html),
                                'external_resources':0,'non_svg_urls':0,'byte_identical_rebuild':True},
                'freeze':None if frozen is None else {'files':len(frozen['files']),'sha256':freeze.sha(manifest_path),
                                                     'before':True,'after':True},
                'holdout':None if receipt is None else {'input':receipt['input_path'],'sha256':receipt['input_sha256'],
                                                      'freeze_sha256':receipt['freeze_sha256'],'verified':True}}
        (ROOT/'replay-report.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report,indent=2));return 0
    except (ValueError,OSError,KeyError,TypeError,subprocess.TimeoutExpired) as exc:
        print(json.dumps({'status':'failed','error':str(exc)}),file=sys.stderr);return 1


if __name__=='__main__':raise SystemExit(main())
