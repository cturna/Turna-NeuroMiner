#!/usr/bin/env python3
"""Read-only annotated replay of RC540 CSV. Optional actual result PNG."""
import argparse
import json
import math
from pathlib import Path
from event_logger import read_csv, select, evaluate


def read_windows(path, rows):
    raw=json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw,list) or len(raw)>1000:
        raise ValueError("Annotation file must contain an array of at most 1,000 windows")
    windows=[];names=set()
    for item in raw:
        if not isinstance(item,dict) or not isinstance(item.get("name"),str):
            raise ValueError("Window needs name, start_s and end_s")
        name=item["name"].strip()
        a,b=float(item["start_s"]),float(item["end_s"])
        if not name or len(name)>100 or name in names or not (math.isfinite(a) and math.isfinite(b) and rows[0][0]<=a<=b<=rows[-1][0]):
            raise ValueError("Invalid annotation name, range or duplicate")
        if not any(a-1e-9<=t<=b+1e-9 for t,_ in rows):
            raise ValueError("Annotation has no samples: "+name)
        names.add(name);windows.append((name,a,b))
    return windows


def replay(rows, windows=None, *, delta_threshold=125):
    if not math.isfinite(delta_threshold) or delta_threshold<=0:
        raise ValueError("Delta threshold must be positive and finite")
    modes=[("periodic_4hz","periodic",{"period":.25}),
           ("delta","delta",{"delta_threshold":delta_threshold}),
           ("lif","lif",{})]
    selections={label:select(rows,method,**kw) for label,method,kw in modes}
    metrics={label:evaluate(rows,*selection,windows) for label,selection in selections.items()}
    return selections, {"source":"USER_CSV_UNVALIDATED","annotation_source":"user" if windows else "none",
                         "delta_threshold_rpm":delta_threshold,"methods":metrics,
                         "limitation":"Read-only preview selection. Hardware, labels, accuracy and thresholds not independently validated; raw acquisition remains intact."}


def plot(rows, selections, result, windows, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors={"periodic_4hz":"#94a9bf","delta":"#ad98fa","lif":"#b6ee58"}
    fig,ax=plt.subplots(2,1,figsize=(11,6),facecolor="#0e141c",gridspec_kw={"height_ratios":[2,1]})
    for a in ax:
        a.set_facecolor("#17212d");a.tick_params(colors="#b4c3d1")
        for sp in a.spines.values():sp.set_color("#394957")
        a.grid(alpha=.2)
    a=ax[0];a.plot([t for t,_ in rows],[r if r is not None else float("nan") for _,r in rows],label="Raw RPM",color="#8b9caf",lw=1)
    for name,color in colors.items():
        ids=selections[name][0];pts=[rows[i] for i in ids if rows[i][1] is not None]
        if pts:a.scatter([t for t,_ in pts],[r for _,r in pts],s=9,facecolors="none" if name=="lif" else color,edgecolors=color,label=name,alpha=.75)
    for _,start,end in windows or []:
        a.axvspan(start,end,color="#bc9ef4",alpha=.12)
    miss=[t for t,r in rows if r is None]
    if miss:a.scatter(miss,[.04]*len(miss),transform=a.get_xaxis_transform(),marker="x",color="#ffabb2",label="Invalid RPM")
    a.set_ylabel("RPM (input)",color="#b4c3d1");a.set_xlabel("Time (s)",color="#b4c3d1");a.legend(facecolor="#17212d",labelcolor="#edf1f8",fontsize=8)
    a=ax[1];names=list(colors);vals=[result["methods"][n]["retention_pct"] for n in names];bars=a.barh(names,vals,color=list(colors.values()));a.set_xlim(0,100);a.set_xlabel("Retained samples (%)",color="#b4c3d1")
    for bar,v in zip(bars,vals):a.text(min(v+1,95),bar.get_y()+bar.get_height()/2,f"{v:.2f}%",color="#edf1f8",va="center",fontsize=9)
    fig.suptitle("RC540 telemetry replay / user CSV (unvalidated)",x=.09,ha="left",color="#edf1f8",weight="bold")
    fig.text(.09,.018,"Raw data preserved • annotation quality is user supplied • no hardware control or safety decision",color="#b4c3d1",fontsize=9)
    fig.subplots_adjust(left=.16,right=.97,top=.89,bottom=.11,hspace=.48)
    with path.open("xb") as f:fig.savefig(f,format="png",dpi=135,facecolor="#0e141c")
    plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--csv",type=Path,required=True)
    p.add_argument("--annotations",type=Path);p.add_argument("--delta-threshold",type=float,default=125)
    p.add_argument("--out",type=Path,required=True);p.add_argument("--plot",type=Path)
    a=p.parse_args()
    if a.out.exists() or (a.plot and a.plot.exists()):raise FileExistsError("Output must not already exist")
    rows=read_csv(a.csv);windows=read_windows(a.annotations,rows) if a.annotations else None
    selections,result=replay(rows,windows,delta_threshold=a.delta_threshold)
    with a.out.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2);f.write("\n")
    if a.plot:plot(rows,selections,result,windows,a.plot)
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
