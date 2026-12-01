#!/usr/bin/env python3
"""Causal ablations, mathematical witness mutations, relabeling and clean-room replay."""
import argparse
import ast
import copy
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from symbolic import symbol_table,parse_expr,digest
from synthesize import synthesize
import checker

ROOT=Path(__file__).resolve().parent
OPERATIONS=('differentiate','eliminate','nullspace','interval')


def rejected(call):
    try:call()
    except (ValueError,TypeError,KeyError,AssertionError):return True
    return False


def first_scalar(value,table,path=()):
    if type(value) is bool:return path,not value
    if type(value) is int:return path,value+1
    if isinstance(value,str):
        try:
            expression=parse_expr(value,table)
            if expression.is_Number or any(c in value for c in '+-*/()'):
                return path,'('+value+')+1'
        except Exception:pass
        return None
    if isinstance(value,list):
        for i,item in enumerate(value):
            result=first_scalar(item,table,path+(i,))
            if result is not None:return result
    if isinstance(value,dict):
        for key,item in value.items():
            result=first_scalar(item,table,path+(key,))
            if result is not None:return result
    return None


def set_path(root,path,value):
    node=root
    for key in path[:-1]:node=node[key]
    node[path[-1]]=value


def rename(value,old,new):
    if isinstance(value,str):return re.sub(r'\b'+re.escape(old)+r'\b',new,value)
    if isinstance(value,list):return [rename(v,old,new) for v in value]
    if isinstance(value,dict):return {(new if k==old else k):rename(v,old,new) for k,v in value.items()}
    return value


def static_audit():
    tree=ast.parse((ROOT/'checker.py').read_text())
    imports=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):imports.extend(alias.name.split('.')[0] for alias in node.names)
        elif isinstance(node,ast.ImportFrom):imports.append((node.module or '').split('.')[0])
    siblings={p.stem for p in ROOT.glob('*.py')}
    if set(imports)&siblings:raise AssertionError('checker has sibling imports')
    branches=[]
    for name in ['kernel.py','synthesize.py','flow_rules.py','geometry_rules.py','distribution_rules.py']:
        tree=ast.parse((ROOT/name).read_text())
        for node in ast.walk(tree):
            if isinstance(node,(ast.If,ast.IfExp,ast.While)):
                source=ast.unparse(node.test)
                if re.search(r'\b(Hopf|Lotka|Volterra|XOR|XNOR|World[ _]?\d)\b',source,re.I):branches.append([name,node.lineno,source])
    if branches:raise AssertionError('world-name branching found')
    return {'checker_sibling_imports':[],'name_based_dispatch':branches,'checker_imports':sorted(set(imports))}


def run():
    report={'baseline':[],'ablations':[],'mutations':[],'renamings':[],'isolated_replays':[],'source_audit':static_audit()}
    records=[];isolated_cases=[];isolated_inputs={}
    for path in sorted((ROOT/'specs').glob('*.json')):
        spec=json.loads(path.read_text());cert=synthesize(spec)
        if cert['status']!='certified':raise AssertionError('development baseline failed '+path.name)
        checker.verify(spec,cert);records.append((path.stem,spec,cert))
        isolated_inputs[path.stem]=spec
        isolated_cases.append({'id':path.stem+'/baseline','input':path.stem,'certificate':cert,'expect_acceptance':True})
        report['baseline'].append({'input':path.stem,'status':'Certified','certificate_sha256':digest(cert)})
        print('baseline',path.stem,flush=True)
    for name,spec,cert in records:
        handler=checker.CHECKERS[spec['kind']]
        for field in cert['witness']:
            altered=copy.deepcopy(cert['witness']);del altered[field]
            if not rejected(lambda:handler(spec,altered)):raise AssertionError('erased witness field accepted '+name+'/'+field)
            report['mutations'].append({'input':name,'type':'erased_required_field','field':field,'rejected':True})
            full=copy.deepcopy(cert);full['witness']=altered
            isolated_cases.append({'id':name+'/erased/'+field,'input':name,'certificate':full,'expect_acceptance':False})
            scalar=first_scalar(cert['witness'][field],symbol_table(spec))
            if scalar is not None:
                path,new=scalar;altered=copy.deepcopy(cert['witness'])
                if path:set_path(altered[field],path,new)
                else:altered[field]=new
                if not rejected(lambda:handler(spec,altered)):raise AssertionError('altered mathematical field accepted '+name+'/'+field+'/'+str(path))
                report['mutations'].append({'input':name,'type':'scalar_plus_one_or_sign','field':field,'path':list(path),'rejected':True})
                full=copy.deepcopy(cert);full['witness']=altered
                isolated_cases.append({'id':name+'/scalar/'+field,'input':name,'certificate':full,'expect_acceptance':False})
        seen=set()
        for index,record in enumerate(cert['trace']):
            op=record['op']
            if op in seen:continue
            seen.add(op);trace=copy.deepcopy(cert['trace'][:index+1]);changed=trace[-1]
            if op=='identity':changed['rhs']='('+changed['rhs']+')+1'
            elif op=='differentiate':changed['result']='('+changed['result']+')+1'
            elif op=='interval':changed['result'][0]=str(checker.Fraction(changed['result'][0])+1)
            elif op=='nullspace':
                if changed['basis']:changed['basis'][0][0]='('+changed['basis'][0][0]+')+1'
                else:changed['basis']=[['1']*len(changed['matrix'][0])]
            elif op=='eliminate':
                if changed['basis']:changed['basis'][0]='('+changed['basis'][0]+')+1'
                else:changed['basis']=['1']
            checker.check_trace(spec,cert['trace'][:index+1])
            if not rejected(lambda:checker.check_trace(spec,trace)):raise AssertionError('altered primitive result accepted '+name+'/'+op)
            report['mutations'].append({'input':name,'type':'primitive_result_plus_one','operation':op,'rejected':True})
            full=copy.deepcopy(cert);full['trace'][index]=changed
            isolated_cases.append({'id':name+'/primitive/'+op,'input':name,'certificate':full,'expect_acceptance':False})
        relabeled=copy.deepcopy(spec)
        relabeled['id']='opaque_renamed_input';relabeled['title']='Arbitrary presentation label'
        renamed_cert=synthesize(relabeled)
        if renamed_cert['witness']!=cert['witness'] or renamed_cert['trace']!=cert['trace']:raise AssertionError('labels changed mathematical derivation')
        checker.verify(relabeled,renamed_cert)
        old=(spec.get('state') or [spec.get('variable') or spec.get('parameter') or sorted(spec['symbols'])[0]])[0]
        alpha=rename(spec,old,'renamed_coordinate')
        alpha_cert=synthesize(alpha)
        if alpha_cert['status']!='certified':raise AssertionError('coordinate renaming failed '+name)
        checker.verify(alpha,alpha_cert)
        report['renamings'].append({'input':name,'labels':'invariant','coordinate':old,'renamed':'renamed_coordinate','status':'Certified'})
        print('mutations and renaming',name,flush=True)
    for operation in OPERATIONS:
        affected=set()
        for name,spec,cert in records:
            altered=synthesize(spec,[operation]);lost=altered['status']!='certified'
            if lost:affected.add({'flow':1,'convex':2,'curve':2,'distribution':3}[spec['kind']])
            report['ablations'].append({'operation':operation,'input':name,'baseline':'Certified','result':altered['status'],
                                       'reason':altered.get('reason'),'certification_lost':lost})
        if len(affected)<2:raise AssertionError('primitive does not transfer across worlds: '+operation)
        print('ablation',operation,'affected worlds',sorted(affected),flush=True)
    with tempfile.TemporaryDirectory(prefix='q60-isolation-') as temp:
        folder=Path(temp);shutil.copy2(ROOT/'checker.py',folder/'checker.py')
        shutil.copy2(ROOT/'isolated_replay.py',folder/'isolated_replay.py')
        (folder/'cases.json').write_text(json.dumps({'inputs':isolated_inputs,'cases':isolated_cases}))
        command=[sys.executable,'-I',str(folder/'isolated_replay.py'),'checker.py','cases.json','replay.json']
        result=subprocess.run(command,cwd=folder,capture_output=True,text=True,timeout=1800)
        if result.returncode:raise AssertionError('isolated mathematical mutation replay failed: '+result.stdout+result.stderr)
        report['isolated_mathematical_replay']=json.loads((folder/'replay.json').read_text())
        if report['isolated_mathematical_replay']['mutations_rejected']!=len(report['mutations']):raise AssertionError('isolated mutation coverage mismatch')
        print(result.stdout.strip(),flush=True)
        (folder/'isolated_replay.py').unlink();(folder/'cases.json').unlink();(folder/'replay.json').unlink()
        for name,spec,cert in records:
            (folder/'input.json').write_text(json.dumps(spec));(folder/'certificate.json').write_text(json.dumps(cert))
            command=[sys.executable,'-I',str(folder/'checker.py'),'input.json','certificate.json']
            result=subprocess.run(command,cwd=folder,capture_output=True,text=True,timeout=120)
            if result.returncode:raise AssertionError('clean-room checker failed '+name+': '+result.stdout+result.stderr)
            altered=copy.deepcopy(cert);altered['witness']['rule']='invalid-proof-rule'
            (folder/'certificate.json').write_text(json.dumps(altered))
            mutation=subprocess.run(command,cwd=folder,capture_output=True,text=True,timeout=120)
            if mutation.returncode==0:raise AssertionError('isolated checker accepted rule corruption')
            report['isolated_replays'].append({'input':name,'accepted':True,'corruption_rejected':True,'flags':['-I'],'sibling_files':[]})
    report['status']='passed'
    report['counts']={key:len(report[key]) for key in ['baseline','ablations','mutations','renamings','isolated_replays']}
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,default=ROOT/'reports'/'experiments.json')
    args=parser.parse_args();report=run();args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':report['status'],**report['counts']},sort_keys=True))
