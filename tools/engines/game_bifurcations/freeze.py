#!/usr/bin/env python3
"""Freeze executable sources, verify them, then generate a fresh game.

Local SHA-256 records certify byte identity and the logged sequence. They do
not claim an independently trusted timestamp or an externally supplied game.
"""
import argparse
import ast
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import secrets
import re

def stamp():
    return datetime.now(timezone.utc).isoformat()

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def code_files(root):
    return sorted(p for p in root.rglob('*') if p.is_file() and
                  (p.suffix in ['.py','.js','.mjs','.cjs','.html','.htm'] or p.name=='requirements.txt') and
                  p != root/'explorer.html' and
                  '__pycache__' not in p.parts)

def record(root,path):
    return {'path':str(path.relative_to(root)),'sha256':digest(path),'bytes':path.stat().st_size}

def verify_html_template(root):
    html=(root/'explorer.html').read_text()
    literals={}
    for statement in ast.parse((root/'build_explorer.py').read_text()).body:
        if isinstance(statement,ast.Assign):
            for target in statement.targets:
                if isinstance(target,ast.Name) and target.id in ['PAGE','STYLE']:
                    literals[target.id]=ast.literal_eval(statement.value)
    if set(literals)!={'PAGE','STYLE'}:
        raise ValueError('frozen HTML template literals are absent')
    matches=list(re.finditer(r'<script id="q66-data" type="application/json">([\s\S]*?)</script>',html))
    if len(matches)!=1:
        raise ValueError('HTML must have exactly one declared data script')
    data=matches[0].group(1)
    json.loads(data)
    substitutions={'STYLE':literals['STYLE'],'DATA':data,
                   'JAVASCRIPT':(root/'explorer.js').read_text()}
    expected=re.sub(r'__(STYLE|DATA|JAVASCRIPT)__',lambda m:substitutions[m.group(1)],literals['PAGE'])
    if html!=expected:
        raise ValueError('HTML executable code or template differs from frozen sources')

def create(root):
    root=Path(root).resolve(); target=root/'freeze-manifest.json'
    if target.exists():
        raise ValueError('freeze already exists; replacement is forbidden')
    if (root/'controls'/'holdout.json').exists():
        raise ValueError('holdout must not exist before freeze')
    files=code_files(root)
    if not files:
        raise ValueError('nothing executable to freeze')
    data={'schema':'q66/freeze1','created_utc':stamp(),
          'files':[record(root,p) for p in files],
          'initial_controls':[record(root,p) for p in sorted((root/'controls').glob('*.json'))],
          'holdout_policy':'Only after verifying this manifest, draw OS entropy and encode a new rational 3x3 game; run unchanged sources.',
          'timestamp_scope':'local recorded time; no third-party timestamp attestation'}
    if (root/'explorer.html').exists():
        if (root/'build_explorer.py').exists() and (root/'explorer.js').exists():
            data['html_mode']='frozen-template-with-mutable-json-data'
            verify_html_template(root)
        else:
            data['html_mode']='frozen-bytes'
            data['static_html']=record(root,root/'explorer.html')
    else:
        data['html_mode']='absent'
    target.write_text(json.dumps(data,indent=2)+'\n')
    (root/'freeze-manifest.sha256').write_text(digest(target)+'  freeze-manifest.json\n')
    return verify(root)

def verify(root):
    root=Path(root).resolve(); target=root/'freeze-manifest.json'
    data=json.loads(target.read_text())
    if data['schema']!='q66/freeze1':
        raise ValueError('unknown manifest schema')
    recorded=data['files']+data['initial_controls']+([data['static_html']] if 'static_html' in data else [])
    for entry in recorded:
        path=(root/entry['path']).resolve()
        if not path.is_relative_to(root) or path==root:
            raise ValueError('invalid manifest path')
        if not path.is_file() or path.stat().st_size!=entry['bytes'] or digest(path)!=entry['sha256']:
            raise ValueError('frozen bytes changed: '+entry['path'])
    actual={str(p.relative_to(root)) for p in code_files(root)}
    expected={v['path'] for v in data['files']}
    if actual!=expected:
        raise ValueError('executable source inventory changed')
    initial={v['path'] for v in data['initial_controls']}
    actual_inputs={str(p.relative_to(root)) for p in (root/'controls').glob('*.json')}
    if actual_inputs-initial-{'controls/holdout.json'}:
        raise ValueError('unrecorded non-holdout input added')
    checksum=(root/'freeze-manifest.sha256').read_text().split()[0]
    if digest(target)!=checksum:
        raise ValueError('manifest differs from recorded digest')
    receipt=root/'results'/'holdout-receipt.json'
    if (root/'controls'/'holdout.json').exists()!=receipt.exists():
        raise ValueError('holdout input and post-freeze receipt must exist together')
    if receipt.exists():
        r=json.loads(receipt.read_text())
        if r['manifest_sha256']!=checksum or digest(root/'controls'/'holdout.json')!=r['input_sha256']:
            raise ValueError('holdout receipt mismatch')
    if data.get('html_mode')=='frozen-template-with-mutable-json-data':
        verify_html_template(root)
    elif data.get('html_mode')=='absent' and (root/'explorer.html').exists():
        raise ValueError('an unfrozen executable HTML artifact was added')
    return {'verified':True,'files':len(data['files']),'initial_controls':len(initial),
            'manifest_sha256':checksum,'html_mode':data.get('html_mode','absent')}

def generate_holdout(root,entropy=None):
    root=Path(root).resolve(); verified=verify(root)
    path=root/'controls'/'holdout.json';receipt=root/'results'/'holdout-receipt.json'
    if path.exists() or receipt.exists():
        raise ValueError('post-freeze holdout already exists')
    seed=secrets.token_bytes(32) if entropy is None else entropy
    if not isinstance(seed,bytes) or len(seed)!=32:
        raise ValueError('32-byte entropy required')
    bits=hashlib.sha256(b'Q66 post-freeze game'+seed).digest()
    a,b,c,d,e,f=[1+int.from_bytes(bits[2*i:2*i+2],'big')%11 for i in range(6)]
    A=[[0,-a,b],[c,0,-d],[-e,f,0]]
    B=[[-v for v in row] for row in A]
    names=[bits[12+2*i:14+2*i].hex() for i in range(6)]
    # Indices are prefixed so a rare repeated digest fragment cannot collapse labels.
    game={'kind':'normal','id':'holdout','title':'Post-freeze asymmetric cyclic game',
          'players':['agent-'+seed[:3].hex(),'agent-'+seed[3:6].hex()],
          'strategies':[[str(i)+'-'+names[i] for i in range(3)],
                        [str(i)+'-'+names[i+3] for i in range(3)]],
          'A':[[str(v) for v in row] for row in A],
          'B':[[str(v) for v in row] for row in B],
          'provenance':{'manifest_sha256':verified['manifest_sha256'],
                        'generation':'six positive integer cyclic rates from a fresh SHA-256 entropy digest'}}
    path.write_text(json.dumps(game,indent=2)+'\n')
    result={'schema':'q66/holdout-receipt1','generated_utc':stamp(),
            'manifest_sha256':verified['manifest_sha256'],'input_sha256':digest(path),
            'entropy_hex':seed.hex(),'generator_file':'freeze.py',
            'code_verified_before_encoding':True,
            'blindness_scope':'The actual payoff tensor was generated after source freeze. The generator class was specified beforehand. No external secrecy or trusted timestamp is claimed.'}
    receipt.parent.mkdir(exist_ok=True)
    receipt.write_text(json.dumps(result,indent=2)+'\n')
    verify(root)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['create','verify','holdout'])
    parser.add_argument('--directory',default=str(Path(__file__).resolve().parent))
    args=parser.parse_args()
    result={'create':create,'verify':verify,'holdout':generate_holdout}[args.action](Path(args.directory))
    print(json.dumps(result))

if __name__=='__main__':main()
