#!/usr/bin/env python3
"""Unified two-limit source -> design -> query -> source-checked certificate interface.

Usage:
  python produce.py compile source.json design.json
  python produce.py query design.json SOURCE TARGET S T certificate.json
  python produce.py check source.json certificate.json [--output checked.json]

S and T are exact expression strings, JSON isolated-root encodings, or @file.json.
A root encoding uses {"polynomial":[constant,...,leading],
"isolating_interval":[lo,hi]}. The module adapts this convention for each engine.
Unsupported source classes produce explicit JSON status "unsupported", exit 2.
They are never reported as mathematical refusals.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import arm
import hybrid
import pl

DESIGN_FORMAT='budgeted-motion-design-envelope-v1'
CERTIFICATE_FORMAT='budgeted-motion-certificate-envelope-v1'
RESULT_FORMAT='budgeted-motion-result-v1'
CHECK_FORMAT='budgeted-motion-check-result-v1'
ENGINES={'arm':arm,'pl':pl,'hybrid':hybrid}
UNSUPPORTED=(arm.Unsupported,pl.Unsupported,hybrid.Unsupported)
PL_FORMATS={'rational-affine-reading-graph-v1','algebraic-affine-reading-graph-v1'}


def source_engine(source):
    if not isinstance(source,dict):raise ValueError('source must be a JSON dictionary')
    fmt=source.get('format')
    if fmt in PL_FORMATS:return 'pl'
    if fmt=='rational-polynomial-patches-v1':return 'hybrid'
    if fmt in (None,'rational-polynomial-equations-v1') and all(
            k in source for k in ('variables','equations','readings','marks')):
        return 'arm'
    raise pl.Unsupported('source syntax is outside the implemented affine, 2R, and polynomial-patch grammars')


def design_engine(design):
    if not isinstance(design,dict):raise ValueError('design must be a JSON dictionary')
    if design.get('kind')=='2r_branch_design':return 'arm'
    if design.get('format')=='exact-affine-complex-design-v1':return 'pl'
    if design.get('format')=='local-transfer-design-v1':return 'hybrid'
    raise pl.Unsupported('unrecognized retained design format')


def certificate_engine(certificate):
    if not isinstance(certificate,dict):raise ValueError('certificate must be a JSON dictionary')
    if certificate.get('format')=='affine-move-certificate-v1':return 'pl'
    if certificate.get('format')=='hybrid-move-certificate-v1':return 'hybrid'
    if certificate.get('type') in ('path','separated','endpoint_exceeds_limit') and 'query' in certificate:
        return 'arm'
    raise pl.Unsupported('unrecognized certificate format')


def answer_status(engine,certificate):
    if engine=='arm':
        return {'path':'path','separated':'separation',
                'endpoint_exceeds_limit':'endpoint-violation'}[certificate['type']]
    value=certificate['status']
    if value not in ('path','separation','endpoint-violation'):
        raise ValueError('unrecognized mathematical query result')
    return value


def failure(stage,error,engine=None):
    if isinstance(error,UNSUPPORTED):status='unsupported'
    elif isinstance(error,(ValueError,TypeError,KeyError,IndexError,OSError)):
        status='invalid-input'
    else:status='error'
    out={'format':RESULT_FORMAT,'status':status,'stage':stage,
         'reason':str(error),'error_type':type(error).__name__}
    if engine is not None:out['engine']=engine
    return out


def compile_source(source):
    """Return a retained-design envelope or a nonmathematical failure record."""
    engine=None
    try:
        engine=source_engine(source)
        design=ENGINES[engine].compile_source(source)
        if design_engine(design)!=engine:raise AssertionError('compiler returned a different design engine')
        return {'format':DESIGN_FORMAT,'status':'compiled','engine':engine,
                'design':design}
    except Exception as error:
        return failure('compile',error,engine)


def _unpack_design(value):
    if value.get('status')=='unsupported':
        raise pl.Unsupported('the source was not compiled: '+value.get('reason','unsupported source'))
    if value.get('format')!=DESIGN_FORMAT:
        return design_engine(value),value
    design=value['design'];engine=design_engine(design)
    if value.get('status')!='compiled' or value.get('engine')!=engine:
        raise ValueError('inconsistent design envelope')
    return engine,design


def exact_limit_for(engine,value):
    """Translate the public root encoding; preserve exact expressions otherwise."""
    if not isinstance(value,dict):return value
    if set(value)=={'polynomial','isolating_interval'}:
        if engine=='arm':
            return {'poly':list(reversed(value['polynomial'])),
                    'interval':value['isolating_interval']}
        return value
    if set(value)=={'poly','interval'}:
        if engine=='arm':return value
        return {'polynomial':list(reversed(value['poly'])),
                'isolating_interval':value['interval']}
    raise ValueError('unknown exact algebraic limit encoding')


def query(design,source_name,target_name,s,t):
    """No source argument: evaluate the retained design and return a certificate."""
    engine=None
    try:
        if not isinstance(design,dict):raise ValueError('design must be a JSON dictionary')
        engine,payload=_unpack_design(design)
        certificate=ENGINES[engine].query(payload,source_name,target_name,
                            exact_limit_for(engine,s),exact_limit_for(engine,t))
        return {'format':CERTIFICATE_FORMAT,'status':answer_status(engine,certificate),
                'engine':engine,'certificate':certificate}
    except Exception as error:
        return failure('query',error,engine)


def check_certificate(source,certificate):
    """Check a raw/enveloped certificate directly against original source equations."""
    engine=None
    try:
        engine=source_engine(source)
        if not isinstance(certificate,dict):raise ValueError('certificate must be a JSON dictionary')
        if certificate.get('status')=='unsupported':
            raise pl.Unsupported('unsupported result has no mathematical certificate')
        if certificate.get('format')==CERTIFICATE_FORMAT:
            payload=certificate['certificate']
            if certificate.get('engine')!=engine or certificate_engine(payload)!=engine:
                raise ValueError('source and certificate use different engines')
            if certificate.get('status')!=answer_status(engine,payload):
                raise ValueError('envelope status disagrees with mathematical certificate')
        else:
            payload=certificate
            if certificate_engine(payload)!=engine:raise ValueError('source and certificate use different engines')
        valid=bool(ENGINES[engine].check_certificate(source,payload))
        return {'format':CHECK_FORMAT,'status':'valid' if valid else 'invalid-certificate',
                'checked':valid,'engine':engine,
                'mathematical_status':answer_status(engine,payload)}
    except Exception as error:
        out=failure('check',error,engine)
        if out['status']=='invalid-input':out['status']='invalid-certificate'
        out['format']=CHECK_FORMAT;out['checked']=False
        return out


def _read(path):return json.loads(Path(path).read_text())

def _write(path,value):
    Path(path).write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


def _limit_arg(text):
    if text.startswith('@'):return _read(text[1:])
    if text.lstrip().startswith('{'):return json.loads(text)
    return text


def exit_code(result):
    if result['status']=='unsupported':return 2
    if result['status'] in ('invalid-input','invalid-certificate','error'):return 1
    return 0


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    ss=parser.add_subparsers(dest='command',required=True)
    p=ss.add_parser('compile');p.add_argument('source');p.add_argument('output')
    p=ss.add_parser('query');p.add_argument('design');p.add_argument('source_name');p.add_argument('target_name');p.add_argument('s');p.add_argument('t');p.add_argument('output')
    p=ss.add_parser('check');p.add_argument('source');p.add_argument('certificate');p.add_argument('--output')
    args=parser.parse_args()
    try:
        if args.command=='compile':result=compile_source(_read(args.source))
        elif args.command=='query':result=query(_read(args.design),args.source_name,args.target_name,_limit_arg(args.s),_limit_arg(args.t))
        else:result=check_certificate(_read(args.source),_read(args.certificate))
    except Exception as error:
        result=failure(args.command,error)
    if args.output:
        try:_write(args.output,result)
        except Exception as error:result=failure(args.command,error)
    print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))
    raise SystemExit(exit_code(result))


if __name__=='__main__':main()
