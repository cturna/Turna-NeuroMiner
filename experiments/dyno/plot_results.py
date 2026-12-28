"""Generate a reproducible figure from the actual synthetic benchmark output.
Optional dependency: matplotlib (only for plotting).
"""
import argparse
from pathlib import Path
from benchmark import benchmark
from event_logger import simulated_trace, select
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def plot(path):
    b=benchmark()
    rows, _=simulated_trace(42)
    modes=[("Periodic · 4 Hz","periodic",{"period":.25},"#93a7bd"),
           ("Matched delta","delta",{"delta_threshold":b["calibration"]["delta_threshold_rpm"]},"#a795ff"),
           ("LIF-inspired","lif",{},"#b5ef61")]
    bg="#0d131b"; panel="#151e29"; fg="#e7eef6"; muted="#adbdca"
    fig,ax=plt.subplots(2,2,figsize=(11,6.6),facecolor=bg,gridspec_kw={"height_ratios":[1.25,1]})
    for a in ax.flat:
        a.set_facecolor(panel)
        a.tick_params(colors=muted,labelsize=9)
        for spine in a.spines.values():spine.set_color("#344252")
        a.grid(alpha=.2,color=muted)
    a=ax[0,0]
    a.plot([t for t,_ in rows],[r if r is not None else float("nan") for _,r in rows],color="#73869c",lw=1,label="Raw 20 Hz")
    k,_=select(rows,"lif")
    a.scatter([rows[i][0] for i in k if rows[i][1] is not None],[rows[i][1] for i in k if rows[i][1] is not None],s=7,color="#b5ef61",label="LIF preview",alpha=.85)
    a.set_title("Synthetic 120-second RPM trace",color=fg,loc="left",weight="bold")
    a.set_xlabel("Time (s)",color=muted);a.set_ylabel("RPM",color=muted)
    a.legend(facecolor=panel,labelcolor=fg,edgecolor="#344252",fontsize=8)
    a=ax[0,1]
    a.plot([t for t,_ in rows if 94.5<=t<=98.5],[r for t,r in rows if 94.5<=t<=98.5],color="#64768b",lw=2,label="Raw")
    for label,method,kw,color in modes:
        k,_=select(rows,method,**kw)
        xy=[rows[i] for i in k if 94.5<=rows[i][0]<=98.5]
        if method=="lif":
            a.scatter([t for t,r in xy],[r for t,r in xy],s=17,facecolor="none",edgecolor=color,label=label)
        elif method=="delta":
            a.scatter([t for t,r in xy],[r for t,r in xy],s=10,color=color,label=label)
        else:
            a.scatter([t for t,r in xy],[r for t,r in xy],s=22,marker="x",color=color,label=label)
    a.set_title("Detail: slow RPM ramp",color=fg,loc="left",weight="bold")
    a.set_xlabel("Time (s)",color=muted);a.legend(facecolor=panel,labelcolor=fg,edgecolor="#344252",fontsize=7)
    names=["Periodic 4 Hz","Matched delta","LIF-inspired"]
    keys=["periodic_4hz","matched_delta","lif"];colors=[x[3] for x in modes]
    for a,title,vals,maxv,suffix in [(ax[1,0],"Mean retained samples",[b["summary"][k]["mean_retention_pct"] for k in keys],30,"%"),(ax[1,1],"Event windows ≥90% retained",[b["summary"][k]["windows_covered"] for k in keys],20,"/18")]:
        bars=a.barh(names,vals,color=colors,height=.5)
        a.set_xlim(0,maxv);a.invert_yaxis();a.set_title(title,color=fg,loc="left",weight="bold")
        a.set_axisbelow(True);a.grid(axis="x",alpha=.2);a.grid(axis="y",visible=False)
        for bar,v in zip(bars,vals):a.text(v+.25,bar.get_y()+bar.get_height()/2,f"{v}{suffix}",va="center",color=fg,fontsize=9)
    fig.suptitle("TURNA NEUROMINER  /  RC540 telemetry pilot",fontsize=16,color=fg,weight="bold",x=.06,ha="left",y=.97)
    fig.text(.06,.018,"Real software output · synthetic input (seeds 42–44; same event pattern) · no physical motor data",color=muted,fontsize=9)
    fig.subplots_adjust(left=.14,right=.97,bottom=.12,top=.88,hspace=.48,wspace=.38)
    fig.savefig(path,dpi=135,facecolor=bg)
    plt.close(fig)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    plot(p.parse_args().out)
