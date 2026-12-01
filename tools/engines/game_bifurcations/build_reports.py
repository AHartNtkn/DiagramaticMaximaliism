#!/usr/bin/env python3
"""Generate every certificate from raw controls, with no game-name branches."""
import argparse
import json
from pathlib import Path
from fractions import Fraction as F
from exact import encode
from synth import synthesize
from parameters import analyze_family,evaluate_family

ROOT=Path(__file__).resolve().parent

def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2)+'\n')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',default=str(ROOT))
    args=p.parse_args(); root=Path(args.directory)
    records=[]
    for path in sorted((root/'controls').glob('*.json')):
        spec=json.loads(path.read_text())
        if spec['kind']=='family':
            report=analyze_family(spec)
            target=root/'strata'/(spec['id']+'.json')
            write(target,report)
            records.append({'file':str(target.relative_to(root)),'kind':'strata',
                            'sigma':report['sigma']})
            for i,t in enumerate(spec.get('samples',[])):
                normal=encode(evaluate_family(spec,F(t)))
                sample={'kind':'normal','id':spec['id']+'__'+str(i),
                        'title':spec.get('title',spec['id'])+' at t='+t,
                        'family_id':spec['id'],'parameter':str(F(t)),**normal}
                result=synthesize(sample)
                target=root/'certificates'/(sample['id']+'.json')
                write(target,result)
                records.append({'file':str(target.relative_to(root)),'kind':'fixed',
                                'cardinality':result['nash']['cardinality']})
        elif spec['kind'] in ['normal','tree']:
            result=synthesize(spec)
            target=root/'certificates'/(spec['id']+'.json')
            write(target,result)
            records.append({'file':str(target.relative_to(root)),'kind':'fixed',
                            'cardinality':result['nash']['cardinality']})
        else:
            records.append({'input':str(path.relative_to(root)),'kind':'boundary',
               'status':'unsupported by the two-player implementation; see PROOFS.md'})
    write(root/'results'/'report-index.json',records)
    print(json.dumps({'fixed':sum(r['kind']=='fixed' for r in records),
                      'strata':sum(r['kind']=='strata' for r in records),
                      'boundaries':sum(r['kind']=='boundary' for r in records)}))

if __name__=='__main__':
    main()
