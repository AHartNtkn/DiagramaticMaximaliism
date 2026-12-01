#!/usr/bin/env python3
"""Run independent isolated-checker rejection tests against material forgeries."""
import copy
import json
from pathlib import Path
import subprocess
import tempfile


def load(root,name):
    return json.loads((root/'certificates'/(name+'.json')).read_text())


def run(root):
    root=Path(root).resolve()
    mutations=[]
    def add(label,world,mutate,raw=False):
        cert=load(root,world);spec=json.loads((root/'worlds'/(world+'.json')).read_text())
        mutate(spec if raw else cert)
        mutations.append((label,world,spec,cert))
    add('forged_determinant_expansion','delaunay4',lambda c:c['walls'][0]['terms'][0].__setitem__(0,'999'))
    add('forged_wall_source','delaunay4',lambda s:s['walls'][0].__setitem__('expr',1),True)
    add('undersized_gradient_bound','delaunay4',lambda c:c['walls'][1].__setitem__('lipschitz','0'))
    add('false_chamber_sign','delaunay4',lambda c:c['samples'][0]['signs'].__setitem__(0,-c['samples'][0]['signs'][0]))
    add('false_chamber_facts','delaunay4',lambda c:c['samples'][0].__setitem__('facts',[]))
    add('unjustified_clearance','delaunay4',lambda c:c['samples'][0].__setitem__('patch_radius','1000000'))
    add('source_binding_changed','delaunay4',lambda c:c.__setitem__('spec_sha256','0'*64))
    add('independent_wall_latch_policy','delaunay4',lambda c:c['behavior'][3].__setitem__('policy','independent_bits'))
    add('unknown_combinator','delaunay4',lambda c:c['behavior'][0].__setitem__('op','trust_the_picture'))
    add('chattering_trace_forgery','marker_exchange',lambda c:c['traces'][0]['states'][1].__setitem__('updated',not c['traces'][0]['states'][1]['updated']))
    add('illegal_straight_between_accepted','marker_exchange',lambda c:c['homotopies'][0]['candidates'][0].__setitem__('legal',True))
    add('illegal_between_selected','marker_exchange',lambda c:c['homotopies'][0].__setitem__('selected',0))
    add('synthesized_waypoint_changed','marker_exchange',lambda c:c['homotopies'][0]['candidates'][1]['vertices'][1].__setitem__(0,'99'))
    add('collision_root_erased','marker_exchange',lambda c:c['homotopies'][0]['candidates'][0]['edges'][0]['invariants'][0]['analysis'].__setitem__('roots',[]))
    add('collision_invariant_claim','marker_exchange',lambda c:c['homotopies'][0]['candidates'][0]['edges'][0]['invariants'][0].__setitem__('holds',True))
    add('lp_nonoptimal_path_accepted','polygon_lp',lambda c:c['homotopies'][1].__setitem__('status','certified'))
    add('bad_signed_corner_accepted','strands3',lambda c:c['corners'][2].__setitem__('holds',True))
    add('path_braid_word_scrambled','strands3',lambda c:c['corners'][0]['path_binding'].__setitem__('lhs_actions',['s2','s1','s2']))
    add('monodromy_erased','branch_cover',lambda c:c['corners'][0].__setitem__('lhs',[0,1]))
    add('inverse_action_claim','branch_cover',lambda c:c['corners'][2]['inverse_checks'][0].__setitem__('left',[1,2,0]))
    def bad_joint(c):
        for p in c['paths']:
            for edge in p['edges']:
                if edge['joint']['events']:
                    edge['joint']['events'].pop();return
        raise ValueError('No joint event available')
    add('joint_wall_event_erased','delaunay5',bad_joint)
    def bad_simultaneous(c):
        p=next(p for p in c['paths'] if p['id']=='simultaneous_triple_projection')
        p['edges'][0]['joint']['events'][0]['action_status']='ordered'
    add('triple_event_order_invented','strands3',bad_simultaneous)
    add('boolean_forged_as_sign','delaunay4',lambda c:c['samples'][0]['signs'].__setitem__(0,True))
    add('float_forged_as_exact_value','delaunay4',lambda c:c['samples'][0]['values'].__setitem__(0,1.0))
    outcomes=[]
    with tempfile.TemporaryDirectory(prefix='q72-forgeries-') as tmp:
        folder=Path(tmp)
        for label,world,spec,cert in mutations:
            raw=folder/'raw.json';output=folder/'certificate.json'
            raw.write_text(json.dumps(spec));output.write_text(json.dumps(cert))
            result=subprocess.run(['python3','-I',str(root/'checker.py'),str(raw),str(output)],text=True,capture_output=True)
            if result.returncode!=1 or 'FAIL' not in result.stderr+result.stdout:
                raise AssertionError('Forged certificate was not cleanly rejected: '+label+'\n'+result.stdout+result.stderr)
            outcomes.append({'id':label,'world':world,'rejected':True,'reason':(result.stderr or result.stdout).strip()})
    return {'schema':'q72-mutations-1','tested':len(outcomes),'rejected':len(outcomes),'all_rejected':True,'cases':outcomes}


def main():
    root=Path(__file__).resolve().parent
    report=run(root)
    (root/'reports').mkdir(exist_ok=True)
    (root/'reports'/'mutations.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'tested':report['tested'],'rejected':report['rejected'],'all_rejected':report['all_rejected']}))


if __name__=='__main__':main()
