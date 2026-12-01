#!/usr/bin/env python3
"""Assemble standalone Q61 pages into an offline, self-contained gallery."""
import argparse
import base64
import html
import json
from pathlib import Path


def render(paths):
    pages=[]
    for path in map(Path,paths):
        pages.append({'name':path.stem.replace('_',' '),'html':base64.b64encode(path.read_bytes()).decode('ascii')})
    if not pages: raise ValueError('gallery needs at least one application')
    payload=json.dumps(pages,separators=(',',':')).replace('<','\\u003c')
    buttons=''.join(f'<button data-index="{i}">{html.escape(page["name"])}</button>' for i,page in enumerate(pages))
    return '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Q61 · Certified live mathematical interfaces</title>
<style>body{margin:0;font:15px system-ui;background:#f3f5f6;color:#172536}header{padding:15px 20px;background:white;border-bottom:1px solid #d9e0e5;display:flex;align-items:center;gap:16px;flex-wrap:wrap}strong{font-size:16px}nav{display:flex;gap:7px;flex-wrap:wrap}button{font:inherit;border:1px solid #b9c6cd;border-radius:6px;padding:7px 12px;background:white;cursor:pointer;text-transform:capitalize}button[aria-pressed=true]{background:#19736f;color:white;border-color:#19736f}iframe{width:100%;height:calc(100vh - 80px);border:0;display:block}p{font-size:12px;margin:0;color:#5c6c7b}</style></head>
<body><header><strong>Q61 · Interactive controls</strong><nav>'''+buttons+'''</nav><p>All applications run offline. Exact certificates and the checker accompany this gallery.</p></header>
<iframe id="app" title="Selected mathematical interface" sandbox="allow-scripts"></iframe>
<script>const pages='''+payload+''';const frame=document.getElementById('app');function select(i){frame.srcdoc=new TextDecoder().decode(Uint8Array.from(atob(pages[i].html),c=>c.charCodeAt(0)));document.querySelectorAll('button').forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));}document.querySelector('nav').addEventListener('click',e=>{const b=e.target.closest('button');if(b)select(Number(b.dataset.index));});select(0);</script></body></html>
'''


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pages',nargs='+',type=Path);parser.add_argument('-o','--output',required=True,type=Path)
    args=parser.parse_args();args.output.write_text(render(args.pages),encoding='utf-8')
    print(json.dumps({'gallery':str(args.output),'pages':len(args.pages)}))


if __name__=='__main__': main()
