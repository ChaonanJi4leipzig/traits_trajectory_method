from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.panels import *
from src.checks import *
AX['Fig3']=reference_panels();AX['Fig6four']=cover_panels()
# Fig7: matched loading panels; c below references, retention below predictions.
f=figure(157);panel(f,2,2,'a');panel(f,99,2,'b');panel(f,2,120,'c')
label(f,21,2,'References',fontsize=9);label(f,115,2,'MLP reconstruction',fontsize=9)
for j in range(3):move('Fig3',1+j,f,21+24*j,13,21,87,'Fig7a')
loads=read(CURRENT/'pca_loadings.csv');metrics=read(CURRENT/'pca_metrics.csv')
for j in range(3):
 a=axes(f,115+24*j,13,21,87);q=loads[loads.source.eq('MLP predictions')&loads.PC.eq(j+1)].set_index('trait').loc[ORDER]
 a.barh(np.arange(20),q.estimate,color=[TC[t] for t in ORDER],height=.62,lw=0);a.hlines(np.arange(20),q.ci_low,q.ci_high,color='#555555',lw=.45)
 rowstyle(a,ORDER,False)
 if j:a.set_yticklabels([])
 a.set(xlim=(-.7,.7),xticks=[-.5,0,.5],xlabel='Loading' if j==1 else '');zero(a)
 v=metrics[metrics.source.eq('MLP predictions')&metrics.metric.eq('variance_share')&metrics.PC.eq(j+1)].estimate.iloc[0];heading(a,f'PC{j+1} ({v:.1%})')
figlegend(f,[Patch(fc=c,label=g) for g,c in GC.items()]+[Line2D([],[],color='#555555',label='95% interval')],18,111,ncol=6)
f7=f
merged_share=AX['Fig6four'][3]
ac=relocate(merged_share,f7,21,125,76,17,'Fig7c merged stored share')
ac.set_title('',loc='left');ac.set_xlabel('Cover type share among site-level\ncover-type means (%)')
land=read(NEW_SI/'TableS6.csv');land=land[land.population.eq('Enlarged references')&land.denominator.eq('Among site-level cover-type means')].set_index('axis').loc[['PC1','PC2','PC3']]
check_values('Fig7c merged',[l.get_xdata()[0] for l in ac.lines],land.estimate,str(NEW_SI/'TableS6.csv'))
check_values('Fig7c merged intervals',[c.get_segments()[0][:,0] for c in ac.collections],land[['ci_low','ci_high']],str(NEW_SI/'TableS6.csv'))
refloads=read(FROZEN/'Fig3/Fig3_b.csv')
for j in range(3):
 zr=refloads[refloads.quantity.eq('loading')&refloads.PC.eq(j+1)].set_index('trait').loc[ORDER]
 check_values('Fig7a PC'+str(j+1),[p.get_width() for p in f7.axes[j].patches],zr.estimate,str(FROZEN/'Fig3/Fig3_b.csv'))
 check_values('Fig7a PC'+str(j+1)+' intervals',[seg[:,0] for seg in f7.axes[j].collections[0].get_segments()],zr[['ci_low','ci_high']],str(FROZEN/'Fig3/Fig3_b.csv'))
 z=loads[loads.source.eq('MLP predictions')&loads.PC.eq(j+1)].set_index('trait').loc[ORDER]
 check_values('Fig7b PC'+str(j+1),[p.get_width() for p in f7.axes[3+j].patches],z.estimate,str(CURRENT/'pca_loadings.csv'))
save_figure(f7,'Fig7')
