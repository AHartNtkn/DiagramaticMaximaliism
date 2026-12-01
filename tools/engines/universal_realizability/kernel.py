#!/usr/bin/env python3
"""Exact certificate producer for the explicitly bounded Q83 doctrine fragment."""
import argparse
import json
from pathlib import Path
from arithmetic import solve_system
from checker import read_json, required_systems, structural_summary, verify

def analyze(document):
    report=structural_summary(document)
    report['certificates']={s['id']:solve_system(s) for s in required_systems(document)}
    verify(document,report)
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input');parser.add_argument('output')
    args=parser.parse_args()
    report=analyze(read_json(args.input))
    Path(args.output).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'written':args.output,'input_sha256':report['input_sha256'],'certificate_count':len(report['certificates'])}))

if __name__=='__main__':main()
