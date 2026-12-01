#!/usr/bin/env python3
"""Adversarial certificate checks, incomplete gestures, and true process isolation."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from synthesize import build_certificate


ROOT=Path(__file__).resolve().parent


def development_certificates():
    return {name:build_certificate(json.loads((ROOT/'specs'/f'{name}.json').read_text()))
            for name in ('algebra','order','probability','mechanical','polynomial_probe')}


def mutations(certificates):
    out=[]
    def change(label,kind,path,value):
        cert=copy.deepcopy(certificates[kind]); node=cert
        for key in path[:-1]: node=node[key]
        node[path[-1]]=value;out.append((label,cert))
    change('source_binding','mechanical',['source','a'],'2')
    change('unknown_certificate_field','probability',['unsupported'],True)
    change('wrong_initial_joint','probability',['initial_observation','probabilities',0],'0')
    change('stale_marginal_pane','probability',['replay',6,'observation','pairs',0,0],'1/4')
    change('empty_replay','probability',['replay'],[])
    change('rank_claim','probability',['analysis','derived','rank'],6)
    change('wrong_nullspace','probability',['analysis','derived','direction',0],'-1/8')
    change('false_fiber_crossing','probability',['analysis','derived','fiber_sign'],'changes_sign')
    change('omitted_zero_contact','probability',['analysis','strata','fiber'],['-1','1'])
    ci=next(i for i,c in enumerate(certificates['probability']['analysis']['exposure']['catalogue']) if c['id']=='label_collinearity')
    change('forged_warrant','probability',['analysis','exposure','catalogue',ci,'warrant'],'Universal')
    change('nonexposing_layout_witness','probability',['analysis','exposure','catalogue',ci,'witness'],[{'type':'layout','value':'0'}])
    change('wrong_critical_energy','mechanical',['analysis','derived','critical_energies',0],'-1/3')
    change('wrong_damping_threshold','mechanical',['analysis','derived','damping_discriminant',0],'-7')
    change('wrong_lie_derivative','mechanical',['analysis','derived','lie_derivative',0,'coefficient'],'-2')
    change('omitted_damping_zero','mechanical',['analysis','strata','damping'],certificates['mechanical']['analysis']['strata']['damping'][1:])
    change('false_conservation','mechanical',['replay',9,'observation','flow_conserves'],True)
    change('boolean_for_integer','algebra',['initial_state','base'],False)
    idx=next(i for i,r in enumerate(certificates['algebra']['analysis']['finite']['states']) if not r['observation']['associative'])
    change('false_associativity','algebra',['analysis','finite','states',idx,'observation','associative'],True)
    change('unjustified_native_tier','algebra',['analysis','laws',2,'native_tier'],'A')
    change('forged_edit_preservation','algebra',['analysis','laws',2,'gestures','edit','preserves_when_true'],True)
    change('wrong_crown_homology','order',['initial_observation','betti'],[1])
    change('nonopen_subset','order',['initial_observation','opens'],[[],[2]])
    change('forged_beat_retraction','order',['analysis','finite','beat_retracts',0,'map',0,1],7)
    change('wrong_boundary_rank','order',['analysis','finite','states',0,'complex','boundary_ranks',1],2)
    change('missing_polynomial_root','polynomial_probe',['analysis','derived','roots'],certificates['polynomial_probe']['analysis']['derived']['roots'][:1])
    change('forged_sturm_chain','polynomial_probe',['analysis','derived','sturm',0,0],'17')
    change('wrong_algebraic_cell_truth','polynomial_probe',['analysis','derived','cells',2,'truth',0],True)
    change('omitted_exact_jump','polynomial_probe',['analysis','strata','jumps'],[])
    change('noncrossing_algebraic_witness','polynomial_probe',['analysis','exposure','catalogue',0,'witness','actions',0,'value'],'0')
    return out


def run_experiments():
    certificates=development_certificates()
    with tempfile.TemporaryDirectory(prefix='q61-isolated-') as tmp:
        tmp=Path(tmp); shutil.copy2(ROOT/'checker.py',tmp/'checker.py')
        paths=[]
        for name,cert in certificates.items():
            path=tmp/(name+'.json');path.write_text(json.dumps(cert));paths.append(path.name)
        command=[sys.executable,'-I','checker.py',*paths]
        result=subprocess.run(command,cwd=tmp,capture_output=True,text=True,check=False)
        positive=[json.loads(line) for line in result.stdout.splitlines() if line.strip()]
        if result.returncode or len(positive)!=len(paths) or any(r['status']!='accepted' for r in positive):
            raise RuntimeError('isolated positive verification failed: '+result.stdout+result.stderr)
        mutation_records=[]
        for label,cert in mutations(certificates):
            path=tmp/(label+'.json');path.write_text(json.dumps(cert))
            result=subprocess.run([sys.executable,'-I','checker.py',path.name],cwd=tmp,capture_output=True,text=True,check=False)
            report=json.loads(result.stdout)
            if result.returncode==0 or report['status']!='rejected': raise RuntimeError('mutation was not rejected: '+label)
            mutation_records.append(dict(name=label,result='rejected',reason=report['error']))
        incomplete=[]
        for name in ('algebra','order','probability','mechanical'):
            source=copy.deepcopy(certificates[name]['source']);source['layout_enabled']=False;source['id']=name+'_locked'
            cert=build_certificate(source);path=tmp/(source['id']+'.json');path.write_text(json.dumps(cert))
            result=subprocess.run([sys.executable,'-I','checker.py',path.name],cwd=tmp,capture_output=True,text=True,check=False)
            report=json.loads(result.stdout)
            if result.returncode or report['exposure_complete'] or not report['unexposed']:
                raise RuntimeError('incomplete gesture control was not diagnosed: '+name)
            strict=subprocess.run([sys.executable,'-I','checker.py','--require-exposure',path.name],cwd=tmp,capture_output=True,text=True,check=False)
            if strict.returncode==0: raise RuntimeError('strict exposure gate accepted incomplete control')
            incomplete.append(dict(id=source['id'],unexposed=report['unexposed'],strict_gate='rejected'))
        return dict(status='ok',isolated_checker_files=['checker.py','certificate JSON data only'],
                    isolated_positive_certificates=len(positive),mutation_rejections=len(mutation_records),
                    incomplete_gesture_diagnoses=len(incomplete),mutations=mutation_records,incomplete=incomplete)


def main():
    report=run_experiments();(ROOT/'reports').mkdir(exist_ok=True)
    (ROOT/'reports/experiments.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('mutations','incomplete')},sort_keys=True))


if __name__=='__main__': main()
