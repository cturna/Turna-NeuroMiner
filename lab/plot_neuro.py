"""Render actual deterministic NeuroLab software output (synthetic graph)."""
import argparse
import json
import math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

def plot(trace, out):
    d=json.loads(trace.read_text())
    assert d['kind']=='synthetic'
    nodes=d['nodes'];edges=d['edges'];samples=d['samples'];summary=d['summary']
    n=len(nodes);xy=[(math.cos(i*2.39996323)*math.sqrt((i+.5)/n), math.sin(i*2.39996323)*math.sqrt((i+.5)/n)) for i in range(n)]
    bg="#0b1018"; panel="#151d2a"; muted="#adbece"; fg="#ecf1f8"; lime="#b6ee58"; violet="#ac93fa"
    fig,ax=plt.subplots(2,2,figsize=(12,7.8),facecolor=bg,gridspec_kw={"height_ratios":[1.25,1]})
    for a in ax.flat:
        a.set_facecolor(panel);a.tick_params(colors=muted,labelsize=9)
        for sp in a.spines.values():sp.set_color("#344556")
    a=ax[0,0];active=set(samples[-1]['active']);line=[(xy[e['a']],xy[e['b']]) for e in edges]
    a.add_collection(LineCollection(line,colors=["#b6ee5865" if e["a"] in active else ("#e0869255" if e["sign"]<0 else "#425c7866") for e in edges],linewidths=.65))
    a.scatter([p[0] for p in xy],[p[1] for p in xy],c=[lime if i in active else violet if i<8 else "#68849b" for i in range(n)],s=[30 if i in active else 18 for i in range(n)],zorder=3)
    a.set_xlim(-1.1,1.1);a.set_ylim(-1.1,1.1);a.set_aspect("equal");a.set_xticks([]);a.set_yticks([])
    a.set_title("Schematic neural topology · 96 nodes / 480 edges",color=fg,loc="left",weight="bold",fontsize=11)
    a.set_xlabel("Lime = spiking   Violet = input nodes   Layout is not anatomy",color=muted,fontsize=8)
    a=ax[0,1];last=samples[-200:];x=[];y=[]
    for p in last:
        for i in p["active"]:x.append(p["step"]);y.append(i)
    a.scatter(x,y,s=3.0,color=lime,marker="|",alpha=.85);a.set_xlim(801,1001);a.set_ylim(-2,n+1);a.invert_yaxis()
    a.set_title("Spike raster · last 200 simulated steps",color=fg,loc="left",weight="bold",fontsize=11)
    a.set_xlabel("Simulated time (ms)",color=muted);a.set_ylabel("Neuron index",color=muted);a.grid(alpha=.18)
    a=ax[1,0];a.plot([p["step"] for p in last],[p["voltage"] for p in last],color=violet,lw=1.6);a.scatter([p["step"] for p in last if p["spike"]],[1]*sum(p["spike"] for p in last),s=14,color=lime,zorder=3,label="Spike")
    a.axhline(1,color=muted,lw=1,ls="--",alpha=.65);a.set_ylim(-.12,1.15);a.set_title("Membrane state · synthetic neuron S008",color=fg,loc="left",weight="bold",fontsize=11)
    a.set_xlabel("Simulated time (ms)",color=muted);a.set_ylabel("Normalized state",color=muted);a.legend(facecolor=panel,labelcolor=fg,edgecolor="#344556");a.grid(alpha=.15)
    a=ax[1,1];a.plot([p["step"] for p in samples],[100*p["count"]/n for p in samples],lw=.7,color=lime,alpha=.85);a.set_ylim(0,100);a.set_title("Population activity · "+str(summary["spikes"])+" spikes in 1,000 steps",color=fg,loc="left",weight="bold",fontsize=11)
    a.set_xlabel("Simulated time (ms)",color=muted);a.set_ylabel("Spiking nodes (%)",color=muted);a.grid(alpha=.15)
    fig.suptitle("TURNA NEUROLAB / NEURAL DYNAMICS",fontsize=17,color=fg,weight="bold",ha="left",x=.06,y=.97)
    fig.text(.06,.018,"Deterministic software output • synthetic illustrative network • not real fly anatomy, physiology or mining",fontsize=9,color=muted)
    fig.subplots_adjust(left=.09,right=.96,bottom=.10,top=.88,hspace=.48,wspace=.31)
    fig.savefig(out,dpi=135,facecolor=bg);plt.close(fig)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--trace",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args();plot(a.trace,a.out)
