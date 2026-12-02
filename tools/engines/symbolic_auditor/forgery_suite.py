#!/usr/bin/env python3
"""Read-only adversarial replay against the standalone checker in both modes."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)

def check(value,optimized=False,raw=False):
    command=[sys.executable,'-B','-I']+(['-O'] if optimized else [])+[str(ROOT/'checker.py')]
    return subprocess.run(command,input=value if raw else canonical(value),text=True,capture_output=True,check=False)

def walk(value):
    if isinstance(value,dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value,list):
        for child in value:
            yield from walk(child)

def snapshot():
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(ROOT.rglob('*')) if p.is_file()}

def main():
    before=snapshot()
    controls={p.stem:json.loads(p.read_text()) for p in sorted((ROOT/'certificates').glob('*.json'))}
    attacks=[]
    def mutate(name,source,change):
        value=copy.deepcopy(controls[source]);change(value);attacks.append((name,value,False))
    def cue(d):
        return next(c for a in d['result']['audits'] for c in a['cues'] if c['drag'] is not None)
    def theorem(d):
        return next(p for p in d['result']['proofs'] if p['status']=='CERTIFIED_FREE_THEOREM')
    mutate('drag_leaves_legal_locus','02-repairs-and-pareto',lambda d:cue(d)['drag']['pieces'][0]['value'][1].update(numerator=[['99',0]]))
    mutate('false_task_preservation','01-continuous-cues',lambda d:cue(d)['drag']['task_preservation'].update(holds=False))
    mutate('forged_drag_endpoint','01-continuous-cues',lambda d:cue(d)['drag'].update(end=['99','99']))
    mutate('invalid_sturm_isolator','03-irrational-strata',lambda d:next(x for x in walk(d['evidence']) if x.get('isolators'))['isolators'].__setitem__(0,['0','0']))
    mutate('invalid_sturm_sign','03-irrational-strata',lambda d:next(x for x in walk(d['evidence']) if x.get('infinity_signs'))['infinity_signs'][0].__setitem__(0,0))
    mutate('fake_algebraic_sample','03-irrational-strata',lambda d:next(x for x in walk(d['evidence']) if x.get('type')=='real_algebraic').update(defining_polynomial=['1','0','1']))
    mutate('dropped_root_stratum','03-irrational-strata',lambda d:theorem(d)['coverage']['strata'].pop())
    mutate('false_strict_square_theorem','03-irrational-strata',lambda d:next(p for p in d['result']['proofs'] if p['id']=='root_strict').update(status='CERTIFIED_FREE_THEOREM'))
    mutate('bogus_sos_identity','05-curved-degeneracy',lambda d:theorem(d)['construction']['square_identity']['terms'][0].update(weight='-1'))
    mutate('bogus_cone_verdict','05-curved-degeneracy',lambda d:d['result']['algebra'][0].update(identity=[['1',0,0]]))
    mutate('fake_minimal_support','04-premise-synthesis',lambda d:theorem(d).update(minimal_supports=[[]]))
    mutate('omitted_support_countermodel','04-premise-synthesis',lambda d:theorem(d)['support_table'][0].update(countermodel=None))
    mutate('oracle_constructor','05-curved-degeneracy',lambda d:theorem(d)['construction']['program'].update(op='evaluate_target'))
    mutate('bogus_commutation','02-repairs-and-pareto',lambda d:next(a for a in d['result']['audits'] if a['id']=='curve')['views'][0].update(commutes=True,status='COMMUTES',witness=None))
    mutate('tampered_pareto','02-repairs-and-pareto',lambda d:d['result']['comparisons'][0].update(verdict='equivalent'))
    mutate('false_positive_clearance','02-repairs-and-pareto',lambda d:next(a for a in d['result']['audits'] if a['id']=='curve')['margins'][0].update(quantization_safe=True,lower_bound='1'))
    mutate('omitted_curved_boundary','02-repairs-and-pareto',lambda d:next(c for a in d['result']['audits'] if a['id']=='curve' for c in a['cues'] if c['id']=='right_of_origin')['relative_boundary'].update(strata=[]))
    mutate('false_base_return','06-continuous-base-return',lambda d:d['result']['audits'][0]['history_paths'][0].update(base_end=['0','0']))
    def audit(d,identifier):
        return next(a for a in d['result']['audits'] if a['id']==identifier)
    def family(d,identifier):
        return next(f for a in d['result']['audits'] for f in a['gesture_families'] if f['id']==identifier)
    mutate('false_unattained_infimum','08-infima-observations-and-quantizers',
           lambda d:next(m for m in audit(d,'metric_open_interval')['slack_infima'] if m['id']=='open_edge').update(status='POSITIVE_INFIMUM',zero_infimum_certified=False))
    mutate('false_observation_sufficiency','08-infima-observations-and-quantizers',
           lambda d:next(m for m in audit(d,'metric_open_interval')['observation_audits'] if m['id']=='constant')['task_factors_through_observation'].update(holds=True,counterexample=None))
    mutate('hidden_quantizer_collision','08-infima-observations-and-quantizers',
           lambda d:audit(d,'metric_open_interval')['quantizers'][0]['task_adequacy'].update(holds=True,counterexample=None))
    def false_separation(d):
        source=next(a for a in d['input']['candidates'] if a['id']=='metric_separated_levels')
        source['task_separations'][0]['lower_bound_squared']='5'
        d['input_sha256']=hashlib.sha256(canonical(d['input']).encode('utf-8')).hexdigest()
        report=audit(d,'metric_separated_levels')['task_separations'][0]
        report['lower_bound_squared']='5'
        report['lower_bound_proof'].update(holds=True,counterexample=None)
    mutate('false_separation_with_valid_input_digest','08-infima-observations-and-quantizers',false_separation)
    mutate('omitted_commanded_wall','09-declared-gesture-families',
           lambda d:next(e for e in family(d,'vertical_drag')['commanded_events'] if e['cue']=='below_middle')['state_locus'].update(strata=[]))
    def illegal_family(d):
        source=next(a for a in d['input']['candidates'] if a['id']=='declared_curved_path')
        source['gesture_families'][0]['path'][0]['value'][1]=[['99',0]]
        d['input_sha256']=hashlib.sha256(canonical(d['input']).encode('utf-8')).hexdigest()
    mutate('illegal_family_with_valid_input_digest','09-declared-gesture-families',illegal_family)
    mutate('false_synthesized_base_return','09-declared-gesture-families',
           lambda d:family(d,'automatic_base_return')['memory']['rational_instance'].update(base_end=['1']))
    mutate('digest_tampering','01-continuous-cues',lambda d:d.update(input_sha256='0'*64))
    mutate('unknown_envelope_field','01-continuous-cues',lambda d:d.update(approved=True))
    raw=canonical(controls['01-continuous-cues'])
    attacks.append(('duplicate_json_key','{"schema":"forged",'+raw[1:],True))
    attacks.append(('json_float_literal',raw.replace('"search_height":1','"search_height":1.0'),True))
    failures=[]
    accepted=0
    rejected=0
    for optimized in (False,True):
        for name,control in controls.items():
            result=check(control,optimized)
            if result.returncode==0 and json.loads(result.stdout).get('status')=='ACCEPTED_CERTIFICATE':
                accepted+=1
            else:
                failures.append({'control':name,'optimized':optimized,'output':result.stdout+result.stderr})
        for name,value,is_raw in attacks:
            result=check(value,optimized,is_raw)
            try:
                status=json.loads(result.stdout).get('status')
            except (ValueError,TypeError):
                status=None
            if result.returncode==1 and status=='INVALID_CERTIFICATE':
                rejected+=1
            else:
                failures.append({'attack':name,'optimized':optimized,'code':result.returncode,'output':result.stdout+result.stderr})
    unchanged=before==snapshot()
    report={'status':'PASS' if not failures and unchanged else 'FAIL','attack_cases':len(attacks),
            'rejections':rejected,'valid_controls_accepted':accepted,'modes':['-I','-I -O'],
            'package_unchanged':unchanged,'failures':failures}
    print(canonical(report))
    return 0 if report['status']=='PASS' else 1

if __name__=='__main__':
    sys.exit(main())
