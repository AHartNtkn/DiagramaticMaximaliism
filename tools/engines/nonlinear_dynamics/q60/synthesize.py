#!/usr/bin/env python3
"""Derive a finite certificate from raw symbolic equations and mathematical queries."""
import argparse
import json
from pathlib import Path
from kernel import Kernel, Unsupported
from symbolic import digest


def synthesize(spec,disabled=()):
    from flow_rules import derive_flow
    from geometry_rules import derive_convex,derive_curve
    from distribution_rules import derive_distribution
    handlers={'flow':derive_flow,'convex':derive_convex,'curve':derive_curve,'distribution':derive_distribution}
    k=None
    try:
        k=Kernel(spec,disabled)
        if spec.get('kind') not in handlers:raise Unsupported('no inference rule for mathematical input type')
        witness=handlers[spec['kind']](spec,k)
        result={'schema':'q60-certificate-v1','input_sha256':digest(spec),'status':'certified',
                'witness':witness,'trace':k.trace}
    except Unsupported as exc:
        result={'schema':'q60-diagnostic-v1','input_sha256':digest(spec),'status':'uncertified',
                'reason':str(exc),'completed_primitive_trace':k.trace if k else []}
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input');parser.add_argument('--out',required=True)
    parser.add_argument('--disable',action='append',default=[],choices=['differentiate','eliminate','nullspace','interval'])
    args=parser.parse_args()
    spec=json.loads(Path(args.input).read_text())
    result=synthesize(spec,args.disable)
    Path(args.out).parent.mkdir(parents=True,exist_ok=True)
    Path(args.out).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':result['status'],'input_sha256':result['input_sha256'],
                      **({'reason':result['reason']} if 'reason' in result else {})},sort_keys=True))
    return 0 if result['status']=='certified' else 1


if __name__=='__main__':raise SystemExit(main())
