#!/usr/bin/env python3
"""Generate false claims without changing their bound input declarations."""
import copy
from fractions import Fraction


def make_forgeries(records):
    out=[];seen=set()
    def add(name,s,c,path,value):
        if name in seen:return
        forged=copy.deepcopy(c);node=forged
        for key in path[:-1]:node=node[key]
        node[path[-1]]=value
        out.append({'name':name,'spec':s,'certificate':forged});seen.add(name)
    for s,c in records:
        a=c['analysis'];prefix=['analysis']
        add('source_digest',s,c,['input_sha256'],'0'*64)
        add('extra_claim',s,c,['trusted_without_checking'],True)
        add('invented_pareto_bridge',s,c,prefix+['pareto'],a['pareto']+['not_a_declared_bridge'])
        if not a['affine']['faithful']:add('hidden_affine_collapse',s,c,prefix+['affine','faithful'],True)
        if not all(a['pushout']['order_reflection']):add('hidden_order_change',s,c,prefix+['pushout','order_reflection'],[True,True])
        atlas=a['atlas']
        if atlas:
            if atlas['admissible'] and not atlas['flat']:add('global_chart_on_holonomy',s,c,prefix+['atlas','global_affine'],True)
            if not atlas['face_valid']:add('invalid_cocycle_accepted',s,c,prefix+['atlas','face_valid'],True)
            if atlas['admissible'] and atlas['minimum_block_count'] and atlas['minimum_block_count']>1:add('false_minimum_atlas',s,c,prefix+['atlas','minimum_block_count'],1)
            if atlas['admissible'] and atlas['block_bridges']:
                value=str(Fraction(atlas['block_bridges'][0]['matrix'][0][0])+1)
                add('forged_block_transition',s,c,prefix+['atlas','block_bridges',0,'matrix',0,0],value)
        for i,b in enumerate(a['candidates']):
            p=prefix+['candidates',i]
            add('boolean_integer_confusion',s,c,p+['admitted'],int(b['admitted']))
            m=b['metrics']
            if m is not None:
                if m['delta2']=='0':add('hidden_seam_collision',s,c,p+['metrics','delta2'],'1')
                if m['mu']!='1':add('inflated_normalized_margin',s,c,p+['metrics','mu'],'1')
            if b['gain'] is not None and b['gain']['ratio'] is not None:
                add('uncertified_gain_inflation',s,c,p+['gain','ratio'],str(Fraction(b['gain']['ratio'])+1))
            if b['continuous'] is not None and not b['continuous']['faithful']:
                add('hidden_continuous_collision',s,c,p+['continuous','faithful'],True)
            if b['reader'] is not None and b['reader']['depth']==2:
                add('false_reader_depth',s,c,p+['reader','depth'],1)
            for j,row in enumerate(b['ledger']):
                if row['tier']!='A':add('promoted_absorption_tier',s,c,p+['ledger',j,'tier'],'A')
        for i,cp in enumerate(a['couplings']):
            p=prefix+['couplings',i]
            if not cp['laws']['PutPut']:add('broken_putput_certified',s,c,p+['laws','PutPut'],True)
            for row,values in enumerate(cp['lens']['put']):
                for col,value in enumerate(values):
                    if value is None:add('invented_unliftable_edit',s,c,p+['lens','put',row,col],0)
    required={'global_chart_on_holonomy','hidden_seam_collision','broken_putput_certified','uncertified_gain_inflation',
              'hidden_continuous_collision','hidden_order_change','hidden_affine_collapse','forged_block_transition'}
    if not required<=seen:raise ValueError('missing negative controls for forgery suite: '+str(sorted(required-seen)))
    return out
