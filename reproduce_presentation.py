"""Reproduce the presentation of Table 2 and Figs. 1–4 from the archived v2.2 outputs.

Run with python reproduce_presentation.py. No simulation is run by this script.
Numbers use the same standardized construct scores and HC3 inference as simulate.py.
"""
from matplotlib import font_manager
from scipy.special import ndtr
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from math import atan2,cos,sin
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
import pandas as pd,numpy as np
from pathlib import Path
OUT = Path(__file__).resolve().parent / "outputs"
FIG = OUT / "figures"
FIG.mkdir(exist_ok=True)
for family in ("Liberation Sans", "Arial", "DejaVu Sans"):
    try:
        files = [font_manager.findfont(font_manager.FontProperties(
                 family=family, weight=wt), fallback_to_default=False)
                 for wt in ("normal", "bold")]
        break
    except ValueError:
        continue
for tag, path in zip(("Regular","Bold"), files):
    pdfmetrics.registerFont(TTFont(tag, path))

# The archived descriptive table contains mean, SD, minimum and maximum.
# Compute the median at full precision, then format the complete display.
df = pd.read_csv(OUT / "reference_dataset.csv")
summary = pd.read_csv(OUT / "table2_descriptives.csv", index_col=0)
if len(df) != 500:
    raise ValueError("This presentation is for the archived 500-row reference sample.")
scores = df.loc[:, summary.index]
table2 = scores.agg(["count", "mean", "std", "min", "median", "max"]).T
table2.columns = ["N", "Mean", "SD", "Min", "Median", "Max"]
table2["N"] = table2["N"].astype(int)
if not np.allclose(table2[summary.columns].round(3),summary):
    raise ValueError("The input scores and summary statistics disagree.")
table2.loc[table2.Mean.abs() < 1e-12, "Mean"] = 0.0
table2.to_csv(OUT/"table2_with_medians.csv",index_label="Variable",float_format="%.3f")

def estimate(response, regressors):
    """OLS with a constant. Return the coefficients and two-sided HC3 normal p-values."""
    keys = regressors.split()
    x = np.column_stack([np.ones(len(df)),df[keys].to_numpy()])
    y = df[response].to_numpy()
    inv = np.linalg.pinv(x)
    beta = inv @ y
    leverage = (x*inv.T).sum(axis=1)
    adjusted = (y - x @ beta) / (1.0-leverage)
    se = np.sqrt(((inv*adjusted)**2).sum(axis=1))
    p = 2*ndtr(-np.abs(beta/se))
    return dict(zip(keys,zip(beta[1:],p[1:])))

controls = " lnSize Age ROA Leverage"
models = (estimate("SubstDig", "ESG Myopia IndivF OrgF TechF EnvF FC ESG_x_Myopia ESG_x_IndivF"+controls),
          estimate("StratDig", "ESG Myopia IndivF ESG_x_Myopia"+controls))
divisor = (df.ESG * df.Myopia).std(ddof=0)
slopes = []
for model in models:
    coef = model["ESG"][0]
    interaction, probability = model["ESG_x_Myopia"]
    slopes.append([coef-interaction/divisor,coef+interaction/divisor,interaction,probability])

common = " Myopia IndivF OrgF TechF EnvF" + controls
a = estimate("FC","ESG"+common)["ESG"]
direct = estimate("SubstDig","ESG FC"+common)
b = direct["FC"]
cp = direct["ESG"]
total = estimate("SubstDig","ESG"+common)["ESG"]
indirect = a[0]*b[0]
if not np.isclose(indirect + cp[0], total[0]):
    raise ValueError("Inconsistent mediation paths.")
# Report the percentile endpoints computed by the archived 5,000-draw bootstrap.
raw = (OUT / "table8_indirect_effect.txt").read_text(encoding="utf-8")
ci_raw = next(line for line in raw.splitlines() if "95% CI" in line)
lo_ci,hi_ci = map(float,ci_raw.split("[")[1].split("]")[0].split(","))
def label(pair):
    beta,p = pair
    stars = "***" if p < .001 else "**" if p < .01 else "*" if p < .05 else ""
    return f"{beta:+.3f}{stars}".replace("-","−")
def interaction_label(j,coef,pval):
    result = "p < 0.001" if pval < .001 else f"p = {pval:.3f}"
    return (f"H3{'ab'[j]}     β = {coef:+.3f}     "+result).replace("-","−")

navy='#153752';teal='#006756';blue='#1C558C';ochre='#9D4225';purple='#62457E';slate='#3D5268';grid='#C7D2D9';ink='#172B3B'
def begin(n,h,title):
 global c,H
 H=h;c=Canvas(str(FIG / f'Fig{n}.pdf'),pagesize=(450,H),initialFontName="Regular")
 c.setTitle(title);c.setAuthor('Nguyen Tien Minh and Do Huu Hai')
def text(x,y,t,size=9.5,col=navy,bd=True,align='m'):
 font='Bold' if bd else 'Regular'
 c.setFillColor(HexColor(col));c.setFont(font,size)
 w=pdfmetrics.stringWidth(t,font,size)
 if align=='m':x-=w/2
 if x<0 or x+w>450: print('overflow',t,x,w)
 c.drawString(x,H-y-size*.35,t)
def box(x,y,w,h,col,fill,items):
 c.setStrokeColor(HexColor(col));c.setFillColor(HexColor(fill));c.setLineWidth(1.05)
 c.roundRect(x,H-y-h,w,h,4,stroke=1,fill=1)
 for dy,t,fs,bold in items:
  wid=pdfmetrics.stringWidth(t,'Bold' if bold else 'Regular',fs)
  if wid>w-4:print('box width',wid,w,t)
  text(x+w/2,y+dy,t,fs,col,bold)
def arrow(pts,col=navy,dash=False,lw=1.3):
 c.saveState(); c.setStrokeColor(HexColor(col)); c.setFillColor(HexColor(col));c.setLineWidth(lw); c.setLineJoin(1)
 x,y=pts[-1];x0,y0=pts[-2];a=atan2(y-y0,x-x0);dx=cos(a);dy=sin(a)
 p=c.beginPath();p.moveTo(pts[0][0],H-pts[0][1])
 for u,v in pts[1:-1]:p.lineTo(u,H-v)
 p.lineTo(x-4*dx,H-(y-4*dy))
 if dash:c.setDash([4,2.5])
 c.drawPath(p);c.setDash([])
 p=c.beginPath();p.moveTo(x,H-y)
 for s in (1,-1):p.lineTo(x-6*dx+2.9*s*dy,H-(y-6*dy-2.9*s*dx))
 p.close();c.drawPath(p,stroke=0,fill=1);c.restoreState()
begin(1,242,'Extended TOE-IE-ESG framework')
box(2,84,80,44,teal,'#E8F5EF',[(15,'ESG',10.6,1),(28,'performance',10.1,1)])
box(121,3,128,33,teal,'#E8F5EF',[(16,'Financing constraints',10,1)])
box(91,49,103,30,blue,'#EAF1F9',[(15,'Individual Factor',10,1)])
box(88,147,109,34,ochre,'#FEF0E8',[(17,'Managerial myopia',10,1)])
box(229,84,94,44,blue,'#EAF1F9',[(10,'Substantive',10.3,1),(22,'digitalization',10.3,1),(34,'Quality',9,0)])
box(229,195,94,44,blue,'#EAF1F9',[(10,'Strategic',10.3,1),(22,'digitalization',10.3,1),(34,'Intensity',9,0)])
box(369,84,79,44,purple,'#F4EFF9',[(15,'Operational',10,1),(28,'performance',10,1)])
box(342,150,106,78,slate,'#F2F5F7',[(13,'TOE covariates',10,1),(32,'Organizational',9.4,0),(47,'Technological',9.4,0),(62,'Environmental',9.4,0)])
arrow([(42,84),(42,19.5),(120.5,19.5)],teal)
arrow([(249,19.5),(276,19.5),(276,83.5)],teal)
text(79,10,'H1c  a (−)',9.5,teal);text(306,43,'H1c  b (−)',9.5,teal)
arrow([(82,106),(228.5,106)]); text(193,97,'H1a (+)',9.6)
arrow([(42,128),(42,217),(228.5,217)]);text(193,208,'H1b (+)',9.6)
arrow([(142.5,79),(142.5,105.6)],blue,True);text(119,92,'H4 (+)',9.6,blue)
arrow([(142.5,147),(142.5,106.4)],ochre,True);text(116,127,'H3a (−)',9.6,ochre)
arrow([(142.5,181),(142.5,216.6)],ochre,True);text(116,199,'H3b (+)',9.6,ochre)
arrow([(323,106),(368.5,106)]);text(346,96,'H2 (+)',9.3)
arrow([(377,150),(377,139),(302,139),(302,128.5)],slate,False,1.1)
c.showPage();c.save()
begin(3,154,'Financing constraints as a mediator of the ESG association with substantive digitalization')
box(161,2,128,34,teal,'#E8F5EF',[(17,'Financing constraints',10.3,1)])
box(2,71,93,42,navy,'#EAF1F9',[(14,'ESG',10.4,1),(27,'performance',10.4,1)])
box(348,71,100,42,blue,'#EAF1F9',[(14,'Substantive',10.4,1),(27,'digitalization',10.4,1)])
arrow([(49,71),(49,19),(160.5,19)],teal)
arrow([(289,19),(398,19),(398,70.5)],teal)
text(100,9,'a = '+label(a),10.1,teal);text(347,9,'b = '+label(b),10.1,teal)
arrow([(95,92),(347.5,92)],navy)
text(222,78,'Direct effect   c′ = '+label(cp),10.3,navy)
text(222,104,'Total effect   c = '+label(total),10.3,navy)
text(223,51,'c = c′ + a × b',10.1,slate,False)
box(2,123,446,29,teal,'#F2F9F7',[(14,f"Indirect effect   a × b = {indirect:+.3f}          95% bootstrap CI [{lo_ci:.3f}, {hi_ci:.3f}]",10.4,1)])
c.showPage();c.save()
plt.rcParams.update({'pdf.fonttype':42,'font.family':family,'font.size':9.3,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.unicode_minus':True,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.7,'axes.edgecolor':slate,'xtick.major.size':2.3,'ytick.major.size':2.3,'legend.frameon':False})
def pdf(fig,n,title):
 fig.savefig(FIG / f'Fig{n}.pdf',format='pdf',metadata={'Author':'Nguyen Tien Minh and Do Huu Hai','Title':title});plt.close(fig)
fig=plt.figure(figsize=(450/72,247/72))
for i,(lo,hi,b,p) in enumerate(slopes):
 x0=.088+i*.492;mid=x0+.190
 ax=fig.add_axes([x0,.25,.38,.538])
 x=np.linspace(-2,2,100)
 for v,col,ls,lab in [(lo,blue,'-','Low myopia (−1 SD)'),(hi,ochre,'--','High myopia (+1 SD)')]:
  ax.plot(x,x*v,color=col,lw=1.65,ls=ls,label=lab)
 ymax=[.6,.3][i];ax.set_ylim(-ymax*1.045,ymax*1.045);ax.set_xlim(-2.03,2.03)
 ax.set_yticks(np.linspace(-ymax,ymax,7));ax.set_xticks(range(-2,3));ax.axhline(0,color='#8395A4',lw=.7,zorder=0);ax.axvline(0,color=grid,lw=.6,zorder=0)
 ax.grid(axis='y',color=grid,linewidth=.45,linestyle=':',zorder=-2)
 fig.text(mid,.957,['(a)  Substantive digitalization','(b)  Strategic digitalization'][i],weight='bold',ha='center',size=10.4,color=navy)
 fig.text(mid,.883,interaction_label(i,b,p),ha='center',size=9.4)
 fig.text(mid,.823,('Slopes    %+.3f  (low)     %+.3f  (high)'%(lo,hi)).replace('-','−'),ha='center',size=9.1)
fig.text(.013,.511,'Digitalization (standardized)',rotation=90,ha='center',va='center',size=9.6)
fig.text(.519,.114,'ESG performance (standardized)',ha='center',size=9.7)
fig.legend(*ax.get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.516,-.005),ncol=2,columnspacing=2.5,handlelength=3.2,fontsize=9.4)
pdf(fig,2,'Conditional slopes of ESG performance at low and high managerial myopia')
A=pd.read_csv(OUT / 'tableA4_power_curve.csv')
assert (A.H1c==A.H2).all()
fig=plt.figure(figsize=(450/72,247/72))
ax=fig.add_axes([.102,.322,.86,.645]);ax.set_xscale('log',base=2)
for lab,co,m,ls in [('H1a',blue,'o','-'),('H1b','#B95316','s','-'),('H1c',teal,'D','-'),('H3a',purple,'v','-'),('H3b','#753C32','P','--'),('H4','#BC3373','x','--')]:
 ax.plot(A.n,A[lab],color=co,ms=5 if m!='D' else 6,marker=m,lw=1.45,ls=ls,label='H1c and H2' if lab=='H1c' else lab,mfc=('white' if lab=='H1c' else co),mew=1.15)
ax.set_ylim(0,1.04);ax.set_xlim(230,4320);ax.set_yticks(np.linspace(0,1,6));ax.set_xticks(A.n,[f'{x:,}' for x in A.n]);ax.grid(axis='y',color=grid,linewidth=.5,linestyle=':')
ax.set_ylabel('Empirical power',size=10);ax.set_xlabel('Sample size (log scale)',size=10,labelpad=4);ax.axhline(.8,color=slate,ls='--',lw=1.1,label='Power = 0.80')
fig.legend(*ax.get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.526,-.002),ncol=4,columnspacing=2.15,labelspacing=.6,handlelength=2.65,fontsize=9.4)
pdf(fig,4,'Empirical power at fixed parameter values by sample size')

print("Wrote table2_with_medians.csv and Fig1.pdf through Fig4.pdf to the outputs directory and its figures subdirectory.")
