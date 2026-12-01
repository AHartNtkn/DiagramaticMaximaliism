#!/usr/bin/env python3
"""Verify HTML bytes, exact scene payloads, checker bindings and absence of remote URLs."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from render import plot_data


class Payload(HTMLParser):
    def __init__(self):super().__init__();self.active=False;self.parts=[];self.expected=None
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='script' and attrs.get('id')=='payload':self.active=True;self.expected=attrs.get('data-sha256')
    def handle_endtag(self,tag):
        if tag=='script':self.active=False
    def handle_data(self,data):
        if self.active:self.parts.append(data)


def sha(value):return hashlib.sha256(value).hexdigest()
def digest(value):return sha(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode())


def verify(html_path,manifest_path,replay=True):
    root=html_path.parent;data=html_path.read_bytes();manifest=json.loads(manifest_path.read_text())
    if manifest['html_sha256']!=sha(data):raise ValueError('HTML digest mismatch')
    text=data.decode()
    if re.search(r'(?:https?|wss?)://',text):raise ValueError('external URL in offline HTML')
    parser=Payload();parser.feed(text);raw=''.join(parser.parts)
    if sha(raw.encode())!=parser.expected or parser.expected!=manifest['payload_sha256']:raise ValueError('embedded payload digest mismatch')
    payload=json.loads(raw);records=[]
    for entry in payload['scenes']:
        if sha(entry['encoded'].encode())!=entry['sha256']:raise ValueError('scene digest mismatch')
        scene=json.loads(entry['encoded']);name=scene['id'];records.append({'id':name,'sha256':entry['sha256']})
        original=json.loads((root/'artifacts'/(name+'.input.json')).read_text())
        cert=json.loads((root/'artifacts'/(name+'.certificate.json')).read_text())
        verdict=json.loads((root/'artifacts'/(name+'.verdict.json')).read_text())
        if scene['spec']!=original or scene['verdict']!=verdict or scene['certificate_sha256']!=digest(cert):raise ValueError('scene is not bound to its source files')
        if scene['plot']!=plot_data(original,cert):raise ValueError('scene plot differs from the frozen renderer applied to its exact input and certificate')
        if verdict['status']=='Certified':
            if verdict['input_sha256']!=digest(original) or verdict['certificate_sha256']!=digest(cert):raise ValueError('verdict binding mismatch')
        if replay:
            with tempfile.TemporaryDirectory(prefix='q60-gallery-verdict-') as temporary:
                replay_path=Path(temporary)/'verdict.json'
                command=[sys.executable,'-I',str(root/'checker.py'),str(root/'artifacts'/(name+'.input.json')),str(root/'artifacts'/(name+'.certificate.json')),'--out',str(replay_path)]
                result=subprocess.run(command,capture_output=True,text=True,timeout=120)
                if (result.returncode==0)!=(verdict['status']=='Certified'):raise ValueError('isolated replay disagrees with gallery badge')
                if not replay_path.is_file() or json.loads(replay_path.read_text())!=verdict:raise ValueError('isolated replay disagrees with complete gallery verdict')
    if records!=manifest['scenes']:raise ValueError('scene inventory mismatch')
    expected={path.stem for path in (root/'specs').glob('*.json')}
    if (root/'holdout'/'spec.json').is_file():expected.add('holdout')
    observed=[record['id'] for record in records]
    if len(observed)!=len(set(observed)) or set(observed)!=expected:raise ValueError('gallery omits or duplicates a required development or holdout scene')
    return {'status':'verified','views':len(records),'html_sha256':sha(data),'external_urls':0,'isolated_badge_replay':replay,'complete_verdict_replay':replay}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('html',nargs='?',type=Path,default=Path(__file__).resolve().parent/'Q60-views.html')
    parser.add_argument('--no-replay',action='store_true');parser.add_argument('--out',type=Path)
    args=parser.parse_args();report=verify(args.html,args.html.parent/'view-digests.json',not args.no_replay)
    if args.out:args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(report,sort_keys=True))
