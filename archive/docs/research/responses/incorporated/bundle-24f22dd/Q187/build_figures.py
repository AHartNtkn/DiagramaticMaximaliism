#!/usr/bin/env python3
"""Build the Q187 reader plates from exact arithmetic and transport data.

The reusable primitives are residue slots, ordered thresholds, native vector
paths, and finite port bijections. This script composes the delivered examples;
the paper handoff, not this gallery compositor, is the general design procedure.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle
import numpy as np
import sympy as sp

from derive_circle import derive as derive_circle, matrix_input
from derive_arithmetic import derive as derive_arithmetic

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.titlesize": 17,
                     "axes.labelsize": 13, "svg.fonttype": "none", "figure.facecolor": "#fbfbf8",
                     "axes.facecolor": "#fbfbf8", "text.color": "#172c3d", "axes.labelcolor": "#172c3d"})
INK = "#172c3d"
BLUE = "#166e9d"
ORANGE = "#b6551b"
GREY = "#c7d1d5"
RED = "#9b3042"
metrics = {}
reader = {}


def arithmetic_case(increments, target, law, name):
    native={"increments":increments,"start":[0]*len(target),"target":target,"coefficients":law}
    result=derive_arithmetic(native)
    for dirname in ["inputs","certificates"]:(ROOT/dirname).mkdir(exist_ok=True)
    (ROOT/"inputs"/(name+".json")).write_text(json.dumps(native,indent=2)+"\n")
    (ROOT/"certificates"/(name+".json")).write_text(json.dumps(result,indent=2)+"\n")
    return result


def save(fig, name, semantic):
    fig.canvas.draw()
    w, h = fig.canvas.get_width_height()
    metrics[name] = {"width_px": w, "height_px": h, **semantic}
    fig.savefig(OUT / (name + ".png"), dpi=100, facecolor=fig.get_facecolor())
    fig.savefig(OUT / (name + ".svg"), facecolor=fig.get_facecolor())
    plt.close(fig)


def arrow(ax, p, q, color=BLUE, label=None, label_offset=(0,0), lw=3):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=18, linewidth=lw, color=color,
                                shrinkA=0, shrinkB=0, zorder=4))
    if label:
        midpoint = ((p[0]+q[0])/2+label_offset[0], (p[1]+q[1])/2+label_offset[1])
        ax.text(*midpoint, label, ha="center", va="center", fontsize=12,
                bbox={"facecolor":"#fbfbf8", "edgecolor":"none", "pad":2}, zorder=5)


def residue_slots(ax, modulus, origin, target, title, expr):
    ax.set_xlim(-0.6, modulus-0.4)
    ax.set_ylim(-1, 1.9)
    ax.axis("off")
    ax.set_title(title, loc="left", pad=18)
    for r in range(modulus):
        ax.add_patch(Circle((r, 0.7), 0.20, facecolor="white", edgecolor=GREY, linewidth=2))
        ax.text(r, 0.7, str(r), ha="center", va="center", fontsize=18)
    ax.text(origin, 1.32, "start", ha="center", color=BLUE, weight="bold")
    ax.plot([origin,origin], [1.10,0.94], color=BLUE, lw=2)
    ax.text(target, -0.02, "target", ha="center", color=RED, weight="bold")
    ax.plot([target,target], [0.19,0.43], color=RED, lw=2)
    ax.text((modulus-1)/2, -0.68, expr, ha="center", fontsize=13)


def vector_panel(ax, steps, target, labels, title):
    pts=[(sp.Rational(0),sp.Rational(0))]
    for dx,dy in steps:
        pts.append((pts[-1][0]+dx,pts[-1][1]+dy))
    coordinates=np.array([[float(x),float(y)] for x,y in pts])
    ax.axhline(0,color=GREY,lw=1)
    ax.axvline(0,color=GREY,lw=1)
    ax.grid(True,color="#e6ebed",linewidth=0.8)
    for i,(p,q) in enumerate(zip(coordinates,coordinates[1:])):
        off=(0.02,0.13) if i==0 else (0.12,0.05)
        arrow(ax,p,q,BLUE if i==0 else ORANGE,labels[i],off)
    ax.scatter(coordinates[:,0],coordinates[:,1],s=46,color=INK,zorder=6)
    ax.text(-.03,.10,"start",color=BLUE,ha="right",fontsize=12)
    ax.text(float(target[0])+.03,float(target[1])+.06,"target",color=RED,fontsize=12)
    ax.set_xlabel("x")
    ax.set_ylabel("y",rotation=0,labelpad=10)
    ax.set_title(title,loc="left",pad=18)
    ax.set_aspect("equal",adjustable="box")
    return pts


def figure_integer_rational():
    increments=[[-2,1,1],[1,-2,1],[1,1,-2]];target=[1,-1,0]
    native_integer=arithmetic_case(increments,target,"Z","probe_integer")
    native_rational=arithmetic_case(increments,target,"Q","probe_rational")
    obstruction=native_integer["certificate"]["obstruction"]
    modulus=obstruction["modulus"]
    # A uniform display simplification: balanced residue coefficients, then
    # choose the sign with positive first nonzero coefficient. It changes
    # neither the zero class nor its native proof.
    functional=[x%modulus if 2*(x%modulus)<=modulus else x%modulus-modulus for x in obstruction["functional"]]
    if next((x for x in functional if x),1)<0:functional=[-x for x in functional]
    slot=sum(x*y for x,y in zip(functional,target))%modulus
    changes=[sum(x*y for x,y in zip(functional,a)) for a in increments]
    assert functional==[1,-1,0] and all(c%modulus==0 for c in changes)
    coeff=[sp.Rational(c) for c in native_rational["certificate"]["witness"]]
    steps=[(c*a[0],c*a[1]) for c,a in zip(coeff,increments) if c]
    fig=plt.figure(figsize=(14,7.6),dpi=100)
    fig.suptitle("Read the arithmetic before following the moves",x=.05,ha="left",fontsize=22,weight="bold",y=.97)
    fig.text(.05,.90,"Moves: (−2,1,1), (1,−2,1), (1,1,−2), with either sign. Start (0,0,0); target (1,−1,0).",fontsize=14)
    ax=fig.add_axes([.055,.38,.40,.43])
    residue_slots(ax,modulus,0,slot,"Integer coefficients", "position = (x − y) mod 3")
    fig.text(.055,.29,"Exact changes of x − y:  "+", ".join(map(str,changes))+".",fontsize=14)
    fig.text(.055,.245,"Every legal move fixes the displayed position.",fontsize=14)
    fig.text(.055,.20,"The other test is x + y + z = 0; both marks pass it.",fontsize=13)
    bx=fig.add_axes([.57,.30,.37,.48])
    pts=vector_panel(bx,steps,(1,-1),
                     ["−m₁/3", "m₂/3"],"Rational intermediate states")
    bx.set_xlim(-.22,1.28); bx.set_ylim(-1.24,.25)
    bx.set_xticks([0,2/3,1], ["0","2/3","1"])
    bx.set_yticks([-1,-1/3,0],["−1","−1/3","0"])
    fig.text(.57,.20,"This plane uses z = −x − y; thirds are legal here.",fontsize=13)
    fig.text(.05,.10,"READ: In the left panel, can a legal sequence change slots? In the right panel, follow the two exact steps.",fontsize=14,weight="bold")
    fig.text(.05,.055,"If every intermediate state must stay integral, a rational multiple of one listed move must have an integer multiplier.",fontsize=12)
    reader["integer_probe"]={"kind":"invariant_slots","start_slot":0,"target_slot":slot,"move_slot_changes":[c%modulus for c in changes],"free_tests":[0],"functional":functional,"modulus":modulus}
    reader["rational_probe"]={"kind":"vector_path","points":[[str(x),str(y)] for x,y in pts],"target":["1","-1"],"step_labels":["-m1/3","m2/3"]}
    save(fig,"01-arithmetic",{"residue_ports":3,"vector_steps":2,"minimum_port_separation_px":150,"minimum_resolved_coordinate_gap_px":50})


def vector_glyph(ax, x,y,sign,color=INK):
    ax.add_patch(Circle((x,y),.115,facecolor="white",edgecolor=GREY,lw=1.2,zorder=6))
    glyph=FancyArrowPatch((x-.07*sign,y),(x+.07*sign,y),arrowstyle="-|>",mutation_scale=10,linewidth=1.5,color=color,zorder=12)
    ax.add_patch(glyph)


def transport_panel(ax, perm, title, branch_text):
    ax.set_xlim(-.2,6.7);ax.set_ylim(-.95,2.0);ax.axis("off")
    ax.set_title(title,loc="left",pad=16)
    ys=[1.0,0.0]
    for i in range(2):
        y=ys[i];c=BLUE if i==0 else ORANGE
        ax.plot([.25,3.5],[y,y],color=c,lw=3,zorder=2)
        arrow(ax,(1.55,y),(2.05,y),c,lw=3)
        vector_glyph(ax,.15,y,1 if i==0 else -1)
        vector_glyph(ax,3.58,y,1 if perm[i]==0 else -1)
        ax.text(.15,y-.32,"+e₁" if i==0 else "−e₁",ha="center",fontsize=12)
        ax.text(3.58,y-.32,"+e₁" if perm[i]==0 else "−e₁",ha="center",fontsize=12)
    # Output ports are a second printed reference to the same marked setting.
    for i,y in enumerate(ys):
        vector_glyph(ax,6.05,y,1 if i==0 else -1)
        ax.text(6.05,y-.32,"+e₁" if i==0 else "−e₁",ha="center",fontsize=12)
    # One overpass gap gives a visible nonjunction when the permutation swaps.
    for i,j in enumerate(perm):
        p=(3.77,ys[i]);q=(5.86,ys[j])
        if i==1 and perm==[1,0]:
            ax.plot([p[0],q[0]],[p[1],q[1]],color="#fbfbf8",lw=10,zorder=9)
        ax.plot([p[0],q[0]],[p[1],q[1]],color=BLUE if i==0 else ORANGE,lw=3,zorder=8+2*i)
    ax.text(.15,1.60,"start",ha="center",fontsize=12)
    ax.text(3.58,1.60,"after one circuit",ha="center",fontsize=12)
    ax.text(6.05,1.60,"same setting",ha="center",fontsize=12)
    ax.text(2.9,-.85,branch_text,ha="center",fontsize=13)


def figure_transport():
    native_first=matrix_input([[1,1,0]],[[1,0,1]])
    native_second=matrix_input([[1,2,0],[-1,0,2]],[[2,1,1]])
    first=derive_circle(native_first)
    second=derive_circle(native_second)
    (ROOT/"inputs").mkdir(exist_ok=True)
    (ROOT/"inputs"/"circle_first.json").write_text(json.dumps(native_first,indent=2)+"\n")
    (ROOT/"inputs"/"circle_second.json").write_text(json.dumps(native_second,indent=2)+"\n")
    fig=plt.figure(figsize=(14,7.6),dpi=100)
    fig.suptitle("Keep the sign while the setting makes one circuit",x=.05,ha="left",fontsize=22,weight="bold",y=.97)
    fig.text(.05,.90,"At each setting choose a real unit +1 eigenvector. A lane denotes one continuous choice on the cut interval.",fontsize=14)
    ax=fig.add_axes([.05,.28,.43,.48]);bx=fig.add_axes([.54,.28,.43,.48])
    transport_panel(ax,first["endpoint_permutation"],"Matrix entries (x, y)","branches: ±(cos(θ/2), sin(θ/2))")
    transport_panel(bx,second["endpoint_permutation"],"Matrix entries (x² − y², 2xy)","branches: ±(cos θ, sin θ)")
    fig.text(.05,.20,"READ: Choose either starting port. Follow one circuit and the endpoint pairing. Does it return to the same row?",fontsize=14,weight="bold")
    fig.text(.05,.135,"The pairing identifies equal signed vectors at the same setting. A bridge crossing is not a junction.",fontsize=13)
    fig.text(.05,.075,"Exact warrant: the eigenvector equations give (u² − v², 2uv) = the displayed matrix entries; a continuous sign cannot switch on an interval.",fontsize=12)
    reader["circle_first"]={"kind":"transport","paths":[[i,j] for i,j in enumerate(first["endpoint_permutation"])],"root_ports":[0,1]}
    reader["circle_second"]={"kind":"transport","paths":[[i,j] for i,j in enumerate(second["endpoint_permutation"])],"root_ports":[0,1]}
    (ROOT/"certificates").mkdir(exist_ok=True)
    for name,c in [("circle_first",first),("circle_second",second)]:
        (ROOT/"certificates"/(name+".json")).write_text(json.dumps(c,indent=2)+"\n")
    save(fig,"02-continuation",{"native_choice_ports_per_family":2,"transport_paths_per_family":2,"nonjunction_crossings":1,"minimum_port_separation_px":110})


def threshold_data(increments):
    import heapq
    m=min(increments);w=[None]*m;pred=[None]*m;w[0]=0;queue=[(0,0)]
    while queue:
        cost,r=heapq.heappop(queue)
        if w[r]!=cost:continue
        for a in increments:
            s=(r+a)%m;new=cost+a
            if w[s] is None or new<w[s]:
                w[s]=new;pred[s]=(r,a);heapq.heappush(queue,(new,s))
    words=[]
    for r,wr in enumerate(w):
        if wr is None:words.append(None);continue
        seq=[];s=r
        while s:
            old,a=pred[s];seq.append(a);s=old
        words.append(list(reversed(seq)))
    return m,w,words


def figure_threshold():
    inc=[6,9,20];m,w,words=threshold_data(inc);targets=[43,44]
    for t in targets:
        cert=arithmetic_case([[a] for a in inc],[t],"N","packets"+str(t))
        assert cert["certificate"]["thresholds"]==w
    fig=plt.figure(figsize=(14,9),dpi=100)
    fig.suptitle("Whole packets of 6, 9 and 20",x=.05,ha="left",fontsize=22,weight="bold",y=.97)
    fig.text(.05,.914,"Place each requested total in its residue lane. Compare it with the first filled mark in that lane.",fontsize=14)
    ax=fig.add_axes([.075,.22,.58,.63])
    ax.set_xlim(-.55,m-.45);ax.set_ylim(-3,57)
    for r,wr in enumerate(w):
        all_n=list(range(r,56,m))
        ax.scatter([r]*len(all_n),all_n,color="#dce3e7",s=25,zorder=1)
        if wr is not None:
            vals=list(range(wr,56,m))
            ax.plot([r,r],[wr,55],color=BLUE,lw=2,zorder=2)
            ax.scatter([r]*len(vals),vals,color=BLUE,s=45,zorder=3)
            arrow(ax,(r,53),(r,56),BLUE,lw=2)
            ax.text(r+.12,wr+1.0,str(wr),color=BLUE,fontsize=12,weight="bold")
    for t in targets:
        r=t%m
        ax.scatter([r],[t],marker="D",s=115,facecolors="#fbfbf8",edgecolors=RED,linewidths=2,zorder=6)
        ax.text(r-.13,t-2.5,str(t),color=RED,fontsize=15,weight="bold",ha="right")
    ax.set_xticks(range(m),[f"r = {r}" for r in range(m)])
    ax.set_yticks(range(0,56,10))
    ax.set_xlabel("lane identity = total modulo 6")
    ax.set_ylabel("total")
    ax.grid(axis="y",color="#e1e6e8",lw=.8)
    ax.spines[["top","right"]].set_visible(False)
    fig.text(.70,.82,"First attained level",fontsize=16,weight="bold")
    for r,(wr,word) in enumerate(zip(w,words)):
        expression=" + ".join(map(str,word)) if word else "0"
        fig.text(.70,.765-r*.048,f"r={r}:  {wr} = {expression}",fontsize=13)
    fig.text(.70,.43,"Each filled ray adds legal copies of 6.",fontsize=12)
    fig.text(.70,.385,"Minimality check",fontsize=15,weight="bold")
    fig.text(.70,.345,"Every local slack below is nonnegative:",fontsize=11)
    table_ax=fig.add_axes([.70,.12,.26,.20]);table_ax.axis("off")
    slacks=[[w[r]+a-w[(r+a)%m] for a in inc] for r in range(m)]
    tbl=table_ax.table(cellText=[[r]+row for r,row in enumerate(slacks)],colLabels=["r","+6","+9","+20"],loc="center",cellLoc="center")
    tbl.auto_set_font_size(False);tbl.set_fontsize(11);tbl.scale(1,1.2)
    for (row,col),cell in tbl.get_celld().items():
        cell.set_edgecolor("#d6dfe4");cell.set_facecolor("#f0f4f5" if row==0 else "#fbfbf8")
    fig.text(.05,.105,"READ: Are 43 and 44 on the allowed part of their lanes? For a permitted total, recover the printed first path, then add 6s.",fontsize=13,weight="bold")
    fig.text(.05,.055,"Slack at (r,+a) is w[r] + a − w[(r+a) mod 6]. With w[0]=0, these inequalities certify that no legal sum lies below its lane threshold.",fontsize=11)
    reader["packets"]={"kind":"threshold","modulus":m,"lanes":[{"r":r,"first_height":wr,"first_word":word} for r,(wr,word) in enumerate(zip(w,words))],
                       "targets":[{"label":str(t),"lane":t%m,"height":t} for t in targets],"increments":inc,"slacks":slacks}
    save(fig,"03-thresholds",{"residue_lanes":6,"thresholds":6,"targets":2,"audit_inequalities":18,"minimum_vertical_tick_spacing_px":50})


def figure_law_choice():
    inc=[[2,1],[1,2]];target=[1,0]
    integer=arithmetic_case(inc,target,"Z","same_matrix_Z")
    positive=arithmetic_case(inc,target,"Q_nonnegative","same_matrix_positive")
    rational=arithmetic_case(inc,target,"Q","same_matrix_Q")
    obstruction=integer["certificate"]["obstruction"]
    dual=[sp.Rational(c) for c in positive["certificate"]["dual"]]
    assert dual==list(map(sp.Rational,obstruction["functional"]))
    positions=[sum(x*y for x,y in zip(dual,a)) for a in inc]
    target_position=sum(x*y for x,y in zip(dual,target))
    coeff=list(map(sp.Rational,rational["certificate"]["witness"]))
    steps=[tuple(c*x for x in a) for c,a in zip(coeff,inc)]
    fig=plt.figure(figsize=(14,7.5),dpi=100)
    fig.suptitle("One equation; three coefficient laws",x=.05,ha="left",fontsize=22,weight="bold",y=.97)
    fig.text(.05,.90,"Moves a=(2,1), b=(1,2); target t=(1,0). The derived functional ℓ(x,y)=−x+2y gives ℓ(a)=0, ℓ(b)=3, ℓ(t)=−1.",fontsize=13)
    ax=fig.add_axes([.045,.35,.27,.43]);residue_slots(ax,3,0,2,"Integer coefficients", "slot = ℓ mod 3")
    bx=fig.add_axes([.38,.35,.24,.43]);bx.axis("off");bx.set_xlim(-1.8,3.8);bx.set_ylim(-1,2)
    bx.set_title("Nonnegative rationals",loc="left",pad=18)
    bx.axhline(.65,color=GREY,lw=2,xmin=.05,xmax=.97)
    for x,label,color in [(-1,"target",RED),(0,"a",BLUE),(3,"b",BLUE)]:
        bx.plot(x,.65,"o",color=color,ms=10)
        bx.text(x,1.05,label,ha="center",color=color,weight="bold")
        bx.text(x,.22,str(x),ha="center")
    bx.plot([0,0],[-.10,1.45],color=INK,lw=1,ls="--")
    bx.text(1,-.68,"position = ordered value of ℓ",ha="center",fontsize=12)
    cx=fig.add_axes([.72,.34,.25,.43]);
    pts=vector_panel(cx,steps,(1,0),
                     ["(2/3)a","−(1/3)b"],"Unrestricted rationals")
    cx.set_xlim(-.2,1.7);cx.set_ylim(-.35,1.02)
    cx.set_xticks([0,1]);cx.set_yticks([0,2/3],["0","2/3"])
    fig.text(.05,.20,"READ: Left—can legal additions change the slot? Middle—can nonnegative sums pass the zero boundary?",fontsize=13,weight="bold")
    fig.text(.05,.14,"Right—follow the signed steps. The same scalar ℓ denotes residue in one panel and ordinary order in another.",fontsize=13,weight="bold")
    fig.text(.05,.07,"No graphical interpretation was supplied with the move equation. The domain of the coefficients decides which laws that interpretation must preserve.",fontsize=12)
    reader["same_matrix_integer"]={"kind":"invariant_slots","start_slot":0,"target_slot":2,"move_slot_changes":[0,0],"free_tests":[]}
    reader["same_matrix_positive"]={"kind":"ordered_separator","move_positions":list(map(int,positions)),"target_position":int(target_position),"boundary":0}
    reader["same_matrix_rational"]={"kind":"vector_path","points":[[str(x),str(y)] for x,y in pts],"target":["1","0"],"step_labels":["2a/3","-b/3"]}
    save(fig,"04-law-choice",{"integer_residue_ports":3,"ordered_values":3,"vector_steps":2,"minimum_distinct_semantic_port_separation_px":50})


def reader_html():
    introductions=[
        ("01-arithmetic","1. Legal moves and the arithmetic", "Use the left slots only for integer coefficients. For the right panel, rational intermediate states are legal. Check the universal move changes before deciding what the positions imply."),
        ("02-continuation","2. A signed choice over a closed circuit", "The two rows distinguish signed vectors. Follow one row through its endpoint matching. A continuous choice over the circle must return to the same signed vector after one circuit. Do this for each family before opening the answers."),
        ("03-thresholds","3. A different native brief", "Packets have sizes 6, 9 and 20; only whole nonnegative numbers of packets are legal. Test totals 43 and 44. The threshold attainments and local slack table are evidence, not extra move permissions."),
        ("04-law-choice","4. Which spatial meaning survives a changed law?", "The moves and target are identical in all three panels. Only the coefficient domain changes. Use the stated law in each panel, and identify why keeping either of the other interpretations would be unsound."),
    ]
    answers={
        "01-arithmetic":"With integer coefficients the target is in residue 2 while the start is in residue 0, which every move preserves. With rational intermediate states, the displayed two steps reach the target: −m₁/3 + m₂/3. If intermediate states must remain integral, a rational multiple of a single listed move has an integer scalar, so that variant has the integer answer.",
        "02-continuation":"The first return map exchanges both signed choices, so neither can define a continuous signed vector on the setting circle. The second return map fixes both choices; (x,y) itself is a continuous unit +1 eigenvector for the squared family. Exact branch formulas justify the unshown settings.",
        "03-thresholds":"43 is in residue 1 below the first attainable value 49. It is not a legal total. 44 is in residue 2 above 20; 44=20+4·6. The local inequalities and predecessor sums certify these thresholds for every legal sequence.",
        "04-law-choice":"Integer coefficients fail the modulo-three test. Nonnegative rational coefficients fail the order test because every permitted contribution has nonnegative ℓ and the target has ℓ=−1. Unrestricted rationals reach the target with (2/3)a−(1/3)b.",
    }
    sections=[]
    for name,title,intro in introductions:
        svg=(OUT/(name+".svg")).read_text();svg=svg[svg.index("<svg"):]
        sections.append(f"<section><h2>{html.escape(title)}</h2><p>{html.escape(intro)}</p>{svg}<details><summary>Reveal the native answer and check</summary><p>{html.escape(answers[name])}</p></details></section>")
    cold_svg=(ROOT/"cold-audit.svg").read_text()
    cold_svg=cold_svg[cold_svg.index("<svg"):]
    sections.append("<section><h2>5. Independent application after the handoff was frozen</h2>"
        "<p>The new native increments are 12, 20 and 34. Test totals 62, 86 and 63, first with whole nonnegative coefficients, then with signed integers and nonnegative rationals. "
        "The lower panel preserves numerical order; equal vertical gaps do not mean equal differences. A stem adds no real-valued choices. "
        "Read the displayed thresholds and the absent residue lanes before opening the answers. The complete local certificate is in cold-audit.md.</p>"
        +cold_svg+"<details><summary>Reveal the native answers and check</summary>"
        "<p>With whole nonnegative coefficients, 62 is below its residue-2 threshold 74; 86=20+20+34+12 is attainable; and 63 has an absent odd residue. "
        "With signed integers, the exact condition is divisibility by 2: 62=−12+20+20+34 and 86 is also attainable, while 63 is not. "
        "With nonnegative rational coefficients, all three positive totals are attainable as a nonnegative rational multiple of 12. "
        "The fresh agent received the frozen handoff, selected this case, and derived the drawing without the worked probe answers.</p></details></section>")
    document="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Q187 — Reader plates</title>
<style>body{max-width:1450px;margin:2.5rem auto;padding:0 1.2rem;background:#fbfbf8;color:#172c3d;font:18px/1.55 system-ui,sans-serif}h1{font-size:2rem}h2{font-size:1.4rem}section{border-top:1px solid #cad5dc;padding:2rem 0}svg{width:100%;height:auto}details{padding:1rem;background:#eaf0f3;margin:1rem 0}summary{cursor:pointer;font-weight:650}a{color:#166e9d}.note{max-width:1050px}@media print{details{display:none}section{break-before:page}body{font-size:12pt}}</style>
<h1>Q187 — Read the figures before the answers</h1><p class="note">Each plate exposes the relation needed for a native inference. Read the instructions, make the inference, and then open its answer. The exact source-to-mark derivations, scope theorem, limits, costs and reproducible code accompany this reader packet.</p>
<p class="note">This is a mathematical reading protocol. No claim of measured human comprehension or speed is made. Drawings use exact labels and positive separation; an approximately printed equality is not an exact-number oracle.</p>"""+"\n".join(sections)+"<footer><p>Complete proofs: Q187-resolution.md. Independent application: cold-audit.md. Reproduce these plates: python3 build_figures.py.</p></footer></html>"
    (ROOT/"Q187-reader.html").write_text(document)


def main():
    figure_integer_rational();figure_transport();figure_threshold();figure_law_choice()
    (OUT/"metrics.json").write_text(json.dumps(metrics,indent=2)+"\n")
    (ROOT/"reader-data.json").write_text(json.dumps(reader,indent=2)+"\n")
    reader_html()
    print(json.dumps({"figures":list(metrics),"reader":"Q187-reader.html"},indent=2))


if __name__=="__main__":main()
