#!/usr/bin/env python3
"""Presentation-only rasterization of the visible SVG's exact scene geometry."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from textwrap import wrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from matplotlib.lines import Line2D
from geometry import rational
from visual import parse_svg, PALETTE


def rasterize(source, destination, title="", caption="", source_only=False):
    scene=parse_svg(Path(source),reader=True if source_only else None)
    owners=list(dict.fromkeys(m["owner"] for m in scene["marks"]))
    colors={owner:PALETTE[i%len(PALETTE)] for i,owner in enumerate(owners)}
    fig,ax=plt.subplots(figsize=(10,7),dpi=180)
    extents=[]
    def pair(xs):return tuple(float(rational(x)) for x in xs)
    for mark in scene["marks"]:
        color=colors[mark["owner"]]
        stroke_width=3+2*(len(owners)-owners.index(mark["owner"])-1)
        for piece in mark["pieces"]:
            kind=piece["kind"]
            if kind=="point":
                x,y=pair(piece["at"]);extents.append((x,y))
                ax.plot(x,y,"o",color=color,ms=8,alpha=.75,zorder=4)
            elif kind=="segment":
                a,b=pair(piece["from"]),pair(piece["to"]);extents.extend((a,b))
                ax.plot([a[0],b[0]],[a[1],b[1]],color=color,lw=stroke_width,alpha=.85,solid_capstyle="butt",zorder=3)
            elif kind=="rect":
                x0,y0,x1,y1=map(lambda x:float(rational(x)),piece["bounds"])
                extents.extend(((x0,y0),(x1,y1)))
                ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,edgecolor=color,facecolor=color,alpha=.16,lw=2))
                ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,edgecolor=color,facecolor="none",lw=2))
            else:
                vs=[pair(v) for v in piece["vertices"]];extents.extend(vs)
                ax.add_patch(Polygon(vs,closed=True,edgecolor=color,facecolor=color,alpha=.16,lw=2))
                ax.add_patch(Polygon(vs,closed=True,edgecolor=color,facecolor="none",lw=2))
    for witness in scene.get("witness_points",[]):
        x,y=pair(witness["at"]);extents.append((x,y))
        ax.plot(x,y,"o",color="#111827",ms=3,zorder=6)
        ax.annotate(witness.get("label",witness["id"]),(x,y),xytext=(7,8),textcoords="offset points",fontsize=9,
                    bbox={"facecolor":"white","alpha":.85,"edgecolor":"none","pad":1},zorder=7)
    if extents:
        xs,ys=zip(*extents)
        if max(ys)==min(ys):fig.set_size_inches(10,3.5)
        span=max(max(xs)-min(xs),max(ys)-min(ys),1)
        ax.set_xlim(min(xs)-.15*span,max(xs)+.25*span)
        ax.set_ylim(min(ys)-.15*span,max(ys)+.2*span)
    ax.set_aspect("equal",adjustable="box")
    ax.axhline(0,color="#CBD5E1",lw=.6,zorder=0);ax.axvline(0,color="#CBD5E1",lw=.6,zorder=0)
    ax.grid(color="#E2E8F0",lw=.5,zorder=0)
    ax.spines[["top","right"]].set_visible(False)
    ax.set_xlabel("x");ax.set_ylabel("y",rotation=0,labelpad=12)
    ax.legend(handles=[Line2D([0],[0],color=colors[o],lw=3,label=o) for o in owners],
              loc="upper center",bbox_to_anchor=(.5,1.12),ncol=max(1,len(owners)),frameon=False)
    if title:fig.suptitle("\n".join(wrap(title,85)),fontsize=14,y=.98)
    footer=caption or ("" if source_only else "Reader: "+json.dumps(scene["reader"],separators=(",",":")))
    if footer:fig.text(.06,.025,"\n".join(wrap(footer,115)),fontsize=9,va="bottom")
    fig.subplots_adjust(left=.10,right=.94,top=.83,bottom=.18)
    fig.savefig(destination,bbox_inches="tight",facecolor="white")
    plt.close(fig)
    return {"source_svg":str(source),"png":str(destination),"owners":owners,"role":"Presentation; SVG remains exact authority"}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("svg",type=Path);parser.add_argument("png",type=Path)
    parser.add_argument("--title",default="");parser.add_argument("--caption",default="")
    parser.add_argument("--source-only",action="store_true")
    args=parser.parse_args()
    print(json.dumps(rasterize(args.svg,args.png,args.title,args.caption,args.source_only),indent=2))
