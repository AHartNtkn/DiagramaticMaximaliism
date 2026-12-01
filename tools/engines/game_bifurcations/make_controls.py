"""Write raw controls. This file never writes the post-freeze holdout."""
import json
from fractions import Fraction as F
from pathlib import Path

BASE = Path(__file__).resolve().parent

def save(name, data):
    (BASE / 'controls').mkdir(exist_ok=True)
    (BASE / 'controls' / (name + '.json')).write_text(json.dumps(data, indent=2) + '\n')

def strings(matrix):
    return [[str(x) for x in row] for row in matrix]

def affine(start, end, lo):
    return [[[str(F(x) - lo * (F(y)-F(x))), str(F(y)-F(x))]
             for x,y in zip(a,b)] for a,b in zip(start,end)]

def main():
    As = [[[3,0],[5,1]], [[4,0],[3,2]], [[4,1],[5,0]], [[1,-1],[-1,1]]]
    Bs = [[[3,5],[0,1]], [[4,3],[0,2]], [[4,5],[1,0]], [[-1,1],[1,-1]]]
    labels = ['Prisoner’s Dilemma','Stag Hunt','Chicken','Matching Pennies']
    segments = [{'lo':str(i),'hi':str(i+1),'A':affine(As[i],As[i+1],i),
                 'B':affine(Bs[i],Bs[i+1],i)} for i in range(3)]
    save('atlas', {'kind':'family','id':'atlas','title':'Four-regime payoff path',
         'players':['p0','p1'],'strategies':[['r0','r1'],['c0','c1']],
         'segments':segments,'anchors':[{'t':str(i),'label':labels[i]} for i in range(4)],
         'samples':['0','1/3','2/3','5/6','1','5/4','3/2','19/12','5/3','11/6','2','13/6','7/3','8/3','3']})
    for i in range(4):
        save('atlas_anchor_'+str(i), {'kind':'normal','id':'atlas_anchor_'+str(i),
             'title':labels[i],'players':['p0','p1'],'strategies':[['r0','r1'],['c0','c1']],
             'A':strings(As[i]),'B':strings(Bs[i])})
    save('domination_drag', {'kind':'family','id':'domination_drag',
         'title':'Mixed domination and equilibrium-segment collapse',
         'players':['p0','p1'],'strategies':[['r0','r1'],['c0','c1','c2']],
         'segments':[{'lo':'-1/2','hi':'1/2',
             'A':[[['0'],['0','1'],['1']],[['1'],['0'],['0']]],
             'B':[[['2'],['0'],['3/4']],[['0'],['2'],['3/4']]]}],
         'samples':['-1/2','-1/4','0','1/100','1/4','1/2']})
    save('irrational_drag', {'kind':'family','id':'irrational_drag',
         'title':'An algebraic bifurcation threshold',
         'players':['p0','p1'],'strategies':[['r0','r1'],['c0','c1','c2']],
         'segments':[{'lo':'7/5','hi':'3/2',
             'A':[[['1'],['-1'],['1']],[['0'],['0'],['0']]],
             'B':[[['0'],['-1','1'],['1','-1/2']],[['0'],['-1'],['0','-1/2']]]}],
         'samples':['7/5','99/70','10/7','3/2']})
    for merged in [False,True]:
        spec={'kind':'tree','id':'information_merged' if merged else 'information_separate',
              'title':'Merged information set' if merged else 'Perfect-information tree',
              'players':['p0','p1'],'root':'n0','nodes':[
                  {'id':'n0','player':0,'info':'i0','edges':[{'action':'r0','to':'n1'},{'action':'r1','to':'n2'}]},
                  {'id':'n1','player':1,'info':'i1','edges':[{'action':'c0','to':'z00'},{'action':'c1','to':'z01'}]},
                  {'id':'n2','player':1,'info':'i1' if merged else 'i2','edges':[{'action':'c0','to':'z10'},{'action':'c1','to':'z11'}]},
                  {'id':'z00','payoffs':['2','0']},{'id':'z01','payoffs':['0','2']},
                  {'id':'z10','payoffs':['1','1']},{'id':'z11','payoffs':['3','0']} ]}
        save(spec['id'],spec)
    payoffs=[]
    for a in range(2):
        for b in range(2):
            for c in range(2):
                payoffs.append([str(a*(F(1,3)-b*c)), str(b*(F(c)-(a+1)*F(1,3))),
                                str(c*((a+1)*F(1,3)-b))])
    save('three_player_obstruction',{'kind':'normal_tensor','id':'three_player_obstruction',
         'players':['p0','p1','p2'],'strategies':[['0','1']]*3,'payoffs':payoffs,
         'profile_order':'lexicographic product of strategy indices'})

if __name__ == '__main__':
    main()
