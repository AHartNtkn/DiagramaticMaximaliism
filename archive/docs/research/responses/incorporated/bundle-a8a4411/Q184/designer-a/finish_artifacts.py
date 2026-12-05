#!/usr/bin/env python3
"""Produce the recorded working move and the reduced-resource control offline."""
from __future__ import annotations

import argparse
from datetime import datetime,timezone
import hashlib
from html import escape
import itertools
import json
from pathlib import Path
import subprocess
import time
from build_action_sheet import IDS, load_records, derive_action
from comparison_models import verify, value

HERE=Path(__file__).resolve().parent


def txt(x,y,s,size=19,anchor='start',bold=False,fill='#182638'):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}" fill="{fill}">{escape(s)}</text>'


def begin(width,height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
            f'<rect width="{width}" height="{height}" fill="#fffdf8"/>',
            '<style>text{font-family:DejaVu Sans,sans-serif}</style>',
            '<defs><marker id="arr" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="#215a78"/></marker></defs>']


def save_svg_png(parts,name,output):
    output.mkdir(parents=True,exist_ok=True)
    svg=output/(name+'.svg')
    svg.write_text('\n'.join(parts+['</svg>'])+'\n')
    subprocess.run(['inkscape',str(svg),'--export-type=png',
                    '--export-filename='+str(svg.with_suffix('.png'))],check=True,
                   stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)


def working_move(output):
    data=derive_action(load_records())
    actions=data['right_actions']
    first,second=actions['a06'],actions['a07']
    result=[second[first[i]] for i in range(4)]
    # The record of the actual hand trace is in inspection_03.md.
    p=begin(1500,1040)
    p += [txt(40,49,'PERFORMED MOVE · COMPOSE TWO RIGHT-ACTION CARDS',27,bold=True),
          txt(40,86,'Native question: compose(a06,a07) = ?    Follow a06 first, then a07.',22),
          txt(40,119,'The tracks are four derived row states; the native names remain labels of complete cards.',18)]
    xs=[280+270*i for i in range(4)]
    ys=[230,480,730]
    for level,action in enumerate([first,second]):
        for i,j in enumerate(action):
            p.append(f'<path d="M{xs[i]},{ys[level]+25} L{xs[j]},{ys[level+1]-25}" stroke="#215a78" stroke-width="3" fill="none" marker-end="url(#arr)"/>')
    for y,role in zip(ys,['input row','after a06','after a07']):
        p.append(txt(42,y+7,role,20,bold=True))
        for i,x in enumerate(xs):
            p.append(f'<rect x="{x-36}" y="{y-25}" width="72" height="50" rx="8" fill="white" stroke="#718094"/>')
            p.append(txt(x,y+8,f'C{i}',24,'middle'))
    p.append(txt(42,830,'Trace each initial state through both arrow layers:',22,bold=True))
    for i in range(4):
        p.append(txt(42+365*i,876,f'C{i} → C{first[i]} → C{result[i]}',24))
    p += [txt(42,935,'The four destinations (C1,C0,C3,C2) match the a03 card.',24,bold=True),
          txt(42,973,'Derived prediction: compose(a06,a07)=a03. Distinct cards and the action law license decoding.',20),
          txt(42,1008,'This sheet was saved before that native cell was requested; the later result is logged separately.',18)]
    save_svg_png(p,'working_composition',output)


def reduced_sheet(data,output):
    p=begin(1500,1110)
    p += [txt(40,48,'CHANGED READER RESOURCE · FOUR PATHS AND ONE INVERSE',26,bold=True),
          txt(40,84,'Available evidence: all 12 compose(a01,−) records and inverse(a03)=a03; public laws unchanged.',18),
          txt(40,113,'All other inverse cards, representative-product records and action cards have been withheld from this reader.',17)]
    for i,row in enumerate(data['rows']):
        y=210+180*i
        p.append(f'<rect x="28" y="{y-55}" width="1444" height="132" rx="8" fill="#f5f7f9" stroke="#a2afbb"/>')
        p.append(txt(49,y+8,f'C{i}',23,bold=True))
        for j,name in enumerate(row+[row[0]]):
            x=250+340*j
            p.append(f'<rect x="{x-56}" y="{y-26}" width="112" height="52" rx="8" fill="white" stroke="#718094"/>')
            p.append(txt(x,y+8,name,24,'middle'))
            if j<3:
                p.append(f'<path d="M{x+58},{y} L{x+280},{y}" stroke="#215a78" stroke-width="2.5" fill="none" marker-end="url(#arr)"/>')
                p.append(txt(x+170,y-15,'compose(a01,−)',15,'middle'))
    p += [txt(40,894,'Retained native inverse card: inverse(a03)=a03.',23,bold=True),
          txt(40,938,'Reopened inquiry: does taking inverse define a function of the row alone?',22),
          txt(40,980,'Continuation P preserves each row under inverse. Continuation Q sends inverse(a06) to a different row.',18),
          txt(40,1017,'Both complete group tables agree with every available record. The paths alone do not decide the inquiry.',18),
          txt(40,1062,'Extra observation to request: inverse(a06).   P predicts a09 (C1); Q predicts a04 (C2).',20,bold=True)]
    save_svg_png(p,'resource_reduced',output)


def control(output):
    start=time.perf_counter()
    records=load_records()
    data=derive_action(records)
    evidence=[r for r in records if
              (r['operation']=='compose' and r['args'][0]=='a01') or
              (r['operation']=='inverse' and r['args']==['a03'])]
    assert len(evidence)==13
    # Complete lawful alternative: C3 × (C2 × C2), with labels fixed by the rows.
    coord={name:(i,k) for i,row in enumerate(data['rows']) for k,name in enumerate(row)}
    labels={v:k for k,v in coord.items()}
    table=[]
    for x in IDS:
        i,k=coord[x]
        row=[]
        for y in IDS:
            j,l=coord[y]
            row.append(labels[i^j,(k+l)%3])
        table.append(row)
    inv=[labels[coord[x][0],(-coord[x][1])%3] for x in IDS]
    preserving={'elements':IDS,'coordinate_meaning':{
                    'row_coordinate':'two binary coordinates, encoded by 0,1,2,3; product is bitwise XOR',
                    'phase_coordinate':'0,1,2; product is addition modulo 3',
                    'identifier_coordinates':{x:list(coord[x]) for x in IDS}},
                'operations':{'compose':{'arity':2,'table':table},'inverse':{'arity':1,'table':inv}}}
    crossing=json.loads((HERE/'reconstructed_A.table.json').read_text())
    checks_p=verify(preserving,evidence)
    checks_q=verify(crossing,evidence)
    membership={x:i for i,row in enumerate(data['rows']) for x in row}
    def inverse_descends(model):
        destinations=[]
        for row in data['rows']:
            destinations.append(sorted({membership[value(model,'inverse',[x])] for x in row}))
        return {'row_result_sets':destinations,'well_defined':all(len(s)==1 for s in destinations)}
    output.mkdir(parents=True,exist_ok=True)
    (output/'resource_evidence.jsonl').write_text(''.join(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n' for r in evidence))
    (output/'resource_continuation_P.json').write_text(json.dumps(preserving,indent=2)+'\n')
    (output/'resource_continuation_Q.json').write_text(json.dumps(crossing,indent=2)+'\n')
    report={'time_utc':datetime.now(timezone.utc).isoformat(),'native_queries':0,
            'cached_full_investigation_records_read':len(records),'retained_reader_evidence_cells':len(evidence),
            'P_checks':checks_p,'Q_checks':checks_q,
            'P_inverse_inquiry':inverse_descends(preserving),'Q_inverse_inquiry':inverse_descends(crossing),
            'extra_query':{'operation':'inverse','args':['a06']},
            'P_prediction':value(preserving,'inverse',['a06']),
            'Q_prediction':value(crossing,'inverse',['a06']),
            'reader_resource_change_is_not_a_fresh_blind_designer_trial':True,
            'wall_seconds':time.perf_counter()-start}
    (output/'resource_control_models_report.json').write_text(json.dumps(report,indent=2)+'\n')
    reduced_sheet(data,output)
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=['working-move','control'])
    parser.add_argument('--output-dir',type=Path,default=HERE)
    args=parser.parse_args()
    if args.phase=='working-move':
        working_move(args.output_dir)
        print(json.dumps({'native_queries':0,'working_move_saved':True}))
    else:
        print(json.dumps(control(args.output_dir),indent=2))


if __name__=='__main__':
    main()
