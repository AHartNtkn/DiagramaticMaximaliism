#!/usr/bin/env python3
"""Package checker-bound mathematical data in one offline interactive SVG gallery."""
import argparse
import hashlib
import json
from pathlib import Path
import sympy as sp
from symbolic import parse_expr,symbol_table,canonical,digest

ROOT=Path(__file__).resolve().parent


def tree(expr):
    if expr.is_Rational:return ['number',str(expr.p),str(expr.q)]
    if expr==sp.pi:return ['constant','pi']
    if expr==sp.E:return ['constant','e']
    if expr==sp.oo:return ['constant','infinity']
    if expr==-sp.oo:return ['constant','negative_infinity']
    if expr.is_Symbol:return ['symbol',str(expr)]
    names={sp.Add:'add',sp.Mul:'mul',sp.Pow:'pow',sp.log:'log',sp.sin:'sin',sp.cos:'cos',sp.exp:'exp',sp.Abs:'abs',sp.Max:'max',sp.Min:'min'}
    if expr.func not in names:raise ValueError('plot arithmetic is outside the declared vocabulary: '+str(expr))
    return [names[expr.func],*[tree(x) for x in expr.args]]


def plot_data(spec,certificate):
    names=symbol_table(spec)
    witness=certificate.get('witness',{})
    def ast_(value):return tree(parse_expr(value,names))
    raw={}
    for key in ['equations','curve','p']:
        if key in spec:raw[key]=[ast_(x) for x in spec[key]]
    if 'expression' in spec:raw['expression']=ast_(spec['expression'])
    result={'raw':raw,'checked':{},'positive':[ast_(x) for x in spec.get('positive',[])]}
    if certificate.get('status')!='certified':result['diagnostic']=certificate.get('reason','No accepted mathematical witness was produced.')
    for key in ['quadratic','lie_quadratic','radius_squared','lie_radius','potential','centered_potential','lie_potential','curvature']:
        if key in witness:result['checked'][key]=ast_(witness[key])
    for key in ['center','equilibrium']:
        if key in witness:result['checked'][key]=[ast_(x) for x in witness[key]]
    if 'annulus' in witness:
        result['checked']['annulus']={n:ast_(v) for n,v in witness['annulus'].items() if n in ['lower_level','upper_level']}
    if 'circle' in witness:
        result['checked']['circle']={n:ast_(v) for n,v in witness['circle'].items() if n in ['level','angular_speed','condition']}
    if 'singularities' in witness:
        result['checked']['singularities']=[{'point':[ast_(x) for x in item['point']],'kind':item['kind']} for item in witness['singularities']]
    if 'dual_branches' in witness:
        result['checked']['dual_branches']=[{**b,'ast':ast_(b['value'])} for b in witness['dual_branches']]
    if 'dual_domain' in witness:result['checked']['dual_domain']=[ast_(x) for x in witness['dual_domain']]
    result['rule']=witness.get('rule','unsupported')
    result['formulas']={name:witness[name] for name in ['quadratic','lie_quadratic','potential','lie_potential','center','curvature','dual_domain'] if name in witness}
    raw_exprs=[]
    for key in ['equations','curve','p']:raw_exprs.extend(spec.get(key,[]))
    if 'expression' in spec:raw_exprs.append(spec['expression'])
    active=set().union(*(parse_expr(x,names).free_symbols for x in raw_exprs)) if raw_exprs else set()
    exclude=set(spec.get('state',[]))
    exclude.add(spec.get('variable',''))
    exclude.add(spec.get('parameter','') if spec.get('kind')=='curve' else '')
    parameter_names=sorted(str(s) for s in active if str(s) not in exclude)
    view=spec.get('view',{}).get('parameters',{})
    audit=spec.get('audit',{}).get('substitutions',{})
    bounds=spec.get('parameter_bounds',{})
    controls=[]
    def number(value):return float(parse_expr(str(value),names).evalf())
    for name in parameter_names:
        flags=spec.get('symbols',{}).get(name,{})
        default=number(view.get(name,audit.get(name,'2' if name=='p' else '1')))
        if name in bounds:
            lower,upper=map(number,bounds[name])
            if name not in view and name not in audit:default=(lower+upper)/2
        else:
            lower,upper=(0.25,max(3,2*default)) if flags.get('positive') else (-2,2)
            if any(str(parse_expr(v,names))==name+' - 1' for v in spec.get('positive',[])):lower=1.05;upper=5
        default=min(upper,max(lower,default))
        controls.append({'name':name,'min':lower,'max':upper,'value':default,'step':'any'})
    if spec.get('kind')=='curve':
        pd=spec.get('parameter_domain',[None,None]);lo=number(pd[0]) if pd[0] is not None else -3
        hi=number(pd[1]) if pd[1] is not None else 3
        controls.append({'name':spec['parameter'],'min':lo,'max':hi,'value':lo+(hi-lo)/8,'step':'any'})
    if spec.get('kind')=='convex':
        controls.append({'name':spec['variable'],'min':0 if spec.get('domain',[None])[0]=='0' else -2,'max':2.5,'value':1,'step':'any'})
        controls.append({'name':spec['dual_variable'],'min':-2,'max':3,'value':0.7,'step':'any'})
    result['controls']=controls
    return result


def collect():
    scenes=[]
    for input_path in sorted((ROOT/'artifacts').glob('*.input.json')):
        stem=input_path.name.removesuffix('.input.json')
        cert_path=ROOT/'artifacts'/(stem+'.certificate.json')
        verdict_path=ROOT/'artifacts'/(stem+'.verdict.json')
        spec=json.loads(input_path.read_text());cert=json.loads(cert_path.read_text());verdict=json.loads(verdict_path.read_text())
        if verdict['status']=='Certified':
            if verdict['input_sha256']!=digest(spec) or verdict['certificate_sha256']!=digest(cert):raise ValueError('checker binding mismatch')
        scene={'id':stem,'spec':spec,'certificate_sha256':digest(cert),'verdict':verdict,'plot':plot_data(spec,cert)}
        scenes.append({'sha256':digest(scene),'encoded':canonical(scene)})
    if not scenes:raise ValueError('no checked or diagnostic scenes')
    return {'schema':'q60-gallery-v1','scenes':scenes}


def render(out=ROOT/'Q60-views.html'):
    payload=canonical(collect()).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    payload_hash=hashlib.sha256(payload.encode()).hexdigest()
    html=(ROOT/'templates'/'gallery.html').read_text().replace('@@STYLE@@',(ROOT/'templates'/'gallery.css').read_text())
    html=html.replace('@@PAYLOAD@@',payload).replace('@@PAYLOAD_SHA256@@',payload_hash).replace('@@SCRIPT@@',(ROOT/'gallery.js').read_text())
    out.write_text(html)
    manifest={'schema':'q60-view-digests-v1','html':out.name,'html_sha256':hashlib.sha256(html.encode()).hexdigest(),
              'payload_sha256':payload_hash,'scenes':[{ 'id':json.loads(v['encoded'])['id'],'sha256':v['sha256']} for v in json.loads(payload)['scenes']]}
    (out.parent/'view-digests.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    return {'status':'rendered','views':len(manifest['scenes']),'html_sha256':manifest['html_sha256']}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,default=ROOT/'Q60-views.html')
    print(json.dumps(render(parser.parse_args().out),sort_keys=True))
