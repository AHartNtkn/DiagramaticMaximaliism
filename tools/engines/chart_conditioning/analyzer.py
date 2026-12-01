#!/usr/bin/env python3
"""Q75 unforked exact-margin and maximum-margin chart producer."""
import json
from pathlib import Path
import sys
from fractions import Fraction as F
from exact import digest, vector, rational, maximize, region_lp
from geometry import maps, margin, truth, apply_chart, snapped_failures, verify_structures, LAWS


def validate(instance):
    required={'schema','id','world','title','points','lines','predicates','charts','required_laws','structures','regions','programs','grid_resolutions'}
    if not isinstance(instance,dict) or not required<=set(instance) or not set(instance)<=required|{'notes','provenance'}:
        raise ValueError('missing or unknown instance fields')
    if instance['schema']!='q75.instance.v1':
        raise ValueError('invalid instance schema')
    if any(type(instance[key]) is not str for key in ['id','world','title']) or not instance['id']:
        raise ValueError('id, world and title must be strings')
    if 'notes' in instance and type(instance['notes']) is not str:
        raise ValueError('notes must be a string')
    if 'provenance' in instance and type(instance['provenance']) is not dict:
        raise ValueError('provenance must be a record')
    for name in ['points','lines','predicates','charts','regions','programs']:
        ids=[v['id'] for v in instance[name]]
        if len(ids)!=len(set(ids)) or any(not isinstance(i,str) or not i for i in ids):
            raise ValueError('duplicate/invalid IDs')
    if len(set(instance['required_laws']))!=len(instance['required_laws']) or not set(instance['required_laws'])<=LAWS:
        raise ValueError('unknown required law')
    p,l=maps(instance)
    if any(len(xy)!=2 or any(not F(0)<=x<=F(1) for x in xy) for xy in p.values()):
        raise ValueError('source outside normalized viewport')
    if any(len(abc)!=3 or not any(abc[:2]) for abc in l.values()):
        raise ValueError('invalid line')
    for predicate in instance['predicates']:
        k=predicate['kind']
        if k in ['line_side','orientation'] and (type(predicate['sign']) is not int or predicate['sign'] not in [-1,1]):
            raise ValueError('invalid sign')
        if k=='order' and (type(predicate['axis']) is not int or predicate['axis'] not in [0,1]):
            raise ValueError('invalid axis')
        if k=='orientation' and len(set(predicate['points']))!=3:
            raise ValueError('orientation requires three distinct point records')
        if k=='vertex_edge' and len(set([predicate['point']]+predicate['edge']))!=3:
            raise ValueError('vertex-edge requires three distinct records')
        if k=='edge_edge' and len(set(i for e in predicate['edges'] for i in e))!=4:
            raise ValueError('edge-edge requires four distinct records')
        if k=='d2' and (len(predicate['sites'])<2 or len(set(predicate['sites']))!=len(predicate['sites'])):
            raise ValueError('D2 requires distinct record IDs')
        if not truth(p,l,predicate):
            raise ValueError('source target predicate false: '+predicate['id'])
    for N in instance['grid_resolutions']:
        if type(N) is not int or N<1:
            raise ValueError('invalid grid resolution')
    if len(set(instance['grid_resolutions']))!=len(instance['grid_resolutions']):
        raise ValueError('duplicate grid resolution')
    verify_structures(instance)


def analyze(instance):
    validate(instance)
    candidates=[]
    for chart in instance['charts']:
        result,reason=apply_chart(instance,chart)
        if reason:
            candidates.append({'id':chart['id'],'valid':False,'reason':reason})
            continue
        scene,ledger=result;p,l=maps(scene)
        margins=[{'id':s['id'],'value':str(margin(p,l,s))} for s in instance['predicates']]
        mu=min((rational(m['value']) for m in margins),default=F(1))
        bound=F(1,2)/mu if mu else None
        candidates.append({'id':chart['id'],'valid':True,**scene,'ledger':ledger,
                           'margins':margins,'mu':str(mu),'kappa':str(1/mu) if mu else 'infinity',
                           'grid_safe_N':bound.numerator//bound.denominator+1 if mu else None,
                           'snaps':[{'N':N,'failed':snapped_failures(scene,instance['predicates'],N)} for N in instance['grid_resolutions']]})
    admitted=[c for c in candidates if c['valid']]
    best=max(admitted,key=lambda c:rational(c['mu']))['id'] if admitted else None
    optima=[]
    for region in instance['regions']:
        A,b,c=region_lp(region);p,y,value=maximize(A,b,c)
        optima.append({'id':'region:'+region['id'],'primal':list(map(str,p)),'dual':list(map(str,y)),'value':str(value)})
    for program in instance['programs']:
        A=[vector(row) for row in program['A']];b=vector(program['b']);c=vector(program['c'])
        p,y,value=maximize(A,b,c)
        optima.append({'id':'program:'+program['id'],'primal':list(map(str,p)),'dual':list(map(str,y)),'value':str(value)})
    return {'schema':'q75.certificate.v1','instance_sha256':digest(instance),'id':instance['id'],
            'candidates':candidates,'best':best,'optima':optima}


def main(argv=None):
    argv=sys.argv[1:] if argv is None else argv
    if len(argv)!=2:
        raise SystemExit('usage: python3 analyzer.py INSTANCE.json REPORT.json')
    source=Path(argv[0]);destination=Path(argv[1])
    instance=json.loads(source.read_text())
    report=analyze(instance)
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':'ok','id':report['id'],'best':report['best'],'candidates':len(report['candidates'])}))


if __name__=='__main__':
    main()
