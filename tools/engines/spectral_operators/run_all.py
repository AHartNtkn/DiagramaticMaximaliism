#!/usr/bin/env python3
"""Reproduce synthesis, exact isolated verification, unit tests and Node agreement."""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def run(args,cwd=ROOT,env=None):
    result=subprocess.run(args,cwd=cwd,env=env,text=True,capture_output=True)
    if result.returncode:
        raise RuntimeError('command failed: '+repr(args)+'\n'+result.stdout+'\n'+result.stderr)
    return {'command':args,'stdout':result.stdout,'stderr':result.stderr,'returncode':result.returncode}

def source_imports():
    allowed=sys.stdlib_module_names; names=[]
    for path in (ROOT/'synth.py',ROOT/'checker.py',ROOT/'freeze.py',ROOT/'run_all.py'):
        tree=ast.parse(path.read_text())
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): modules=[a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom):
                if n.level: raise ValueError('sibling import: '+path.name)
                modules=[n.module]
            else: continue
            for mod in modules:
                if mod.split('.')[0] not in allowed: raise ValueError('nonstdlib import: '+mod)
                names.append(mod)
    return sorted(set(names))

class EmbedParser(HTMLParser):
    def __init__(self): super().__init__(); self.data=False;self.chunks=[];self.external=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='script' and a.get('id')=='certificate': self.data=True
        for key in ('src','href'):
            if key in a and not a[key].startswith('#'): self.external.append(a[key])
    def handle_endtag(self,tag):
        if tag=='script': self.data=False
    def handle_data(self,text):
        if self.data:self.chunks.append(text)

def html_check(path,cert):
    content=path.read_text(); p=EmbedParser();p.feed(content)
    if json.loads(''.join(p.chunks))!=cert: raise ValueError('HTML certificate differs')
    urls=set(re.findall(r'https?://[^\s\"\'<>`]+',content))
    if urls-{'http://www.w3.org/2000/svg'} or p.external: raise ValueError('external URL or asset in offline workbench')
    return {'bytes':path.stat().st_size,'external_non_svg_urls':0,'embedded_certificate_equal':True}

def load_inputs(root,pre_freeze):
    names=['base-input.json']
    if not pre_freeze:
        holdout_path=root/'data/holdout-input.json'
        if not holdout_path.exists():raise ValueError('final replay requires post-freeze holdout input')
        holdout=json.loads(holdout_path.read_text())
        if not any(row.get('world')==4 for row in holdout.get('matrices',[])+holdout.get('families',[])):
            raise ValueError('holdout must supply world 4')
        names.append('holdout-input.json')
    data={'schema':'q80.input.v1','matrices':[],'families':[]}
    for name in names:
        d=json.loads((root/'data'/name).read_text())
        if d.get('schema')!='q80.input.v1':raise ValueError('input schema: '+name)
        for key in ('matrices','families'):data[key].extend(d[key])
    return names,data

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pre-freeze',action='store_true',help='test before committing the manifest')
    ap.add_argument('--clean-room',action='store_true',help='also reproduce synthesis in a fresh source directory')
    ap.add_argument('--refresh',action='store_true',help='write canonical combined input, certificate and workbench outputs')
    args=ap.parse_args()
    report={'started_utc':datetime.now(timezone.utc).isoformat(),'python':sys.version.split()[0],'node':run(['node','--version'])['stdout'].strip(),'commands':[],'stdlib_imports':source_imports()}
    if not args.pre_freeze: report['freeze']=json.loads(run([sys.executable,'freeze.py'])['stdout'])
    names,data=load_inputs(ROOT,args.pre_freeze)
    report['inputs']=names
    with tempfile.TemporaryDirectory(prefix='q80-replay-') as temp:
        t=Path(temp); input_path=t/'input.json';cert_path=t/'certificate.json';html_path=t/'workbench.html'
        input_path.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
        report['commands'].append(run([sys.executable,str(ROOT/'synth.py'),str(input_path),str(cert_path),'--html',str(html_path)]))
        cert=json.loads(cert_path.read_text());report['html']=html_check(html_path,cert)
        report['commands'].append(run([sys.executable,'-m','unittest','discover','-s','tests','-v']))
        node_env=os.environ.copy();node_env['Q80_CERT']=str(cert_path)
        report['commands'].append(run(['node','--test','tests/test_workbench.js'],env=node_env))
        empty=t/'isolated';empty.mkdir()
        for src,dest in ((ROOT/'checker.py','checker.py'),(cert_path,'certificate.json'),(input_path,'input.json')):shutil.copy2(src,empty/dest)
        replay=run([sys.executable,'-I','checker.py','certificate.json','--input','input.json'],cwd=empty)
        report['commands'].append(replay);report['verified']=json.loads(replay['stdout'])
        report['isolated_directory_files']=sorted(p.name for p in empty.iterdir())
        if args.clean_room:
            clean=t/'clean';clean.mkdir()
            for rel in ('synth.py','workbench.js','workbench.html.in'):shutil.copy2(ROOT/rel,clean/rel)
            report['commands'].append(run([sys.executable,'-I','synth.py',str(input_path),'certificate.json','--html','workbench.html'],cwd=clean))
            for name,original in (('certificate.json',cert_path),('workbench.html',html_path)):
                if (clean/name).read_bytes()!=original.read_bytes():raise ValueError('clean-room output differs: '+name)
            report['clean_room_byte_identical']=['certificate.json','workbench.html']
        targets=[(input_path,ROOT/'results/input.json'),(cert_path,ROOT/'results/certificate.json'),(html_path,ROOT/'workbench.html')]
        for src,dst in targets:
            if args.refresh:shutil.copy2(src,dst)
            elif not dst.exists() or dst.read_bytes()!=src.read_bytes():raise ValueError('canonical output differs; regenerate with --refresh: '+str(dst))
        report['output_sha256']={dst.relative_to(ROOT).as_posix():sha(dst) for _,dst in targets}
        report['matrix_summary']=[{'id':r['input']['id'],'world':r['input']['world'],'stable':r['stable'],'contractive':r['contractive'],'diagonalizable':r['diagonalizable'],'peak_norm2':r['orbit']['norm2'][r['orbit']['peak_index']],'normal_defect2':r['normal_defect2']} for r in cert['records']]
        report['family_summary']=[{'id':f['input']['id'],'valid':f['valid'],'winding':f['winding'],'swap':f['swap']} for f in cert['families']]
        report['grid_status_counts']={s:sum(c['status']==s for r in cert['records'] if r['grid'] for c in r['grid']['cells']) for s in ('inside','outside','boundary')}
    if not args.pre_freeze:
        report['freeze_after']=json.loads(run([sys.executable,'freeze.py'])['stdout'])
        if report['freeze']!=report['freeze_after']:raise ValueError('manifest changed during replay')
    report['finished_utc']=datetime.now(timezone.utc).isoformat();report['passed']=True
    path=ROOT/'results'/('pre-freeze-verification.json' if args.pre_freeze else 'verification.json')
    path.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('passed','verified','grid_status_counts','family_summary')},sort_keys=True))
if __name__=='__main__':main()
