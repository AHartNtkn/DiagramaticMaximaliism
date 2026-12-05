#!/usr/bin/env python3
"""Run the declared reader on actual SVG marks, then complete matched replays.
The reader does not import a source evaluator or constructions.json.
Exact control equations are the printed reader legend, not task answers.
"""
from fractions import Fraction as F
from pathlib import Path
import json
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent
NS='{http://www.w3.org/2000/svg}'

def parse(name):
 root=ET.parse(ROOT/'figures'/name).getroot()
 return {tag:list(root.iter(NS+tag)) for tag in ['text','line','circle','rect']}
def xy(e):return F(e.attrib['x']),F(e.attrib['y'])
def text_at(elements,x,y):
 match=[e.text for e in elements if xy(e)==(F(x),F(y))]
 assert len(match)==1,(x,y,match)
 return match[0]
def line_coords(e):return tuple(F(e.attrib[k]) for k in ['x1','y1','x2','y2'])

# A1: integer labels sit on actual strokes; read their two endpoint labels.
a=parse('A-pair-worksheet.svg');pairs={};pair_heights={}
for label in a['text']:
 if label.attrib.get('class')!='label' or not (label.text or '').isdigit():continue
 n=int(label.text);tx,ty=xy(label);ty-=5
 matching=[]
 for stroke in a['line']:
  x1,y1,x2,y2=line_coords(stroke)
  if (tx-x1)*(y2-y1)==(ty-y1)*(x2-x1) and x1<tx<x2:matching.append((x1,y1,x2,y2))
 assert len(matching)==1
 x1,y1,x2,y2=matching[0]
 pairs[n]=(text_at(a['text'],x1-15,y1+5),text_at(a['text'],x2+15,y2+5))
 pair_heights[n]=(y1,y2)
assert len(pairs)==9 and len(set(pairs.values()))==9
pair_ids={pair:n for n,pair in pairs.items()}
height_ids={pair:n for n,pair in pair_heights.items()}

def pair_read(word):
 comparisons=[]
 for left,right in zip(word,word[1:]):
  k=pairs[left][1];u=pairs[right][0];ky=pair_heights[left][1];uy=pair_heights[right][0]
  assert (ky==uy)==(k==u)
  comparisons.append({'left':left,'right':right,'k_left':k,'u_right':u,'k_height':str(ky),'u_height':str(uy),'equal':ky==uy})
  if ky==uy:return {'result':0,'comparisons':comparisons,'result_stroke_lookups':0}
 result=height_ids[pair_heights[word[0]][0],pair_heights[word[-1]][1]]
 return {'result':result,'comparisons':comparisons,'result_stroke_lookups':1}
awords=[[12,n,5,10] for n in [1,2,3]]
aread=[{'word':w,**pair_read(w)} for w in awords]

# A2: read segment incidence and endpoint text in each native-ID card.
a2=parse('A-action-worksheet.svg');actions={}
for header in a2['text']:
 if header.attrib.get('class')!='matrix':continue
 n=int(header.text.split()[0]);hx,hy=xy(header);x0=hx-15;y0=hy-25
 maps={}
 for stroke in a2['line']:
  x1,y1,x2,y2=line_coords(stroke)
  if x1==x0+42 and x2==x0+185 and y0<y1<y0+228:
   inp=text_at(a2['text'],x1-12,y1+5);out=text_at(a2['text'],x2+12,y2+5)
   maps[inp]=out
 assert set(maps)=={'p','q','r'}
 actions[n]=maps
assert set(actions)==set(range(16))
vectors={'0':(0,0),'p':(1,0),'q':(0,1),'r':(1,1)}
def action_read(word):
 traces=[];ends=[];steps=0
 for start in ['p','q']:
  x=start;trace=[]
  for n in reversed(word):
   if x=='0':trace.append({'matrix':n,'in':'0','out':'0','operation':'zero remains zero'});continue
   y=actions[n][x];trace.append({'matrix':n,'in':x,'out':y,'operation':'trace segment'});steps+=1;x=y
  traces.append({'start':start,'steps':trace});ends.append(vectors[x])
 (a,c),(b,d)=ends
 return {'result':8*a+4*b+2*c+d,'traces':traces,'segment_traces':steps,'id_reconstructions':1}
aactions=[{'word':w,**action_read(w)} for w in [[7,11,14],[12,7,1,14]]]

# B1: pair records come from text and filled/unfilled endpoints in each drawn row.
b=parse('B-boundary-pair-worksheet.svg');g=[]
for stroke in b['line']:
 x1,y1,x2,y2=line_coords(stroke);assert y1==y2
 left=next(c for c in b['circle'] if F(c.attrib['cx'])==x1 and F(c.attrib['cy'])==y1)
 right=next(c for c in b['circle'] if F(c.attrib['cx'])==x2 and F(c.attrib['cy'])==y2)
 u=int(text_at(b['text'],x1,y1+5));v=int(text_at(b['text'],x2,y2+5))
 numerator=int(text_at(b['text'],475,y1+5))
 selected=(left.attrib['fill']!='white')!=(right.attrib['fill']!='white')
 g.append({'u':u,'v':v,'numerator':numerator,'crosses_selected_set':selected})
assert len(g)==15
cut=F(sum(row['numerator'] for row in g if row['crosses_selected_set']),20874)
s=dict(zip([0,1,2,9,10,11],map(F,[2,-1,F(3,2),0,F(4,3),-2])))
q0=sum(F(row['numerator'],20874)*(s[0]-s[row['v']]) for row in g if row['u']==0)

# B2: sign is recovered by vertical order against visible segments, not by
# inserting the native answer. Exact coordinates use the public axis recipe.
def vertical_read(name,x,z,bounds):
 elems=parse(name);xlo,xhi,zlo,zhi=bounds
 px=F(100)+570*(x-xlo)/(xhi-xlo);py=F(105)+570*(zhi-z)/(zhi-zlo)
 results={}
 for stroke in elems['line']:
  color=stroke.attrib['stroke']
  if color not in ['#185a73','#91462c']:continue
  x1,y1,x2,y2=line_coords(stroke)
  if not (100<=x1<=670 and 100<=x2<=670 and 105<=y1<=675 and 105<=y2<=675):continue
  if not min(x1,x2)<=px<=max(x1,x2):continue
  yline=y1+(px-x1)*(y2-y1)/(x2-x1)
  native_above=py<yline
  current=9 if color=='#185a73' else 10
  positive=(not native_above) if current==9 else native_above
  results[current]={'positive':positive,'native_vertical_position':'above' if native_above else 'below','vertical_gap_pixels':str(abs(py-yline))}
 return results
qread=vertical_read('B-control-overview.svg',F(1,2),F(9,10),(F(0),F(1),F(0),F(1)))
pread=vertical_read('B-control-detail.svg',F(1,2),F(3,4),(F(9,20),F(11,20),F(7,10),F(4,5)))
assert set(qread)=={9,10} and set(pread)=={10}
# C9 is below the entire detail rectangle at x=1/2; this exact comparison
# is from the printed C9 equation and the detail rectangle's lower axis bound.
c9_at_half=(F(2912)*F(1,2)-490)/2954
assert c9_at_half<F(7,10)
pread[9]={'positive':False,'native_vertical_position':'above C9, which lies below the detail rectangle','legend_comparison':str(c9_at_half)+' < 7/10'}

# The exact common point uses the two equations printed in the reader legend.
a,b,c,d=map(F,[2912,-2954,1224,1683]);r1,r2=map(F,[490,1869])
determinant=a*d-b*c
zero=( (r1*d-b*r2)/determinant, (a*r2-r1*c)/determinant )
assert all(F(0)<x<F(1) for x in zero)
reader={'A_pairs_from_svg':pairs,'A_pair_tasks':aread,'A_action_tasks':aactions,'B_boundary_rows_from_svg':g,'B_cut_result':str(cut),'B_rational_q0':str(q0),'B_Q_visual':qread,'B_P_visual':pread,'B_exact_line_intersection':[str(x) for x in zero],'native_source_evaluation_calls':0}
(ROOT/'reader-results.json').write_text(json.dumps(reader,indent=2)+'\n')

# The symbolic program separately prepares its mathematics from fixed native
# probes. Nothing parsed from SVGs is an input to that program.
symbolic=json.loads((ROOT/'symbolic-results.json').read_text())
assert symbolic['forbidden_dependencies_used']==[]
assert symbolic['A_pair_answers']==[r['result'] for r in aread]
assert symbolic['A_general_answers']==[r['result'] for r in aactions]
assert symbolic['B_cut_answer']==str(cut)
assert symbolic['B_q0']==str(q0)
assert symbolic['B_common_zero']==[str(x) for x in zero]
for case,reading in [('P',pread),('Q',qread)]:
 values=list(map(F,symbolic['B_'+case+'_currents']))
 assert all((v>0)==reading[e]['positive'] for v,e in zip(values,[9,10]))
first_gap=F(570)*(F(3,4)-F(419,561))
detail_gap=first_gap*10
staged={
 'status':'complete constructive staged route, not a separately executed or independently discovered competitor',
 'stage_1_questions':{'A1':'restricted word product and annihilating second-factor replacement','A2':'arbitrary matrix word products','B1':'boundary cut injection and rational q0','B2':'common zero and P/Q current directions'},
 'stage_2_reading_contract':{'A1':'nine factors, common u/k endpoint heights, adjacency equality, outside-pair retrieval','A2':'all sixteen actions, two right-to-left traces, ID reconstruction','B1':'fifteen weighted pairs, endpoint membership, exact rational arithmetic','B2':'two affine zero loci, vertical order, exact equation solve, unit-square overview plus detail if needed'},
 'stage_3_supplied_figures':['figures/A-pair-worksheet.svg','figures/A-action-worksheet.svg','figures/B-boundary-pair-worksheet.svg','figures/B-control-overview.svg','figures/B-control-detail.svg'],
 'B_precision_obligation':{'P_fixed_full_range_passes_8px_rule':first_gap>=8,'P_detail_passes_8px_rule':detail_gap>=8,'completed_solution':'retain the exact P question with the supplied detail panel; use Q for the full-range categorical reading'},
 'condition_for_separate_decisions':'freeze the inquiry with a verified reading contract covering required distinctions, precision, domain and resources',
 'validation_scope':'the supplied figures and reading rules are tested by the same graphical reader; this is not a third independent run',
 'additional_native_evaluations':0,
}
comparison={'status':'separately prepared symbolic and graphical replays with equal disclosed mathematics, plus an explicit constructive staged route; no blind discovery or speed comparison','version':'2 after independent audit','common_discovery_input_calls':{'A_binary':512,'A_projection':16,'B_equilibrium':64},'common_knowledge':'public laws, elementary arithmetic, and disclosed derivations in PROPOSAL.md; methodology qualifications in METHOD-CORRECTIONS.md','symbolic':symbolic,'question_first_then_drawing':staged,'graphical_reader':{'file':'reader-results.json','A_pair_adjacency_comparisons':sum(len(r['comparisons']) for r in aread),'A_pair_result_lookups':sum(r['result_stroke_lookups'] for r in aread),'A_full_action_segment_traces':sum(r['segment_traces'] for r in aactions),'A_full_action_id_reconstructions':2,'B_cut_membership_tests':15,'B_cut_selected_rows':sum(r['crosses_selected_set'] for r in g),'B_cut_additions':8,'B_cut_divisions':1,'B_q0_incident_rows':5,'B_sign_comparisons':4,'B_exact_coordinate_solve':'two rational linear equations'}}
(ROOT/'comparison-results.json').write_text(json.dumps(comparison,indent=2)+'\n')
# Comparison with separately generated native certificates is a final check;
# certificate values were not inputs to any graphical reading above.
cert=json.loads((ROOT/'independent/consequence-verification.json').read_text())
supp=json.loads((ROOT/'independent/supplement-verification.json').read_text())
assert [r['result'] for r in aread]==[r['result'] for r in cert['A']['word_tasks']]
assert [r['result'] for r in aactions]==[r['result'] for r in supp['A_words']]
assert {str(n):list(pair) for n,pair in pairs.items()}==cert['A']['pair_u_k']
assert {str(n):[m[k] for k in ['p','q','r']] for n,m in actions.items()}==cert['A']['action_rows_p_q_r']
assert str(cut)==cert['B']['cut_certificate']['selected_injection_sum']
assert str(q0)==cert['B']['fresh_rational_certificate']['injection'][0]
for row in g:
 i=[0,1,2,9,10,11].index(row['u']);j=[0,1,2,9,10,11].index(row['v'])
 assert F(row['numerator'],20874)==F(cert['B']['offdiagonal_conductances_g'][i][j])
assert [str(x) for x in zero]==[cert['B']['simultaneous_zero']['x'],cert['B']['simultaneous_zero']['z']]
for value,e in zip(cert['B']['local_test']['native_currents_j9_j10'],[9,10]):
 assert (F(value)>0)==pread[e]['positive']
for record in supp['B_Q']['currents_and_directions']:
 assert (F(record['current'])>0)==qread[record['edge_id']]['positive']
geometry=json.loads((ROOT/'geometry.json').read_text())
for plot in geometry['control_plots']:
 xlo,xhi,zlo,zhi=map(F,plot['bounds']);ox,oy=map(F,plot['origin']);side=F(plot['side'])
 for segment in plot['segments']:
  a,b,c=map(F,segment['native_equation'])
  for exact,serialized in zip(segment['exact_endpoints'],segment['svg_endpoints']):
   x,z=map(F,exact);assert a*x+b*z+c==0
   px=ox+side*(x-xlo)/(xhi-xlo);py=oy+side*(zhi-z)/(zhi-zlo)
   assert abs(px-F(str(serialized[0])))<F(1,10**9)
   assert abs(py-F(str(serialized[1])))<F(1,10**9)
print(json.dumps({'reader_results':'reader-results.json','comparison_results':'comparison-results.json','all_reader_checks_pass':True,'native_evaluations_this_script':0,'first_gap_pixels':str(first_gap),'detail_gap_pixels':str(detail_gap)},indent=2))
