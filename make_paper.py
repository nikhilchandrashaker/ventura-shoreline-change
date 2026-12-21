import sys, pathlib, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
ROOT=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"src"))
import shoreline_model as m
NAVY,TEAL,SAND,CLAY,GREEN,INK="#0B3550","#1D7F8C","#E4CC9A","#B8603B","#5C7F4F","#22313A"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.edgecolor":INK,"axes.titlecolor":NAVY,
 "axes.titleweight":"bold","axes.spines.top":False,"axes.spines.right":False,"savefig.dpi":220,"savefig.bbox":"tight"})
F=ROOT/"figures"
def save(n): plt.savefig(F/f"{n}.png"); plt.close()

# 1 site schematic from published groin coordinates
g=pd.read_csv(ROOT/"data/pierpont_groins.csv")
fig,ax=plt.subplots(figsize=(7,3.6))
ax.scatter(g.lon,g.lat,s=g.length_m,c=CLAY,zorder=3)
tr=pd.read_csv(ROOT/"data/usgs_transects.csv")
for r in tr.itertuples(): ax.plot([r.x_start,r.x_end],[r.y_start,r.y_end],color=INK,lw=.5,alpha=.45,zorder=1)
for r in g.itertuples(): ax.annotate(f"{r.groin} {r.length_m} m",(r.lon,r.lat),xytext=(7,4),textcoords="offset points",fontsize=7.5)
for lon,lat,t,c in [(-119.3071,34.2746,"River estuary\n(approx.)",TEAL),(-119.3050,34.2739,"Surfers Point dunes\n(approx.)",GREEN),(-119.2914,34.2743,"Ventura Pier\n(approx.)",NAVY),(-119.2720,34.2475,"Ventura Harbor (approx.)",NAVY)]:
    ax.plot(lon,lat,"s",c=c); ax.annotate(t,(lon,lat),xytext=(-12,-24) if "dunes" in t else ((-30,10) if "estuary" in t else (-5,9)),textcoords="offset points",fontsize=7.5,color=c)
ax.annotate("net sand drift",xy=(-119.290,34.251),xytext=(-119.308,34.259),arrowprops=dict(arrowstyle="->",color=TEAL,lw=2),color=TEAL)
ax.set_xlim(-119.312,-119.262); ax.set_ylim(34.244,34.281); ax.set_aspect(1/np.cos(np.radians(34.26)))
ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude"); ax.set_title("Study reach (point schematic, not a basemap)"); save("f1_site")

# 2 cross-section concept
fig,ax=plt.subplots(figsize=(7,2.7)); x=np.linspace(0,200,400)
ground=np.interp(x,[0,35,55,75,95,110,200],[13,13,17,14.5,13.5,9,-2])
ax.fill_between(x,-4,ground,color=SAND)
ax.add_patch(Polygon([[68,7],[72,13.5],[92,13.5],[122,5],[115,3],[80,5]],color=CLAY,alpha=.9))
ax.axhline(5.4,color=TEAL,lw=1.5); ax.fill_between(x,-4,5.4,where=ground<5.4,color=TEAL,alpha=.35)
for tx,ty,t in [(2,15,"Relocated path\nand parking"),(42,19,"Vegetated dunes"),(88,17,"Buried cobble berm\n(Phase 1: about 60 ft wide,\ncrest 13.5 ft MLLW)"),(155,8,"Surf zone")]:
    ax.text(tx,ty,t,fontsize=8,color=INK)
ax.plot([5,30],[13.4,13.4],color=INK,lw=4); ax.set_ylim(-4,27); ax.set_xlim(0,200); ax.axis("off")
ax.set_title("Living shoreline concept (not to scale)"); save("f2_section")

# 3 pipeline
fig,ax=plt.subplots(figsize=(7,2.5)); ax.set_xlim(0,100); ax.set_ylim(0,42); ax.axis("off")
def box(x,y,t,c):
    ax.add_patch(FancyBboxPatch((x,y),21,11,boxstyle="round,pad=0.6",fc=c,ec="none")); ax.text(x+10.5,y+5.5,t,ha="center",va="center",color="white",fontsize=7.8)
for i,t in enumerate(["Landsat +\nSentinel-2","CoastSat / CoastSeg\nwaterline","Tide correction\nto one datum","Monthly zone\nanomalies"]):
    box(1+i*25.5,27,t,NAVY)
    if i<3: ax.annotate("",xy=(26+i*25.5,32.5),xytext=(23+i*25.5,32.5),arrowprops=dict(arrowstyle="->",color=INK))
for i,t in enumerate(["Exposure screen\n(sea-level rise)","Forecast test\n(waves, river)","BACI effect\nand power","Trend and winter\nrecovery"]):
    box(1+i*25.5,5,t,TEAL)
ax.annotate("",xy=(88,17.5),xytext=(88,25.5),arrowprops=dict(arrowstyle="->",color=INK))
for i in range(3): ax.annotate("",xy=(23+i*25.5,10.5),xytext=(26+i*25.5,10.5),arrowprops=dict(arrowstyle="->",color=INK))
save("f3_pipeline")

# 4 published Pierpont numbers
r=pd.read_csv(ROOT/"data/pierpont_monthly_r2.csv")
fig,(a,b)=plt.subplots(1,2,figsize=(7,2.6),gridspec_kw={"width_ratios":[1,2]})
v=[10.31,12.43]; a.bar(["Inside\ngroin field","Outside"],v,color=[CLAY,TEAL])
for i,y in enumerate(v): a.text(i,y+.2,f"{y:.1f} m",ha="center")
a.set_title("Shoreline SD"); a.set_ylim(0,15)
b.bar(r.month,r.r2,color=[CLAY if p<0.05 else SAND for p in r.p]); b.set_title("Groin offset vs. wave transport, R²")
b.tick_params(axis="x",labelsize=7); b.text(0,.46,"dark: p < 0.05",fontsize=7,color=CLAY); save("f4_published")

# 5 simulated demo
z,d,eff=m.demo()
fig,(a,b)=plt.subplots(2,1,figsize=(7,4),sharex=True)
a.plot(z.surfers_p2,color=CLAY,lw=.9,label="control"); a.plot(z.surfers_p1,color=TEAL,lw=.9,label="treated"); a.legend(frameon=False,ncol=2)
a.set_ylabel("anomaly (m)"); a.set_title("SIMULATED test series (not Ventura observations)")
diff=z.surfers_p1-z.surfers_p2; b.plot(diff,color=NAVY,lw=.8); b.plot(diff.rolling(12,center=True).mean(),color=CLAY,lw=2)
b.axvspan(pd.Timestamp("2010-07-01"),pd.Timestamp("2012-12-31"),color=SAND,alpha=.5); b.set_ylabel("treated - control (m)"); save("f5_demo")
for ax_ in []: pass

# 6 power
fig,ax=plt.subplots(figsize=(7,2.9)); n=range(2,13)
for sd,c in [(2,TEAL),(4,NAVY),(8,CLAY)]:
    ax.plot(n,[m.power(8,k,n_before=12,sd=sd) for k in n],"o-",color=c,ms=3,label=f"year-to-year scatter {sd} m")
ax.axhline(.8,ls="--",color=INK,lw=1); ax.set_ylim(0,1.03); ax.set_xlabel("Winters observed after construction")
ax.set_ylabel("Chance of detection"); ax.legend(frameon=False); ax.set_title("Detecting an 8 m effect (simulation)"); save("f6_power")

# ---------- paper ----------
from reportlab.lib.pagesizes import letter
from reportlab.platypus import *
from reportlab.lib.styles import ParagraphStyle as PS
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
D="/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("S",D+"DejaVuSerif.ttf")); pdfmetrics.registerFont(TTFont("SB",D+"DejaVuSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("H",D+"DejaVuSans-Bold.ttf"))
body=PS("b",fontName="S",fontSize=9.3,leading=13.6,textColor=colors.HexColor(INK),spaceAfter=7)
h=PS("h",fontName="H",fontSize=12.5,leading=16,textColor=colors.HexColor(NAVY),spaceBefore=9,spaceAfter=6,keepWithNext=1)
title=PS("t",parent=h,fontSize=20,leading=25); cap=PS("c",parent=body,fontSize=7.8,leading=10.5,textColor=colors.HexColor(TEAL))
small=PS("s",parent=body,fontSize=7.6,leading=10,spaceAfter=0)
S=[]; P=lambda t,s=body:S.append(Paragraph(t,s)); H=lambda t:P(t,h)
def fig(n,c,w=400):
    iw,ih=ImageReader(str(F/f"{n}.png")).getSize(); head=[S.pop()] if S and getattr(S[-1],"style",None) is h else []
    S.append(KeepTogether(head+[Image(str(F/f"{n}.png"),w,w*ih/iw),Paragraph(c,cap)]))
def table(rows,widths):
    t=Table([[Paragraph(str(c),small) for c in r] for r in rows],colWidths=widths,repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor(SAND)),("LINEBELOW",(0,0),(-1,-1),.4,colors.HexColor(TEAL)),("VALIGN",(0,0),(-1,-1),"TOP")]))
    S.extend([t,Spacer(1,8)])

P("Room to Move: Living Shoreline and Groin Field Behaviour in Ventura, California",title)
P("A research design, evidence review and tested analysis model. Working paper, December 2026.",cap)
H("Abstract")
P("Ventura places a managed-retreat living shoreline at Surfers Point a short distance upcoast of the seven-groin Pierpont field. We set out a satellite-based method for comparing them, review what published monitoring already shows, and test the statistical core on simulated data with a known answer. We also analyse the USGS 1984-2022 shorelines for Ventura. Pierpont narrowed faster in 2011-2022 than in 1984-2010, while transects at the western end of the data changed from narrowing to slight widening. <b>Those transects do not appear to reach the Phase 1 dunes, so this paper does not rank the two strategies or estimate a project effect.</b> Published surveys report a dynamically stable Phase 1 living shoreline through 2024. A published satellite study finds distinct shoreline offsets at the Pierpont groins, but no statistically significant reduction in variability for the field as a whole. Phase 2 was completed in March 2026, too recently to evaluate.")
H("1. Question and setting")
P("Does the living shoreline lose less beach in winter, or recover more of it afterwards, than comparison reaches? Surfers Point sits on the Ventura River cobble delta. Phase 1, built in 2010-2011 with dunes graded and seeded in 2012, moved a path and parking about 80 ft inland and placed a cobble berm under vegetated dunes [1]. Phase 2 construction ran from October 2024 to March 2026 [2]. Pierpont is a groin field built to hold sand, which differs from a seawall or revetment; it was filled with about 880,000 cubic yards of sand when built between 1962 and 1967 [3].")
fig("f1_site","Figure 1. Groin positions and lengths are from Table A3 of Janda et al. [4]; marker area scales with length. Thin lines are the 96 USGS transects [7]. Other locations are approximate, from a map search.")
fig("f2_section","Figure 2. Concept drawing of the living shoreline. Dimensions in the label are from the 2024 monitoring report and article packet [1].")
H("2. What published evidence shows")
P("<b>Surfers Point [1].</b> Monitoring from 2011 to 2024 describes a system that eroded and recovered repeatedly. Cobble berm profiles were fairly stable from June 2021 to May 2024, with most variability at the western profiles A-C. No maintenance trigger had been reached. In the then-unbuilt Phase 2 reach, profile I showed the path and parking infrastructure eroded by more than 6 ft between July 2017 and December 2023. Vegetated area in Phase 1 doubled between 2015 and 2024. These are ground surveys and observations, not a controlled estimate of the project's effect.")
P("<b>Pierpont [4].</b> Janda and colleagues analysed 1984-2022 Landsat and Sentinel-2 shorelines. Average trend inside the groin field was -0.32 m/yr, with the 2015-16 winter prominent. Shorelines stood further seaward on the north side of groins; the southernmost groin, VG1, commonly showed a 45-55 m offset, in a reach also affected by harbor sand management. Variability was lower inside the field (Figure 3), but the difference was not statistically significant at Ventura.")
fig("f4_published","Figure 3. Redrawn from values reported in [4]. Right: coefficient of determination between monthly median groin offset and monthly mean Peclet number (a transport measure).")
table([["Attribute","Surfers Point","Pierpont"],["Strategy","Retreat, cobble berm, dunes","Seven rock groins with initial fill"],["Main evidence","Profile surveys, photos, drone surveys [1]","Satellite shorelines [4]"],["Key limit","Short, irregular surveys; USGS transects appear to miss Phase 1","No matched pre-groin control in the satellite record"]],[95,205,204])
H("3. New analysis of USGS shorelines")
P("We analysed the tide-corrected Ventura series from the USGS release [7]: 96 transects, 1984-2022, already corrected with slope 0.083. Pierpont is the 56 transects starting between latitudes 34.254 and 34.274. The western group is the 13 transects west of longitude -119.295. Both groupings are by location only. Transect anomalies were averaged by month with the median, and trends use the Theil-Sen estimator with 95% intervals.")
rows=[["Period","Pierpont trend (m/yr)","Western end trend (m/yr)"],["1984-2022","-0.27 (-0.33 to -0.21)","-0.23 (-0.26 to -0.19)"],["1984-2010","-0.14 (-0.24 to -0.03)","-0.42 (-0.49 to -0.36)"],["2011-2022","-0.94 (-1.26 to -0.62)","+0.29 (+0.14 to +0.43)"]]
table(rows,[100,200,204])
fig("f7_usgs","Figure 4. Calculated here from USGS data [7]. Lines are 12-month means of monthly zone anomalies.")
P("The western transects stop near longitude -119.3013, while the Surfers Point dunes are near -119.305, so this group is nearby beach and not the Phase 1 project. The difference between groups cannot be attributed to managed retreat. The later period is short, begins before the 2015-16 El Ni\u00f1o winter, and both groups may respond to sediment supply, wave exposure and harbor management. The intervals do not allow for correlation between months, so they are too narrow.")
H("4. Method")
fig("f3_pipeline","Figure 5. Analysis pipeline. The first two stages use existing tools [5]; the remaining stages are implemented in shoreline_model.py.")
P("<b>Shorelines.</b> Use 50 m transects. Positions are distances from a fixed inland baseline, positive seaward. Correct for tide with x<sub>c</sub> = x + (z - z<sub>ref</sub>) / tan(beta). The default slope, 0.083, is the Ventura value in [4]; Surfers Point needs its own slope from survey or lidar, and cobble may require a separate treatment. Monthly transect medians are centred on each transect's mean and then combined by zone.")
P("<b>Recovery.</b> For each water year, drawdown is the August-October median minus the December-March minimum. Recovery is the April-June median minus that minimum, divided by drawdown. Years with under 3 m drawdown are skipped.")
P("<b>Effect of Phase 1.</b> A before-after-control-impact (BACI) comparison takes treated minus control, averages by water year, drops construction, and compares before with after using Welch's test. The adjacent Phase 2 reach is the control through September 2024. This test needs transects over the Phase 1 frontage that the USGS series appears to lack. It is imperfect: sand or cobble can move from the treated reach into it, and it had hard infrastructure. Trends use the Theil-Sen estimator.")
P("<b>Drivers.</b> A gradient-boosted regression predicts monthly change from 1, 3 and 6 month wave energy and river discharge, position and season. It is tested on later months only, against a seasonal-average baseline. Suggested inputs are CDIP MOP point VE466 [1], USGS gauge 11118500, and NOAA tide gauge 9411340. Santa Clara River flow and harbor dredge placements should be added as covariates south of the pier.")
H("5. Model verification on simulated data")
z,d,eff=m.demo(); b=m.baci(z.surfers_p1,z.surfers_p2)
res=[m.baci(q.surfers_p1,q.surfers_p2) for q in (m.demo(seed=s)[0] for s in range(200))]
cover=np.mean([x["lo"]<=8<=x["hi"] for x in res]); mean=np.mean([x["effect_m"] for x in res])
P(f"We generated series with shared wave and river forcing and added an {eff:.0f} m widening to one reach. The BACI step recovered {b['effect_m']:.1f} m (95% interval {b['lo']:.1f} to {b['hi']:.1f}). Over 200 random repeats the mean estimate was {mean:.1f} m and intervals contained the true value {cover:.0%} of the time. This shows the code behaves as intended under favourable assumptions. It says nothing about the real size of the effect.")
fig("f5_demo","Figure 6. Simulated series. Shading marks excluded construction months; the orange line is a 12-month mean.")
rows=[["Simulated reach","Forecast RMSE, model","Forecast RMSE, seasonal average"]]
for k,n in [("surfers_p1","Treated"),("surfers_p2","Control")]:
    f=m.forecast_skill(z[k],d); rows.append([n,f"{f['rmse_model']:.2f} m",f"{f['rmse_climatology']:.2f} m"])
table(rows,[150,150,204])
P("The forecast improvement is expected because the simulation was driven by these variables. Real skill may be much lower.")
H("6. How long until Phase 2 can be judged?")
fig("f6_power","Figure 7. Monte Carlo detection chance with 12 years before, correlation 0.3 between years, two-sided p &lt; 0.05. Scatter values are scenarios, not measurements.")
P(f"With 4 m year-to-year scatter in the treated-minus-control difference, detecting an 8 m effect has about a {m.power(8,3,n_before=12):.0%} chance after three winters and {m.power(8,5,n_before=12):.0%} after five. The first full post-construction winter is 2026-27, so five winters end in spring 2031. With 8 m scatter even ten winters are often not enough. Phase 1 is no longer an untreated control for Phase 2; Emma Wood State Beach, already used as a survey reference [1], is a candidate, though river-mouth dynamics differ.")
H("7. Sea-level rise screen")
rows=[["Statewide scenario [6]","Rise","Passive shoreline shift at slope 0.083"]]
for n,ft in [("2050 average",0.8),("2100 lower end of quoted range",1.6),("2100 upper end of quoted range",3.1)]:
    rows.append([n,f"{ft} ft",f"{m.passive_retreat_m(ft):.1f} m"])
table(rows,[190,80,234])
P("This is geometry only: rise divided by slope. It omits storm erosion, wave run-up, sediment supply, berm movement and local land motion, and higher rises cannot be ruled out. It should not be used to give a year of impact for the pier, fairgrounds, homes or Highway 101. That needs surveyed asset setbacks and a calibrated erosion model.")
H("8. Limitations and next steps")
P("Satellite waterlines are noisy: the RMSE values cited in [4] are about 12 m at a test site elsewhere in California, improving to about 10 m for monthly means. Wave run-up, cobble, river plumes and the pier can all cause false shorelines. Next: (1) extract transects from the river mouth to the western limit of [7], plus Emma Wood, from 1984 to the present; (2) extend Pierpont past 2022 with matching settings, using a local slope for Surfers Point; (3) check against ESA profiles; (4) run BACI with placebo construction dates; (5) repeat after each winter.")
H("References")
for t in ["[1] BEACON board packet, 23 January 2026: ESA, Surfers' Point Monitoring Spring 2024; Battalio et al., Shore &amp; Beach 93(4), 2025. beacon.ca.gov/wp-content/uploads/2026/01/BEACON-Agenda-Packet-R-01-23-26.pdf",
 "[2] Surfrider Ventura, Rewild Surfers Point. ventura.surfrider.org/campaigns/Rewild+Surfers+Point",
 "[3] Griggs, Patsch, Lester and Anderson, Groins, sand retention, and the future of Southern California's beaches, Shore &amp; Beach 88(2), 2020.",
 "[4] Janda, C.N. et al. (2026), Shoreline behavior at California groin fields from satellite-based measurements, Remote Sensing 18, 2608. doi.org/10.3390/rs18152608",
 "[5] CoastSat, github.com/kvos/coastsat; CoastSeg (USGS).",
 "[6] California Ocean Protection Council, State Sea Level Rise Guidance, 2024. opc.ca.gov/california-sea-level-rise-guidance/",
 "[7] Janda, C.N. et al. (2025), Satellite-derived shorelines for five groin field sites, USGS data release. doi.org/10.5066/P14BIJDN"]: P(t,small)
def deco(c,doc):
    c.setFillColor(colors.HexColor(NAVY)); c.rect(0,780,612,12,fill=1,stroke=0); c.setFillColor(colors.HexColor(SAND)); c.rect(0,775,612,5,fill=1,stroke=0)
    c.setFont("S",7.5); c.setFillColor(colors.HexColor(TEAL)); c.drawString(54,28,"Room to Move | Ventura shoreline working paper"); c.drawRightString(558,28,str(doc.page))
SimpleDocTemplate(str(ROOT/"Room_to_Move_Ventura.pdf"),pagesize=letter,leftMargin=54,rightMargin=54,topMargin=48,bottomMargin=46,title="Room to Move").build(S,onFirstPage=deco,onLaterPages=deco)
