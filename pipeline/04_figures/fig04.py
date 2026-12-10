from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.panels import *
AX['Fig6four']=cover_panels()
styles=[('Needleleaf forest','#228833','^'),('Broadleaf forest','#CCBB44','o'),('Grassland','#EE7733','s'),('Cropland','#332288','X')]
# A4: four metric axes in a; b and c align in second row.
d=read(CURRENT/'accuracy20.csv');names=['Mean20']+ORDER;yy=np.arange(21)
orig=tab(source(3),'accuracy');qa=d[d.panel.eq('a')&d.metric.eq('R2')&d.trait.ne('Mean20')].merge(orig[['scope','family','trait','r2']],left_on=['scope','model','trait'],right_on=['scope','family','trait']);assert len(qa)==160 and np.max(abs(qa.estimate-qa.r2))<1e-10, 'Run fix_a_stats.py: Fig4a must use frozen seed-wise mean'
styles=[('Needleleaf forest','#228833','^'),('Broadleaf forest','#CCBB44','o'),('Grassland','#EE7733','s'),('Cropland','#332288','X')]
f=figure(230);panel(f,2,2,'a');panel(f,2,113,'b');panel(f,121,113,'c')
figlegend(f,model_handles(),31,2,ncol=4)
for j,(scope,metric) in enumerate([(s,k) for s in ['temporal','spatial'] for k in ['R2','nRMSE']]):
 a=axes(f,31+39*j,19,35,78)
 for i,m in enumerate(MODELS):
  q=d[d.panel.eq('a')&d.scope.eq(scope)&d.metric.eq(metric)&d.model.eq(m)].set_index('trait').loc[names]
  points(a,q,yy+(i-1.5)*.18,model=m)
 rowstyle(a,names)
 a.set_yticklabels(['Mean of 20 traits']+ORDER if j==0 else [])
 a.set(xlim=(-.15,1) if metric=='R2' else (0,.6),xticks=[0,.4,.8] if metric=='R2' else [0,.25,.5],xlabel='R²' if metric=='R2' else 'nRMSE')
 heading(a,('Held-out years' if scope=='temporal' else 'Spatial blocks')+'\n'+('R²' if metric=='R2' else 'nRMSE'));zero(a)
figlegend(f,[Patch(fc=c,label=g) for g,c in GC.items()],28,106,ncol=5)
figlegend(f,[Line2D([],[],ls='',marker=mk,color=c,ms=3,label=cl) for cl,c,mk in styles],25,113,ncol=2)
for j,(scope,metric) in enumerate([(s,k) for s in ['temporal','spatial'] for k in ['R2','nRMSE']]):
 a=axes(f,25+25*j,135,21,79)
 for i,(cl,c,mk) in enumerate(styles):
  q=d[d.panel.eq('b')&d.scope.eq(scope)&d.metric.eq(metric)&d.cover.eq(cl)].set_index('trait').loc[names];points(a,q,yy+(i-1.5)*.18,color=c,marker=mk)
 rowstyle(a,names)
 a.set_yticklabels(['Mean20']+ORDER if j==0 else [])
 a.set(xlim=(-.25,1) if metric=='R2' else (0,.8),xticks=[0,.4,.8] if metric=='R2' else [0,.3,.6],xlabel='R²' if metric=='R2' else 'nRMSE')
 heading(a,('Years' if scope=='temporal' else 'Blocks'));zero(a)
for j in range(2):
 a=move('Fig6four',4+j,f,141+27*j,135,21,79,'Fig4c');nolegend(a)
 if j:a.set_yticklabels([])
 a.set_xlabel('R²');heading(a,['Years','Blocks'][j])
figlegend(f,[Line2D([],[],ls='',marker='o',mfc='white',mec='#222222',ms=3,label='Scene mean removed'),Line2D([],[],ls='',marker='o',color='#222222',ms=3,label='Cover-type mean removed')],130,118,ncol=1)
save_figure(f,'Fig4')
