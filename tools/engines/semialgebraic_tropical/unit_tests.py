#!/usr/bin/env python3
"""Exact regressions, independent identities, source constraints, and forgeries."""
import ast
import copy
import hashlib
import json
import random
import runpy
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CORE = runpy.run_path(str(ROOT/'checker.py'))
COUNTS = {'checks':0,'forgeries_rejected':0}


def check(value, message):
    COUNTS['checks'] += 1
    if not value:
        raise RuntimeError(message)


def rejected(operation, message):
    try:
        operation()
    except (ValueError,TypeError,IndexError,KeyError,ZeroDivisionError,ArithmeticError):
        COUNTS['forgeries_rejected'] += 1
        return
    raise RuntimeError('Accepted invalid data: '+message)


def envelope(jobs):
    return {'schema':'q89.exact.v1','jobs':jobs}


def synth(job):
    return CORE['q89_synthesize'](envelope([job]))['claims'][0]


def mul(a,b):
    result=[Fraction(0)]*(len(a)+len(b)-1)
    for i,c in enumerate(a):
        for j,d in enumerate(b):
            result[i+j]+=c*d
    return result


def main():
    for name in ['engine.py','checker.py']:
        tree=ast.parse((ROOT/name).read_text(encoding='utf-8'))
        check(not any(isinstance(n,ast.Assert) for n in ast.walk(tree)),name+' has assertion statements')
        check(not any(isinstance(n,ast.Constant) and isinstance(n.value, float) for n in ast.walk(tree)),name+' has binary floating constants')
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                check(all(a.name.split('.')[0] in sys.stdlib_module_names for a in node.names),name+' nonstdlib import')
            elif isinstance(node,ast.ImportFrom):
                check(node.level==0 and node.module.split('.')[0] in sys.stdlib_module_names,name+' sibling/nonstdlib import')
        text=(ROOT/name).read_text(encoding='utf-8').lower()
        check(all('world'+str(i) not in text for i in range(1,5)),name+' branches on a disclosed world')
    controls=[(['1','0','1'],['1'],0,0,[1,1,0]),
              (['1','0','1'],['0','1'],0,0,[1,1,0]),
              (['1','-2','1'],['1'],1,1,[1,0,1]),
              (['0','-1','0','1'],['0','1'],3,0,[1,1,1]),
              (['0','-1','0','1'],['0','0','1'],3,2,[2,0,1]),
              (['-2','0','1'],['1'],2,2,[2,0,0]),
              (['0','0','0','0','1'],['1'],1,1,[1,0,3])]
    for f,g,n,t,i in controls:
        result=synth({'kind':'univariate','f':f,'g':g})
        check(result['real_root_count']==n,'incorrect Sturm root count')
        check(result['tarski_query']==t,'incorrect Tarski query')
        check(result['hermite']['inertia']==i,'incorrect Hermite inertia')
    rng=random.Random(890103)
    random_jobs=[]
    for trial in range(36):
        roots=sorted(set(rng.randrange(-5,6) for unused in range(1+trial%4)))
        f=[Fraction(1)]
        for root in roots:
            for unused in range(1+(trial+root)%2):
                f=mul(f,[-Fraction(root),Fraction(1)])
        for j in range(trial%2):
            f=mul(f,[Fraction(1+trial),Fraction(0),Fraction(1)])
        weight=[str(trial%3-1),'1']
        job={'kind':'univariate','f':[str(c) for c in f],'g':weight}
        random_jobs.append(job)
        result=synth(job)
        expected=sum((Fraction(weight[0])+r>0)-(Fraction(weight[0])+r<0) for r in roots)
        check(result['real_root_count']==len(roots),'factorized random root control')
        check(result['tarski_query']==expected,'factorized random sign control')
        check(sum(r['multiplicity'] for r in result['roots'])==len(f)-1-2*(trial%2),'multiplicity control')
    rejected(lambda:synth({'kind':'cad','variables':['x'],'polynomials':[],'formula':None}),'null formula')
    rejected(lambda:synth({'kind':'cad','variables':['x'],'polynomials':[],'root_polynomial':None}),'null root index')
    # Isolated points, irrational coordinates, algebraic towers, and nullification.
    cad_jobs=[
      {'kind':'cad','variables':['x','y'],'polynomials':[[['1',2,0],['1',0,2]]],'formula':{'op':'=','poly':0}},
      {'kind':'cad','variables':['x','y'],'polynomials':[[['1',2,0],['-2',0,0]],[['1',0,2],['-1',1,0]]],'formula':{'op':'and','args':[{'op':'=','poly':0},{'op':'=','poly':1}]}},
      {'kind':'cad','variables':['a','x'],'polynomials':[[['1',1,1]]],'formula':{'op':'=','poly':0},'quantifiers':[{'var':'x','kind':'forall'}],'root_polynomial':0},
      {'kind':'cad','variables':['a','x'],'polynomials':[[['1',0,2],['-1',2,0]]],'root_polynomial':0},
    ]
    a=synth(cad_jobs[0]);true=[c for c in a['cells'] if c.get('truth') is True]
    check(len(true)==1 and true[0]['dimension']==0 and true[0]['sample']==['0','0'],'isolated real point was lost')
    a=synth(cad_jobs[1]);true=[c for c in a['cells'] if c.get('truth') is True]
    check(len(true)==2 and all(c['dimension']==0 for c in true),'algebraic tower samples')
    check(any(isinstance(c['sample'][0],dict) for c in true),'irrational section required')
    a=synth(cad_jobs[2]);true=[c for c in a['cells'] if c['level']==1 and c.get('truth') is True]
    check(len(true)==1 and true[0]['sample']==['0'],'identical nullification must include full fiber')
    a=synth(cad_jobs[3]);labels=[l for w in a['wall_classification']['walls'] for l in w['labels']]
    check('real_collision_equal_side_counts' in labels,'equal side counts were mislabeled complex-only')
    mixed={'kind':'cad','variables':['a','x'],'polynomials':[[['1',1,6],['1',0,4],['2',0,2],['1',0,0]]],'root_polynomial':0}
    labels=[l for w in synth(mixed)['wall_classification']['walls'] if 'degree_loss' in w['labels'] for l in w['labels']]
    check('degree_loss' in labels and 'complex_only_collision' not in labels,'mixed degree-loss/collision mislabeled')
    persistent={'kind':'cad','variables':['a','b','x'],'polynomials':[[['1',0,0,4],['2',0,0,2],['1',0,0,0]],[['1',0,1,0]]],'root_polynomial':0}
    labels=[l for w in synth(persistent)['wall_classification']['walls'] for l in w['labels']]
    check('complex_only_collision' not in labels and 'persistent_or_adjacent_degeneracy' in labels,'persistent repeated roots labeled a new collision')
    # Exact graph topology distinguishes oval, isolated acnode, disappearance.
    for k,cc,isolated,oval in [('-7/4',2,0,1),('-2',2,1,None),('-9/4',1,0,0)]:
        r=synth({'kind':'plane_double_cover','h':[k,'-3','0','1']})['projective_cubic']
        check((r['component_count'],r['isolated_point_count'],r['smooth_oval_count'])==(cc,isolated,oval),'finite topology mismatch')
    r=synth({'kind':'plane_double_cover','h':['1','0','2','0','1']})
    check(r['nonsingular_real_affine'] is True and r['nonsingular_complex_affine'] is False,'real versus complex nonsingularity')
    # Test certificate integrity in every major proof record.
    inputs=[]
    for name in ['world1','world2','world3']:
        path=ROOT/'data'/(name+'.input.json')
        if path.exists():
            inputs.append(CORE['q89_read'](path))
    for value in inputs:
        certificate=CORE['q89_synthesize'](value)
        check(CORE['q89_verify'](value,certificate)['accepted'],'self certificate rejected')
        forged=copy.deepcopy(certificate);forged['input_sha256']='0'*64
        rejected(lambda:CORE['q89_verify'](value,forged),'digest alteration')
        for i,claim in enumerate(certificate['claims']):
            forged=copy.deepcopy(certificate)
            c=forged['claims'][i]
            if c['kind']=='univariate':
                c['hermite']['matrix'][0][0]='999'
            elif c['kind']=='cad':
                c['cells'][-1]['signs']=[99]
            elif c['kind']=='tropical':
                c['tropical']['vertices'][0]['balance']=['1','0']
            elif c['kind']=='plane_double_cover':
                c['affine_component_count']+=1
            elif c['kind']=='affine_pullback':
                c['determinant']='0'
            elif c['kind']=='polynomial_identity':
                c['identity']=False
            else:
                raise RuntimeError('missing forgery mutation for '+c['kind'])
            rejected(lambda:CORE['q89_verify'](value,forged),'proof record alteration')
    # Dedicated corruptions of individual certificate relations.
    def alter_first(value, key, replacement):
        if isinstance(value,dict):
            if key in value:
                value[key]=replacement
                return True
            return any(alter_first(v,key,replacement) for v in value.values())
        if isinstance(value,list):
            return any(alter_first(v,key,replacement) for v in value)
        return False
    dedicated=[
      ({'kind':'univariate','f':['-2','0','1']},['P','L','D','interval','thom','expression']),
      (cad_jobs[1],['polynomials','isolators','expression','truth']),
      (cad_jobs[2],['nullified_indices','truth','root_count']),
      (cad_jobs[3],['labels','repeated_gcd']),
    ]
    for job,fields in dedicated:
        value=envelope([job]);certificate=CORE['q89_synthesize'](value)
        for field in fields:
            forged=copy.deepcopy(certificate)
            check(alter_first(forged['claims'],field,{'forged':True}),'dedicated forgery field missing: '+field)
            rejected(lambda:CORE['q89_verify'](value,forged),'dedicated '+field)
    # Compare the computed QE against its exact closed formula on every output cell.
    w2=CORE['q89_read'](ROOT/'data'/'world2.input.json')
    c=CORE['q89_synthesize'](w2)['claims'][0]
    for base in c['cells']:
        if base['level']!=2:
            continue
        leaf=c['cells'][base['children'][0]]
        a,b,d=leaf['signs'][2:5]
        check(base['truth']==(b>=0 and (a>=0 or d>=0)),'QE formula does not agree on a full cell')
        if base['truth'] is False:
            witness=c['cells'][base['witness_child']]
            check(witness['signs'][1]>=0 and witness['signs'][0]<0,'false chamber lacks a valid counterexample')
    w3=CORE['q89_read'](ROOT/'data'/'world3.input.json')
    c=CORE['q89_synthesize'](w3)['claims']
    finite=[x for x in c if x['kind']=='tropical' and x['terms'][0][2] in ('3/4','1','5/4') and all(Fraction(t[2])<0 for t in x['terms'][1:])]
    check(len(finite)==3,'three full-support finite mismatch certificates required')
    for key in ['newton','subdivision','tropical','viro']:
        check(all(x[key]==finite[0][key] for x in finite[1:]),'finite mismatch does not have identical '+key)
    bound=[x for x in c if x['kind']=='cad' and x['variables']==['t']][0]
    check(bound['cells'][0]['truth'] is True,'finite Viro continuation interval obligations failed')
    good=envelope([{'kind':'univariate','f':['1','0','1']}])
    cert=CORE['q89_synthesize'](good)
    malformed=[
       '{"schema":"q89.exact.v1","schema":"q89.exact.v1","jobs":[]}',
       '{"schema":"q89.exact.v1","jobs":[1.0]}',
       '{"schema":"q89.exact.v1","jobs":[NaN]}',
       '{"schema":"q89.exact.v1","jobs":[Infinity]}','{',
    ]
    with tempfile.TemporaryDirectory() as temporary:
        temp=Path(temporary)
        for raw in malformed:
            p=temp/'bad.json';p.write_text(raw,encoding='ascii')
            rejected(lambda:CORE['q89_read'](p),'malformed JSON')
        for coefficients in [['01','1'],['-0','1'],['2/2','1'],[1,'1'],[True,'1'],['1/0','1']]:
            rejected(lambda:synth({'kind':'univariate','f':coefficients}),'noncanonical coefficient')
        for exponent in [-1,True,'1']:
            rejected(lambda:synth({'kind':'cad','variables':['x'],'polynomials':[[['1',exponent]]]}),'invalid exponent')
        # Only three files are present: no sibling module can help the checker.
        clean=temp/'empty';clean.mkdir()
        (clean/'checker.py').write_bytes((ROOT/'checker.py').read_bytes())
        (clean/'input.json').write_text(CORE['q89_canonical'](good),encoding='ascii')
        (clean/'certificate.json').write_text(CORE['q89_canonical'](cert),encoding='ascii')
        proc=subprocess.run([sys.executable,'-I','checker.py','input.json','certificate.json'],cwd=clean,capture_output=True,text=True,check=False)
        check(proc.returncode==0,'isolated clean-room checker failed: '+proc.stderr)
        cert['claims'][0]['real_root_count']=True
        (clean/'certificate.json').write_text(CORE['q89_canonical'](cert),encoding='ascii')
        proc=subprocess.run([sys.executable,'-I','checker.py','input.json','certificate.json'],cwd=clean,capture_output=True,text=True,check=False)
        check(proc.returncode!=0,'Boolean/integer type forgery accepted')
    # Store independently generated cases for the BigInt implementation.
    node_data={'schema':'q89.exact.v1','jobs':random_jobs+[{'kind':'univariate','f':f,'g':g} for f,g,*unused in controls]}
    node_certificate=CORE['q89_synthesize'](node_data)
    (ROOT/'data'/'node_cases.json').write_text(CORE['q89_canonical']({'input':node_data,'certificate':node_certificate})+'\n',encoding='ascii')
    print(json.dumps({'status':'passed',**COUNTS},sort_keys=True))


if __name__=='__main__':
    main()
