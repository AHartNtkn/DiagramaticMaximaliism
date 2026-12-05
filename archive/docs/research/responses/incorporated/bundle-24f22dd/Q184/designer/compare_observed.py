#!/usr/bin/env python3
"""Post-survey comparisons selected from actually viewed literal results."""
import json
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parent
A=[json.loads(x) for x in (ROOT/'probes/A-literal.jsonl').read_text().splitlines()]
B=[json.loads(x) for x in (ROOT/'probes/B-literal.jsonl').read_text().splitlines()]
M={(r['arguments'][0],r['arguments'][1]):r['result'] for r in A if r['operation']=='multiply'}
rows=[{'id':x,'distinct_products':sorted({M[x,y] for y in range(16)}),'right_zero_arguments':[y for y in range(16) if M[x,y]==0],'left_zero_arguments':[y for y in range(16) if M[y,x]==0],'square':M[x,x]} for x in range(16)]
basis=[B[1<<i]['result'] for i in range(6)]
reciprocal_equalities=[]
for i in range(6):
 for j in range(i+1,6):
  reciprocal_equalities.append({'i':i,'j':j,'left':basis[j]['injection'][i],'right':basis[i]['injection'][j],'equal':Fraction(basis[j]['injection'][i])==Fraction(basis[i]['injection'][j])})
linear_checks=[]
for e in range(64):
 for key in ['temperature','current','injection']:
  for i,value in enumerate(B[e]['result'][key]):
   predicted=sum(Fraction(basis[j][key][i]) for j in range(6) if (e>>j)&1)
   linear_checks.append(Fraction(value)==predicted)
summary={'A_rows':rows,'B_pair_equalities':reciprocal_equalities,'B_basis_injection_columns':[r['injection'] for r in basis],'B_current_coefficients':[{'edge':i,'coefficients':[r['current'][i] for r in basis]} for i in range(18)],'B_linear_comparisons':len(linear_checks),'B_linear_mismatches':sum(not x for x in linear_checks)}
(ROOT/'probes/observed-comparisons.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
