from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.panels import *
from src.seasonal_plot import *
AX['SI10']=si10_panels();latest=figure(170);class_a(latest)
CLASSES=['Needleleaf forest','Broadleaf forest','Grassland','Cropland','Other cover','Tree cover of unresolved leaf type']
# SI10: preserve a,c; replace solar scatter b.
f=figure(207)
for j in [0,2]:move('SI10',j,f,15 if j==0 else 141,10,44 if j==0 else 46,49,'FigS10'+str(j));letter(f,2 if j==0 else 127,2,'a' if j==0 else 'c',True)
a=axes(f,78,10,45,49);letter(f,64,2,'b',True);d=read(CURRENT/'solar_scatter_split.csv')
for cl,g in d[d.land_cover.isin(CLASSES[:5])].groupby('land_cover'):a.scatter(g.sza,g.scene_PC2,s=7,alpha=.65,facecolors='none',edgecolors=COLORS[cl],linewidths=.45,marker=SHAPES[cl])
a.set(xlabel='Solar zenith angle (°)',ylabel='Scene-mean PC2',xticks=[20,40,60,80],yticks=[-3,-1,1,3]);legend(a,[Line2D([],[],ls='',marker=SHAPES[c],color=COLORS[c],ms=3.4,label=c) for c in CLASSES[:5]],loc='upper left',bbox_to_anchor=(0,-.27),borderaxespad=0)


fs=f
# Latest 2x2 class panel: exact values/symbols, refit to the available lower area.
letter(fs,2,110,'d',True)
figlegend(fs,pc_handles(),30,108,ncol=3)
for i in range(4):
 aa=relocate(latest.axes[0],fs,30+(i%2)*82,124+(i//2)*36,60,24,'FigS10d latest cover '+str(i))
fs.text(8/190,1-155/207,'Share of variance (%)',fontsize=9,rotation=90,ha='center',va='center')
label(fs,30,197,'Open: congruence < 0.95 with all-pixel overall axis',fontsize=8)
save_figure(fs,'FigS10')
