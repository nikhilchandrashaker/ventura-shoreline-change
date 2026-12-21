import sys, pathlib, pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"src")); import shoreline_model as m
df=pd.read_csv(sys.argv[1])
ts=df.pivot_table(index="dates",columns="id",values="cross_distance").reset_index(); ts.to_csv(ROOT/"ts.csv",index=False)
t=df.groupby("id")[["x_start","y_start"]].first(); t["zone"]=""
t.loc[t.y_start.between(34.254,34.274),"zone"]="pierpont"
t.loc[t.x_start< -119.2950,"zone"]="west_end"
t=t.rename_axis("transect").reset_index(); t.to_csv(ROOT/"zones.csv",index=False)
z=m.monthly_zones(ts,t[t.zone!=""])
for name in z:
    for a,b in [(None,None),("1984","2010"),("2011","2022")]:
        s,lo,hi=m.trend(z[name],a,b); r=m.winter_recovery(z[name].loc[a:b])
        print(name,a,b,f"trend {s:+.2f} [{lo:+.2f},{hi:+.2f}] drawdown {r.drawdown_m.median():.1f} recovery {r.recovery.median():.2f} n={len(r)} ntr={(t.zone==name).sum()}")
fig,ax=plt.subplots(figsize=(8,3.5))
for n,c,l in [("pierpont","#B8603B","Pierpont groin field"),("west_end","#1D7F8C","Western end of data (near Surfers Point)")]:
    ax.plot(z[n].rolling(12,min_periods=6,center=True).mean(),color=c,label=l)
ax.axhline(0,color="#22313A",lw=.6); ax.set_ylabel("12-month mean beach position anomaly (m)"); ax.legend(frameon=False); ax.spines[["top","right"]].set_visible(False)
ax.set_title("USGS satellite shorelines, 1984–2022",color="#0B3550")
plt.savefig(ROOT/"figures/f7_usgs.png",dpi=200,bbox_inches="tight")
