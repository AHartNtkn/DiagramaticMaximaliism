#!/usr/bin/env python3
"""Construct the declared pre-freeze worlds, using rational arithmetic only."""
from fractions import Fraction as F
from pathlib import Path
import argparse
import json


def strings(a):
    if isinstance(a,F):
        return str(a)
    if isinstance(a,list):
        return [strings(v) for v in a]
    if isinstance(a,dict):
        return {k:strings(v) for k,v in a.items()}
    return a


def walk(depth):
    nodes = [dict(id="r",parent=None,prob="1",value="0")]
    layer = [("r",0)]
    for _ in range(depth):
        following = []
        for name,value in layer:
            for bit,step in (("0",-1),("1",1)):
                nodes.append(dict(id=name+bit,parent=name,prob="1/2",value=str(value+step)))
                following.append((name+bit,value+step))
        layer = following
    return nodes


def survival_tree(r,a,horizon):
    nodes = [dict(id="alive_0",parent=None,prob="1",value=str(a))]
    for n in range(1,horizon+1):
        nodes.extend([
            dict(id=f"alive_{n}",parent=f"alive_{n-1}",prob=str(r),value=str(a/r**n)),
            dict(id=f"dead_{n}",parent=f"alive_{n-1}",prob=str(1-r),value="0")])
    return nodes


def demo():
    chain = [[[F(1,2)*(F(3,4) if z==x else F(1,4))*(F(4,5) if y==z else F(1,5))
               for z in range(2)] for y in range(2)] for x in range(2)]
    chances = [[F(1,10),F(4,5)],[F(4,5),F(9,10)]]
    collider = [[[(1-chances[x][y])/4,chances[x][y]/4] for y in range(2)] for x in range(2)]
    counts = [[[18,9],[72,1]],[[1,72],[9,18]]]
    simpson = [[[F(n,200) for n in row] for row in layer] for layer in counts]
    x,y = [F(0),F(1),F(3)],[F(0),F(2),F(4)]
    mu,nu = [F(1,4),F(1,2),F(1,4)],[F(1,3)]*3
    systems = [
        dict(id="chain",kind="table",title="Chain: X → Z → Y",joint=chain,dag=[["X","Z"],["Z","Y"]]),
        dict(id="collider",kind="table",title="Collider: X → Z ← Y",joint=collider,dag=[["X","Z"],["Y","Z"]]),
        dict(id="simpson",kind="table",title="Simpson reversal",joint=simpson),
        dict(id="quadratic",kind="transport",title="Quadratic cost · strict Monge",x=x,y=y,mu=mu,nu=nu,
             cost=[[(a-b)**2 for b in y] for a in x],candidate=[[a*b for b in nu] for a in mu]),
        dict(id="crossing",kind="transport",title="Non-Monge cost · crossing required",x=["0","1"],y=["0","1"],
             mu=["1/2"]*2,nu=["1/2"]*2,cost=[["2","0"],["0","2"]],candidate=[["1/2","0"],["0","1/2"]]),
        dict(id="weak-tie",kind="transport",title="Weak Monge · crossing can tie",x=["0","1"],y=["2","3"],
             mu=["1/2"]*2,nu=["1/2"]*2,cost=[["2","3"],["1","2"]],candidate=[["0","1/2"],["1/2","0"]]),
        dict(id="reversible",kind="markov",title="Reversible · detailed balance",
             transition=[["3/4","1/6","1/12"],["1/4","5/8","1/8"],["1/4","1/4","1/2"]],
             stationary=["1/2","1/3","1/6"]),
        dict(id="cyclic",kind="markov",title="Directed cycle · stationary flux",
             transition=[["0","1","0"],["0","0","1"],["1","0","0"]],stationary=["1/3"]*3),
        dict(id="fair-walk",kind="martingale",title="Fair random walk · bounded cuts",nodes=walk(4)),
        dict(id="doubling",kind="martingale",title="Doubling survival · escaping first moment",
             nodes=survival_tree(F(1,2),F(1),8),tail=dict(survival="1/2",initial="1",horizon=8))]
    return strings(dict(schema="q78-input-v1",systems=systems))


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",nargs="?",default="demo-input.json")
    args=p.parse_args()
    Path(args.output).write_text(json.dumps(demo(),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(dict(ok=True,systems=10)))
