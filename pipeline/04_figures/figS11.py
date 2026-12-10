from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.plotting import *
CLASSES=['Needleleaf forest','Broadleaf forest','Grassland','Cropland','Other cover','Tree cover of unresolved leaf type']
COLORS.update(Grassland='#EE7733',Cropland='#332288');SHAPES.update(Grassland='s',Cropland='X')
def class_handles(cs=None):return [Line2D([],[],ls='',marker=SHAPES[c],color=COLORS[c],ms=3.4,label=c) for c in (CLASSES[:4] if cs is None else cs)]
# SI11: same group estimator and deviations, with split classes.
d=read(CURRENT/'pc2_pairs_split.csv');stats=read(CURRENT/'pc2_agreement_split.csv');f=figure(105)
for i,panelname in enumerate(['a','b']):
 letter(f,2+98*i,2,panelname,True);st=stats[stats.panel.eq(panelname)].iloc[0];label(f,18+98*i,2,f'Mean group r = {st.estimate:.2f} [{st.ci_low:.2f}, {st.ci_high:.2f}]')
 label(f,18+98*i,6,f'{st.n_points:.0f} points · {st.n_siteyear_classes:.0f} groups · {st.n_sites:.0f} sites')
 a=axes(f,18+98*i,16,66,54);q=d[d.panel.eq(panelname)]
 for cl,g in q.groupby('land_cover'):a.scatter(g.reference_PC2_deviation,g.product_PC2_deviation,s=6,color=COLORS[cl],marker=SHAPES[cl],alpha=.55,lw=0)
 ext=np.r_[q.reference_PC2_deviation,q.product_PC2_deviation];span=(ext.min()-.2,ext.max()+.2);a.plot(span,span,color='#555555',ls='--',lw=.6,zorder=0);a.set(xlim=span,ylim=span,xlabel='References: PC2 deviation',ylabel='Reconstruction PC2 deviation',xticks=[-3,-1,1,3] if not i else [-1,0,1,2],yticks=[-3,-1,1,3] if not i else [-1,0,1,2])
 if i:legend(a,class_handles([CLASSES[4]])+[Line2D([],[],ls='--',color='#555555',label='1:1')],loc='upper left')
figlegend(f,class_handles(CLASSES[:4]+[CLASSES[5]]),18,83,ncol=2)
save_figure(f,'FigS11')
