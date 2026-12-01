#!/usr/bin/env python3
"""Generate, independently check, and render a continuous specification."""
import argparse
import json
from pathlib import Path
import sys
from engine import derive
from checker import check,CheckError


def no_duplicates(pairs):
    data={}
    for key,value in pairs:
        if key in data:raise ValueError('duplicate JSON key: '+key)
        data[key]=value
    return data


def load(path):
    with Path(path).open(encoding='utf-8') as stream:return json.load(stream,object_pairs_hook=no_duplicates)


def write(path,data):
    Path(path).write_text(json.dumps(data,sort_keys=True,indent=2)+'\n',encoding='utf-8')


def run(spec,outdir,disabled=(),draw=True):
    outdir=Path(outdir);outdir.mkdir(parents=True,exist_ok=True)
    write(outdir/'spec.json',spec)
    try:
        certificate=derive(spec,disabled=disabled)
        write(outdir/'certificate.json',certificate)
        verification=check(spec,certificate)
    except (ValueError,KeyError,NotImplementedError,TypeError) as exc:
        verification={'accepted':False,'error':str(exc),'disabled':sorted(disabled)}
        write(outdir/'verification.json',verification)
        return verification
    write(outdir/'verification.json',verification)
    if draw:
        from render import render
        paths=render(spec,certificate,outdir)
        write(outdir/'views.json',{'files':[str(p) for p in paths]})
    return verification


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--disable',choices=['pullback','critical','levels'],action='append',default=[])
    parser.add_argument('--no-render',action='store_true')
    args=parser.parse_args()
    try:result=run(load(args.spec),args.out,set(args.disable),not args.no_render)
    except (OSError,ValueError) as exc:
        print(json.dumps({'accepted':False,'error':str(exc)}));return 1
    print(json.dumps({'accepted':result['accepted'],'output':str(args.out),
                      'obligations':len(result.get('obligations',[])),
                      **({'error':result['error']} if 'error'in result else {})},sort_keys=True))
    return 0 if result['accepted'] else 1


if __name__=='__main__':sys.exit(main())
