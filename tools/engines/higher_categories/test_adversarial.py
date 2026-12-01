"""Forgery rejection tests against independently authored checker logic."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import checker
import synthesizer

ROOT=Path(__file__).resolve().parent


def job_certificate(world,job):
    c=json.loads((ROOT/'certificates'/('world'+str(world)+'.json')).read_text())
    k=next(i for i,j in enumerate(c['jobs']) if j['id']==job)
    c['request']['jobs']=[c['request']['jobs'][k]]
    c['jobs']=[c['jobs'][k]]
    c['request_sha256']=checker.digest(c['request'])
    return c


class ForgeryTests(unittest.TestCase):
    def reject(self,c):
        with self.assertRaises((checker.Invalid,ValueError,KeyError,TypeError,IndexError)):
            checker.verify(c)

    def test_illegal_crossing_flip(self):
        c=job_certificate(2,'braid_R3');j=c['jobs'][0]
        req=c['request']['jobs'][0];target=[-2,1,2]
        j['states'][-1]['data']=synthesizer.braid_state(req['strands'],target,3)
        j['moves'][0]['witness']['after']=target
        self.reject(c)

    def test_forged_yang_baxter_shortcut(self):
        c=job_certificate(2,'braid_R3');c['jobs'][0]['moves'][0]['witness']['after']=[];self.reject(c)

    def test_broken_wire_type(self):
        c=job_certificate(1,'interchange');c['jobs'][0]['states'][0]['data']['wires'][0]['type']='missing';self.reject(c)

    def test_broken_wire_incidence(self):
        c=job_certificate(1,'interchange');c['jobs'][0]['states'][0]['data']['wires'][0]['target']='input:0';self.reject(c)

    def test_generator_port_forgery(self):
        c=job_certificate(1,'interchange');c['jobs'][0]['states'][0]['data']['boxes'][0]['out']='missing';self.reject(c)

    def test_event_crosses_same_lane(self):
        c=job_certificate(1,'interchange');c['jobs'][0]['moves'][0]['witness']['position']=2;self.reject(c)

    def test_scalar_motion_false_clearance(self):
        c=job_certificate(1,'eckmann_hilton');c['jobs'][0]['moves'][0]['witness']['minimum_distance2']='14400';self.reject(c)

    def test_scalar_collision(self):
        c=job_certificate(1,'eckmann_hilton');c['jobs'][0]['states'][1]['data']['disks'][0]['center']=[60,140];self.reject(c)

    def test_fake_pentagon_filler(self):
        c=job_certificate(1,'invertible_incoherent_cochain');j=c['jobs'][0]
        j['faces'][0].update({'coherent':True,'products':['1','1'],'defect':'1'})
        j['claims']['coherent']=True;self.reject(c)

    def test_omitted_nonunit_defect(self):
        c=job_certificate(1,'invertible_incoherent_cochain');c['jobs'][0]['claims']['defects'][-1]['value']='1';self.reject(c)

    def test_nontrivial_cocycle_false_obstruction(self):
        c=job_certificate(1,'nontrivial_coherent_cocycle');c['jobs'][0]['claims']['coherent']=False;self.reject(c)

    def test_wrong_associator_weight(self):
        c=job_certificate(1,'invertible_incoherent_cochain');c['jobs'][0]['moves'][0]['witness']['weight']='37';self.reject(c)

    def test_missing_coherence_edge(self):
        c=job_certificate(1,'K4');c['jobs'][0]['faces'][0]['paths'][0].pop();self.reject(c)

    def test_parallel_path_false_end(self):
        c=job_certificate(1,'K5');c['jobs'][0]['faces'][0]['paths'][1]=c['jobs'][0]['faces'][1]['paths'][0];self.reject(c)

    def test_wrong_loday_coordinate(self):
        c=job_certificate(1,'K5');c['jobs'][0]['states'][0]['data']['coords'][0]+=1;self.reject(c)

    def test_missing_polytope_facet(self):
        c=job_certificate(1,'K5');c['jobs'][0]['geometry']['facets'].pop();self.reject(c)

    def test_wrong_facet_bound(self):
        c=job_certificate(1,'K5');c['jobs'][0]['geometry']['facets'][0]['bound']=-1;self.reject(c)

    def test_corrupt_cochain_polytope(self):
        c=job_certificate(1,'nontrivial_coherent_cocycle');c['jobs'][0]['geometry']['edges'].pop();self.reject(c)

    def test_missing_p4_face(self):
        c=job_certificate(2,'four_strand_coherence_sphere');c['jobs'][0]['faces'].pop();self.reject(c)

    def test_rank3_wrong_facet_orientation(self):
        c=job_certificate(2,'four_strand_coherence_sphere');c['jobs'][0]['geometry']['rank3_cell']['oriented_faces'][0]['orientation']*=-1;self.reject(c)

    def test_rank3_overlapping_disks(self):
        c=job_certificate(2,'four_strand_coherence_sphere');cell=c['jobs'][0]['geometry']['rank3_cell'];cell['disks'][1][0]=cell['disks'][0][0];self.reject(c)

    def test_rank3_false_dimension(self):
        c=job_certificate(2,'four_strand_coherence_sphere');c['jobs'][0]['geometry']['rank3_cell']['vertex_dimension']=1;self.reject(c)

    def test_rank3_false_rim(self):
        c=job_certificate(2,'four_strand_coherence_sphere');c['jobs'][0]['geometry']['rank3_cell']['boundary'].pop();self.reject(c)

    def test_rank3_undeclared_generator(self):
        c=job_certificate(2,'four_strand_coherence_sphere');c['request']['jobs'][0]['higher_coherence']='none';c['request_sha256']=checker.digest(c['request']);self.reject(c)

    def test_rank3_forged_face_substitution(self):
        c=job_certificate(2,'four_strand_coherence_sphere');cell=c['jobs'][0]['geometry']['rank3_cell'];cell['movies'][0]['paths'][1]=cell['movies'][0]['paths'][0];self.reject(c)

    def test_rank3_nonparallel_movies(self):
        c=job_certificate(2,'four_strand_coherence_sphere');cell=c['jobs'][0]['geometry']['rank3_cell'];cell['movies'][1]['paths'][-1]=cell['movies'][1]['paths'][-2];self.reject(c)

    def test_undeclared_geometry_cannot_claim_higher_cell(self):
        c=job_certificate(1,'K4');c['jobs'][0]['geometry']['rank3_cell']={'basis':'E3_generator','disks':[['invented'],['invented']],'boundary':['invented_state'],'movies':[]};self.reject(c)

    def test_unchecked_face_source_cannot_change_UI_path(self):
        c=job_certificate(1,'K4');c['jobs'][0]['faces'][0]['source']='not_a_state';self.reject(c)

    def test_exponent_rational_not_accepted_by_checker_alone(self):
        c=job_certificate(2,'braid_R2');c['jobs'][0]['states'][0]['data']['strands'][0]['points'][0][0]='4e1';self.reject(c)

    def test_synthesizer_rejects_unsupported_rational_literal(self):
        c=job_certificate(1,'invertible_incoherent_cochain');req=c['request'];req['jobs'][0]['omega'][-1]='2e0'
        with self.assertRaises(ValueError):synthesizer.synthesize(req)

    def test_undeclared_input_parameter_rejected(self):
        c=job_certificate(1,'K4');c['request']['jobs'][0]['associator_weight']='2';c['request_sha256']=checker.digest(c['request']);self.reject(c)

    def test_boolean_cannot_impersonate_coordinate(self):
        c=job_certificate(1,'K5');j=c['jobs'][0];d=next(s['data'] for s in j['states'] if 1 in s['data']['coords']);d['coords'][d['coords'].index(1)]=True;self.reject(c)

    def test_integer_cannot_impersonate_false_coherence(self):
        c=job_certificate(1,'invertible_incoherent_cochain');c['jobs'][0]['faces'][0]['coherent']=0;self.reject(c)

    def test_unknown_state_semantics_rejected(self):
        c=job_certificate(1,'K4');c['jobs'][0]['states'][0]['data']['word']=[1,1];self.reject(c)

    def test_geometry_on_unrelated_job_rejected(self):
        c=job_certificate(3,'confluent_critical_pair');c['jobs'][0]['geometry']={'rank3_cell':{'basis':'E3_generator','disks':[[],[]],'boundary':[]}};self.reject(c)

    def test_false_hexagon_word(self):
        c=job_certificate(2,'yang_baxter_hexagon');c['jobs'][0]['faces'][0]['words'][0]=[1,1];self.reject(c)

    def test_swapped_permutation_coordinates(self):
        c=job_certificate(2,'four_strand_coherence_sphere');c['jobs'][0]['states'][0]['data']['coords'][0]=9;self.reject(c)

    def test_missing_D2_action(self):
        c=job_certificate(1,'K5');c['jobs'][0]['d2'][0]['targets'].pop();self.reject(c)

    def test_D2_aliasing(self):
        c=job_certificate(1,'K5');ts=c['jobs'][0]['d2'][0]['targets'];ts[1]['anchor']=ts[0]['anchor'];self.reject(c)

    def test_false_D2_margin(self):
        c=job_certificate(1,'K5');c['jobs'][0]['d2'][0]['radius2']=901;self.reject(c)

    def test_symmetric_rule_in_three_dimensions(self):
        c=job_certificate(2,'symmetric_square');req=c['request']['jobs'][0];req['mode']=3
        for s in c['jobs'][0]['states']:s['data']=synthesizer.braid_state(req['strands'],s['data']['word'],3)
        c['request_sha256']=checker.digest(c['request']);self.reject(c)

    def test_ambient_dimension_forgery(self):
        c=job_certificate(2,'braid_R3');c['jobs'][0]['states'][0]['data']['ambient_dimension']=4;self.reject(c)

    def test_strand_geometry_collision(self):
        c=job_certificate(2,'braid_R2');j=c['jobs'][0]
        for s in j['states'][0]['data']['strands']:s['points'][1][2]=0
        self.reject(c)

    def test_crossing_type_forgery(self):
        c=job_certificate(2,'braid_R2');c['jobs'][0]['states'][0]['data']['strands'][0]['type']='missing';self.reject(c)

    def test_false_artin_identity(self):
        c=job_certificate(2,'braid_square_separated');c['jobs'][0]['claims']['obstruction']['left']=[[1],[2],[3]];self.reject(c)

    def test_bad_four_dimensional_fan(self):
        c=job_certificate(2,'symmetric_square');c['jobs'][0]['moves'][0]['witness']['fan']['apex']=[0,0,0];self.reject(c)

    def test_ribbon_uncompensated_as_framed(self):
        c=job_certificate(2,'ribbon_twist');c['jobs'][0]['moves'][0]['target']='s1'
        c['jobs'][0]['d2'][0]['targets'][0]['target']='s1';self.reject(c)

    def test_writhe_sign_forgery(self):
        c=job_certificate(2,'ribbon_twist');c['jobs'][0]['states'][1]['data']['crossings'][0]['sign']*=-1;self.reject(c)

    def test_undeclared_rewrite(self):
        c=job_certificate(3,'confluent_critical_pair');c['jobs'][0]['moves'][0]['witness']['rule']='invented';self.reject(c)

    def test_nonconfluent_false_unique_normal_form(self):
        c=job_certificate(3,'nonconfluent_control');c['jobs'][0]['claims']['normal_forms'].pop();self.reject(c)

    def test_omitted_rewrite_branch(self):
        c=job_certificate(3,'nonconfluent_control');c['jobs'][0]['moves'].pop();self.reject(c)

    def test_joining_face_without_E3_declaration(self):
        c=job_certificate(3,'confluent_critical_pair');c['request']['jobs'][0]['coherence']='none'
        c['request_sha256']=checker.digest(c['request']);c['jobs'][0]['claims']['coherence_basis']='none';self.reject(c)

    def test_fake_E3_basis(self):
        c=job_certificate(3,'confluent_critical_pair');c['jobs'][0]['faces'][0]['basis']='same_endpoint';self.reject(c)

    def test_input_hash_forgery(self):
        c=job_certificate(1,'K4');c['request_sha256']='0'*64;self.reject(c)

    def test_input_rebinding_even_with_recomputed_hash(self):
        c=job_certificate(1,'K4');expected=copy.deepcopy(c['request']);c['request']['id']='other'
        c['request_sha256']=checker.digest(c['request'])
        with self.assertRaises(checker.Invalid):checker.verify(c,expected)

    def test_missing_job(self):
        c=job_certificate(1,'K4');c['jobs']=[];self.reject(c)

    def test_duplicate_move_ID(self):
        c=job_certificate(1,'K4');c['jobs'][0]['moves'][1]['id']=c['jobs'][0]['moves'][0]['id'];self.reject(c)

    def test_numeric_move_ID_cannot_break_UI_routing(self):
        c=job_certificate(1,'interchange');j=c['jobs'][0];old=j['moves'][0]['id'];j['moves'][0]['id']=987
        for ctx in j['d2']:
            for t in ctx['targets']:
                if t['move']==old:t['move']=987
        self.reject(c)

    def test_unknown_calculus(self):
        c=job_certificate(1,'K4');c['request']['jobs'][0]['kind']='arbitrary'
        c['jobs'][0]['kind']='arbitrary';c['request_sha256']=checker.digest(c['request']);self.reject(c)

    def test_planar_movie_cannot_visit_nonembedded_frames(self):
        c=job_certificate(2,'braid_R2');req=c['request']['jobs'][0]
        req.update({'mode':2,'start':[],'goal':[],'max_steps':2})
        data=lambda w:synthesizer.braid_state(req['strands'],w,2)
        j=c['jobs'][0]
        j['states']=[{'id':f's{i}','label':str(w),'data':data(w)} for i,w in enumerate([[],[1,-1],[]])]
        j['moves']=[{'id':'m0','source':'s0','target':'s1','rule':'R2_inverse','witness':{'position':0,'before':[],'after':[1,-1]}},
                    {'id':'m1','source':'s1','target':'s2','rule':'R2','witness':{'position':0,'before':[1,-1],'after':[]}}]
        j['d2']=[{'source':f's{i}','targets':[{'move':f'm{i}','target':f's{i+1}','anchor':[80,360]}],'delta2':None,'radius2':None} for i in range(2)]
        j['claims']={'status':'movie','equivalent':True,'tier':'A2','search':{'max_steps':2,'visited':3,'max_word_length':2}}
        c['request_sha256']=checker.digest(c['request']);self.reject(c)

    def test_standalone_copied_checker_in_empty_directory(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'checker.py').write_bytes((ROOT/'checker.py').read_bytes())
            for w in (1,2,3):
                cp=ROOT/'certificates'/f'world{w}.json';rp=ROOT/'worlds'/f'world{w}.json'
                r=subprocess.run([sys.executable,'-I',str(p/'checker.py'),str(cp),'--request',str(rp)],cwd=p,capture_output=True,text=True)
                self.assertEqual(r.returncode,0,r.stderr)
                self.assertEqual(json.loads(r.stdout)['status'],'ok')


if __name__=='__main__':unittest.main()
