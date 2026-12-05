#!/usr/bin/env python3
"""Repeat the designer's disclosed constructions and exact drawing recipes.
This replays decisions; it is not a program that invents the questions.
"""
from fractions import Fraction as F
from pathlib import Path
from html import escape
from math import lcm
import json
ROOT=Path(__file__).resolve().parent
FIG=ROOT/'figures';FIG.mkdir(exist_ok=True)
DRAFT=ROOT/'drafts';DRAFT.mkdir(exist_ok=True)
P={'0':(0,0),'p':(1,0),'q':(0,1),'r':(1,1)}
NAMES={v:k for k,v in P.items()}
A=[json.loads(line) for line in (ROOT/'probes/A-literal.jsonl').read_text().splitlines()]
B=[json.loads(line) for line in (ROOT/'probes/B-literal.jsonl').read_text().splitlines()]
ENT={r['arguments'][0]:r['result'] for r in A if r['operation']=='entries'}

def act(n,v):
 a,b,c,d=ENT[n];x,y=v
 return ((a*x+b*y)%2,(c*x+d*y)%2)

def svg(width,height,title):
 return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img"><title>{escape(title)}</title><style>text{{font-family:Arial,sans-serif;fill:#13232f}} .title{{font-size:23px;font-weight:600}} .label{{font-size:16px}} .small{{font-size:13px}} .tiny{{font-size:11px}} .matrix{{font-family:monospace;font-size:14px}}</style><rect width="100%" height="100%" fill="white"/>']

def txt(parts,x,y,text,cls='label',anchor='start'):
 parts.append(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{escape(str(text))}</text>')
def line(parts,x1,y1,x2,y2,stroke='#203b4d',width=2,dash=None):
 style=f' stroke-dasharray="{dash}"' if dash else ''
 parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{width}"{style}/>')
def dot(parts,x,y,label=None,r=5,fill='#203b4d'):
 parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="#203b4d" stroke-width="1.5"/>')
 if label is not None:txt(parts,x,y+5,label,'label','middle')
def done(parts,path):
 parts.append('</svg>');path.write_text('\n'.join(parts)+'\n');return '\n'.join(parts)

pairs={}
action={}
for n in range(16):
 action[n]={k:NAMES[act(n,P[k])] for k in ['p','q','r']}
 outputs=set(action[n].values())-{'0'}
 zeros=[k for k in ['p','q','r'] if action[n][k]=='0']
 if len(outputs)==1 and len(zeros)==1:pairs[n]={'u':next(iter(outputs)),'k':zeros[0]}
basis=[B[1<<i]['result'] for i in range(6)]
R=[[F(basis[j]['injection'][i]) for j in range(6)] for i in range(6)]
boundary=[0,1,2,9,10,11]
G=[{'u':boundary[i],'v':boundary[j],'weight':str(-R[i][j])} for i in range(6) for j in range(i+1,6)]
L=lcm(*[F(g['weight']).denominator for g in G])
for g in G:g['numerator']=int(L*F(g['weight']))
coeff=[[int(F(basis[i]['current'][e])*6958) for e in (9,10)] for i in range(6)]
construction={'A':{'pair_vectors':{k:list(v) for k,v in P.items()},'actions':action,'pairs':pairs,'unit_ids':[n for n in range(16) if sorted(action[n].values())==['p','q','r']]},'B':{'boundary_order':boundary,'R':[[str(x) for x in row] for row in R],'boundary_pair_denominator':L,'boundary_pairs':G,'current_scale':6958,'current_9_10_coefficients':coeff,'controls':'s=(x,0,1,0,0,z)'}}
(ROOT/'constructions.json').write_text(json.dumps(construction,indent=2)+'\n')

parts=svg(960,640,'A factor worksheet')
txt(parts,35,40,'A · factor worksheet','title')
txt(parts,35,68,'Each stroke denotes one pair (nonzero output u, nonzero zero-input k).','small')
txt(parts,35,90,'p = (1,0)     q = (0,1)     r = (1,1)     ·     Stroke crossings are not junctions.','small')
for panel,u in enumerate(['p','q','r']):
 x0=25+310*panel;y0=120
 parts.append(f'<rect x="{x0}" y="{y0}" width="290" height="385" rx="10" fill="#f7fafb" stroke="#b6c4cc"/>')
 txt(parts,x0+22,y0+34,'u = '+u,'label')
 txt(parts,x0+210,y0+34,'k','label')
 ux=x0+48;uy=y0+105+100*panel
 dot(parts,ux,uy);txt(parts,ux-15,uy+5,u,'label','end')
 for i,k in enumerate(['p','q','r']):
  kx=x0+235;ky=y0+105+100*i
  n=next(n for n,pair in pairs.items() if pair=={'u':u,'k':k})
  line(parts,ux,uy,kx,ky)
  dot(parts,kx,ky);txt(parts,kx+15,ky+5,k,'label')
  tx=ux+(kx-ux)*F(3,5);ty=uy+(ky-uy)*F(3,5)
  parts.append(f'<rect x="{float(tx)-18}" y="{float(ty)-13}" width="36" height="25" rx="5" fill="white" stroke="#b6c4cc"/>')
  txt(parts,float(tx),float(ty)+5,n,'label','middle')
  a,b,c,d=ENT[n]
  txt(parts,x0+30,y0+345+15*i,f'{n}: [{a} {b}; {c} {d}]','tiny')
txt(parts,35,545,'To read A B: compare the heights of k(A) and u(B). If equal, return 0.','label')
txt(parts,35,575,'If different, retain u(A) and k(B), then trace the unique stroke with those endpoints.','label')
txt(parts,35,610,'Task: read 12·1·5·10; then replace the second factor by 1, 2, or 3.','label')
a_pairs_svg=done(parts,FIG/'A-pair-worksheet.svg')

parts=svg(1000,1120,'A action worksheet')
txt(parts,30,38,'A · complete action worksheet','title')
txt(parts,30,64,'Each card has three input marks and four output marks. A segment joins x to A x.','small')
txt(parts,30,86,'Only marked endpoints denote values; crossings carry no incidence. Each printed ID is native.','small')
for n in range(16):
 col=n%4;row=n//4;x0=20+245*col;y0=105+245*row
 parts.append(f'<rect x="{x0}" y="{y0}" width="230" height="228" rx="8" fill="#f7fafb" stroke="#b6c4cc"/>')
 a,b,c,d=ENT[n]
 txt(parts,x0+15,y0+25,f'{n}   [{a} {b}; {c} {d}]','matrix')
 lx=x0+42;rx=x0+185
 outy={k:y0+60+43*i for i,k in enumerate(['0','p','q','r'])}
 iny={k:y0+83+43*i for i,k in enumerate(['p','q','r'])}
 for k in ['p','q','r']:
  line(parts,lx,iny[k],rx,outy[action[n][k]],width=1.8)
 for k in ['p','q','r']:
  dot(parts,lx,iny[k],r=4);txt(parts,lx-12,iny[k]+5,k,'small','end')
 for k in ['0','p','q','r']:
  dot(parts,rx,outy[k],r=4);txt(parts,rx+12,outy[k]+5,k,'small')
txt(parts,30,1110,'Task: trace inputs p and q through 7·11·14 and through 12·7·1·14 (rightmost card first).','small')
a_actions_svg=done(parts,FIG/'A-action-worksheet.svg')

parts=svg(960,790,'B boundary-pair worksheet')
txt(parts,30,38,'B · boundary-pair worksheet','title')
txt(parts,30,64,f'Every row denotes a pair weight: printed numerator / {L}. Length has no weight meaning.','small')
txt(parts,30,86,'Endpoint marks with the same printed vertex denote that same native vertex.','small')
txt(parts,30,110,'For this task the selected boundary set is {0,2,10}; its endpoint marks are filled.','small')
selected={0,2,10}
for i,g in enumerate(G):
 y=150+37*i
 line(parts,110,y,840,y,stroke='#6e8796',width=1.8)
 for x,v in [(110,g['u']),(840,g['v'])]:
  dot(parts,x,y,r=13,fill='#203b4d' if v in selected else 'white')
  parts.append(f'<text x="{x}" y="{y+5}" font-family="Arial,sans-serif" font-size="14" text-anchor="middle" style="fill:{"white" if v in selected else "#13232f"}">{v}</text>')
 parts.append(f'<rect x="400" y="{y-14}" width="150" height="28" rx="3" fill="white"/>')
 txt(parts,475,y+5,g['numerator'],'label','middle')
txt(parts,30,738,'Task: select rows with exactly one filled endpoint. Sum their numerators and divide by 20874.','label')
txt(parts,30,770,'Interpret that result as the total injection through vertices {0,2,10} for s = (1,0,1,0,1,0).','small')
b_pairs_svg=done(parts,FIG/'B-boundary-pair-worksheet.svg')

# Exact plot transformations use rational bounds; SVG decimals only serialize coordinates.
def clip_line(a,b,c,xlo,xhi,zlo,zhi):
 candidates=[]
 for x in [xlo,xhi]:
  if b:
   z=-(a*x+c)/b
   if zlo<=z<=zhi:candidates.append((x,z))
 for z in [zlo,zhi]:
  if a:
   x=-(b*z+c)/a
   if xlo<=x<=xhi:candidates.append((x,z))
 unique=[]
 for p in candidates:
  if p not in unique:unique.append(p)
 if len(unique)==0:return []
 if len(unique)!=2:raise ValueError(('line clipping',unique))
 return unique

def control_plot(filename,title,bounds=(F(0),F(1),F(0),F(1)),point_specs=(),changed=False):
 xlo,xhi,zlo,zhi=bounds
 parts=svg(820,800,title)
 txt(parts,35,38,title,'title')
 txt(parts,35,65,'Boundary assignment: s = (x,0,1,0,0,z), in order (0,1,2,9,10,11).','small')
 ox=100;oy=105;side=570
 def xy(x,z):return (float(ox+side*(x-xlo)/(xhi-xlo)),float(oy+side*(zhi-z)/(zhi-zlo)))
 for step in range(5):
  x=xlo+(xhi-xlo)*F(step,4);z=zlo+(zhi-zlo)*F(step,4)
  px,_=xy(x,zlo);_,pz=xy(xlo,z)
  line(parts,px,oy,px,oy+side,stroke='#d7e0e5',width=1)
  line(parts,ox,pz,ox+side,pz,stroke='#d7e0e5',width=1)
  txt(parts,px,oy+side+25,str(x),'small','middle')
  txt(parts,ox-14,pz+5,str(z),'small','end')
 line(parts,ox,oy+side,ox+side,oy+side,width=2)
 line(parts,ox,oy,ox,oy+side,width=2)
 txt(parts,ox+side+25,oy+side+7,'x','label')
 txt(parts,ox-5,oy-18,'z','label')
 equations=[('C9',F(2912),F(-2954),F(-490),'#185a73',None),('C10',F(1224),F(1683),F(-1869),'#91462c','9 6')]
 if changed:equations.insert(1,('C9 after change',F(4600),F(-3766),F(-1286),'#185a73','3 5'))
 geometric=[]
 for label,a,b,c,color,dash in equations:
  ends=clip_line(a,b,c,xlo,xhi,zlo,zhi)
  if not ends:
   geometric.append({'label':label,'native_equation':[str(a),str(b),str(c)],'exact_endpoints':[],'svg_endpoints':[],'note':'line does not intersect the plot rectangle'})
   continue
  p1=xy(*ends[0]);p2=xy(*ends[1])
  line(parts,*p1,*p2,stroke=color,width=2.5,dash=dash)
  geometric.append({'label':label,'native_equation':[str(a),str(b),str(c)],'exact_endpoints':[[str(x),str(z)] for x,z in ends],'svg_endpoints':[p1,p2]})
 for name,x,z in point_specs:
  xx,yy=xy(x,z);dot(parts,xx,yy,r=4,fill='white')
  txt(parts,xx+10,yy-9,name,'label')
 if not changed:
  line(parts,100,735,150,735,stroke='#185a73',width=2.5)
  txt(parts,165,740,'C9: current on edge 9 is zero.','small')
  line(parts,100,767,150,767,stroke='#91462c',width=2.5,dash='9 6')
  txt(parts,165,772,'C10: current on edge 10 is zero.','small')
 else:
  txt(parts,100,725,'C9 solid: original. C9 short dashes: edge10 conductance doubled.','small')
  txt(parts,100,750,'C10 long dashes: both laws. Line intersections carry the task information.','small')
 path=(DRAFT if filename.startswith('first-') else FIG)/filename
 output=done(parts,path)
 return output,{'file':str(path.relative_to(ROOT)),'bounds':[str(v) for v in bounds],'origin':[ox,oy],'side':side,'segments':geometric,'points':[{'name':n,'x':str(x),'z':str(z),'svg':xy(x,z)} for n,x,z in point_specs]}

_,firstgeo=control_plot('first-B-control-overview.svg','B · first proposed full-range reading',point_specs=[('P',F(1,2),F(3,4)),('Q',F(1,2),F(9,10))])
b_overview_svg,overviewgeo=control_plot('B-control-overview.svg','B · control worksheet',point_specs=[('Q',F(1,2),F(9,10))])
b_zoom_svg,zoomgeo=control_plot('B-control-detail.svg','B · detail worksheet',(F(9,20),F(11,20),F(7,10),F(4,5)),[('P',F(1,2),F(3,4))])
b_change_svg,changegeo=control_plot('B-control-changed.svg','B · conductance-change worksheet',changed=True)
geometry={'A_pair':{'panel_origin_x':[25,335,645],'panel_origin_y':120,'u_relative_x':48,'u_relative_y_by_panel':[105,205,305],'k_relative_x':235,'k_relative_y':[105,205,305],'id_label_fraction':'3/5'},'A_action':{'card_origin':[20,105],'card_step':[245,245],'columns':4,'input_relative_x':42,'output_relative_x':185,'input_relative_y':[83,126,169],'output_relative_y':[60,103,146,189]},'B_pair':{'left_x':110,'right_x':840,'row_y0':150,'row_step':37},'control_plots':[firstgeo,overviewgeo,zoomgeo,changegeo],'resolution_test':{'assumed_minimum_vertical_separation_pixels':8,'first_P_gap_exact_pixels':str(F(570)*(F(3,4)-F(419,561))),'detail_P_gap_exact_pixels':str(F(5700)*(F(3,4)-F(419,561))),'scope':'a declared design test, not human-performance evidence'}}
(ROOT/'geometry.json').write_text(json.dumps(geometry,indent=2)+'\n')

style='''<style>body{font-family:Arial,sans-serif;color:#13232f;max-width:1040px;margin:40px auto;padding:0 28px;line-height:1.5}h1{font-size:30px}h2{font-size:24px;margin-top:38px}h3{font-size:19px}p,li{font-size:16px}figure{margin:24px 0}svg{max-width:100%;height:auto;border:1px solid #d8e0e5}code{font-size:14px}table{border-collapse:collapse}th,td{border:1px solid #ccd6dc;padding:7px 12px;text-align:left}.note{padding:14px 18px;background:#f3f7f9}.page{page-break-before:always}@media print{body{margin:10mm;max-width:none}figure{break-inside:avoid}}</style>'''
A_reader=f'''<section><h1>A · reader worksheets</h1><p>The native elements are binary 2×2 matrices, with ID 8a+4b+2c+d for [a b; c d]. Addition and multiplication use arithmetic modulo2. These worksheets ask for products; no selected product result is printed.</p><h2>Offer A1: nine kinds of factor</h2><p>Introduce p=(1,0), q=(0,1), r=(1,1). For a matrix A, A(x,y)=(ax+by,cx+dy) modulo2. In this worksheet each displayed matrix sends exactly one of p,q,r to0 and sends the other two to the same nonzero value. A stroke's left endpoint is that nonzero value u; its right endpoint is the unique nonzero input k sent to0. The stroke itself is a pair label, not an action arrow.</p><figure>{a_pairs_svg}</figure><h3>Allowed reading</h3><ol><li>For adjacent factors A,B in written multiplication order, compare the height of the right endpoint k(A) with the height of the left endpoint u(B). The three heights denote p,q,r in the same order in every panel, so equal height is equivalent to equal native pair.</li><li>If they agree, the whole word has result0. If no adjacent comparison agrees, retain the first factor's left endpoint and the last factor's right endpoint, then find the stroke joining that pair.</li><li>Use the printed ID of that stroke as the product. For an empty word this worksheet supplies no rule; tasks here have at least one factor.</li></ol><p><strong>Tasks.</strong> Determine 12·1·5·10. Then choose which of 1,2,3 may replace its second factor to force result0 while keeping the other factors fixed. List the endpoint comparisons that justify each decision.</p><h2>Offer A2: arbitrary factors</h2><p>This second worksheet handles every matrix ID0,…,15. Each segment runs from a printed input on the left to its output on the right. Repeated endpoint marks on different cards denote the same binary pair; they are distinct drawn marks. Any zero input remains0 without a drawn segment.</p><figure>{a_actions_svg}</figure><h3>Allowed reading</h3><ol><li>Start from p and trace it through the rightmost factor card, then the next factor to the left, until all factors are used. Repeat for q. If a trace reaches0, it remains0.</li><li>If the resulting p-output is (a,c) and q-output is (b,d), construct the result ID8a+4b+2c+d.</li></ol><p><strong>Tasks.</strong> Determine 7·11·14 and 12·7·1·14. Explain why these tasks require information beyond the two-endpoint convention of A1.</p><p class="note"><strong>Choice that discriminates.</strong> Are all factors restricted to the nine IDs in A1, with rapid zero/nonzero tests and local replacements the priority, or must arbitrary IDs be accepted? A1 supplies one endpoint comparison per adjacent pair; A2 supplies two traces through all factors and an ID reconstruction. Both worksheets are finished; choose the scope your task requires.</p></section>'''
B_reader=f'''<section><h1>B · reader worksheets</h1><p>The native boundary vertices are (0,1,2,9,10,11). A boundary tuple s prescribes their temperatures. Each interior vertex has weighted temperature difference sum0; each edge current is its conductance times the listed-endpoint temperature difference. These worksheets provide two different consequences of that law.</p><h2>Offer B1: boundary injection and energy</h2><p>For distinct boundary vertices i,j, the pair weight g(i,j) is minus the measured injection at i when boundary j has temperature1 and all other boundaries have temperature0. A row in the figure denotes that unordered pair and weight. Its two endpoint marks denote the native vertices with those printed labels; row length carries no numerical meaning. Filled endpoint marks supply the task's selected set, not its answer.</p><figure>{b_pairs_svg}</figure><h3>Allowed reading</h3><p>When boundaries in a set S have temperature1 and the other boundaries0, select exactly those rows with one endpoint in S. Add their printed numerators and divide by20874. The result is the total native injection through S and also the sum over all 18 native edges of conductance times squared temperature difference. The cut reading follows from the supplied pair formula q(i)=Σ(j≠i)g(i,j)(s(i)−s(j)); selecting a row uses endpoint membership, and addition of exact rational labels is a charged extra reading operation.</p><p><strong>Tasks.</strong> For S={{0,2,10}}, list contributing rows and compute the total injection through S. For the rational boundary tuple (2,−1,3/2,0,4/3,−2), use the five rows incident to0 and the pair formula to compute q(0). A complete answer must distinguish the pair weights from the 18 original physical-edge conductances.</p><h2>Offer B2: two local currents under two controls</h2><p>Edge9 is (4,5), conductance2; edge10 is (5,6), conductance1. A positive current follows the listed order. Hold s=(x,0,1,0,0,z). Multiply the two currents by D=6958, a positive scale. The six measured response pairs, in boundary order, are (2912,1224), (−252,−450), (−490,−1869), (1288,312), (−504,−900), (−2954,1683).</p><p>Consequently the two zero-current lines are C9: 2912x−490−2954z=0 and C10: 1224x−1869+1683z=0. Horizontal position denotes x; upward vertical position denotes z. These are control coordinates, not spatial positions of native vertices. At fixed x, below C9 means positive current on edge9 and above C9 negative. At fixed x, above C10 means positive current on edge10 and below C10 negative. On a line the corresponding current is0. This reading is a derived consequence of the coefficient signs.</p><figure>{b_overview_svg}</figure><p><strong>Tasks.</strong> Determine whether a control pair with 0≤x,z≤1 makes both currents0. Construct that pair by intersecting the two lines, then use their printed rational equations to compute its exact coordinates. At Q=(1/2,9/10), give both native current directions by vertical comparisons.</p><h3>A close distinction needs the detail worksheet</h3><p>The same full-range panel cannot reliably separate P=(1/2,3/4) from C10 under the declared design rule requiring8 pixels of vertical separation: their gap on a570-pixel unit axis is less than8 pixels. This is a geometric design rule, not measured human performance. The following panel restricts x to[9/20,11/20] and z to[7/10,4/5]. Use P only here.</p><figure>{b_zoom_svg}</figure><p><strong>Detail task.</strong> Give both native current directions at P. State which zero line is absent from the detail rectangle and use the overview or its equation to locate that line relative to P.</p><h3>Law-change task</h3><p>Double only edge10's conductance from1 to2. The native equilibrium law is otherwise identical. The new equations, with positive scale10091, are 10091 j9=4600x−1286−3766z and 10091 j10=2448x−3738+3366z. The figure distinguishes the two versions of C9 and uses one C10 mark for coincident lines.</p><figure>{b_change_svg}</figure><p><strong>Task.</strong> Decide whether the control pair constructed above still makes both currents0. Justify your decision with exact equations or native equilibrium, not approximate pixel coincidence. Decide whether the original current magnitudes remain valid at P.</p><p class="note"><strong>Choice that discriminates.</strong> Do you need boundary injections and total energy for arbitrary rational boundary tuples, or directions and exact cancellation of the two interior currents while controlling0 and11? B1 and B2 answer those different questions. Each standalone sheet stays within two line styles; the law-comparison sheet uses three. A one-sheet budget requires selecting an offer; both offers are provided.</p></section>'''
for name,body in [('A-READER.html',A_reader),('B-READER.html',B_reader),('READER.html',A_reader+'<div class="page"></div>'+B_reader)]:
 (ROOT/name).write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Q184-02 reader worksheets</title>'+style+'</head><body>'+body+'</body></html>')
print(json.dumps({'constructed_files':['constructions.json','geometry.json','A-READER.html','B-READER.html','READER.html'],'figures':[p.name for p in sorted(FIG.glob('*.svg'))],'first_P_gap_pixels':geometry['resolution_test']['first_P_gap_exact_pixels'],'detail_P_gap_pixels':geometry['resolution_test']['detail_P_gap_exact_pixels']},indent=2))
