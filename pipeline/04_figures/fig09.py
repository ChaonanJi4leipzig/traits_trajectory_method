from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.panels import *
from src.checks import *
AX['Fig8']=spring_panels()
# Fig9: only spring curves plus four broadleaf lag estimates.
f9=figure(139);letter(f9,2,2,'a');letter(f9,2,76,'b')
for j in range(2):
 a=move('Fig8',10+j,f9,18+93*j,20,66,42,'Fig9a frozen spring curves')
 if j==0:nolegend(a)
figlegend(f9,[Line2D([],[],color=CURVE_COLORS['LAI'],label='LAI reconstruction'),Line2D([],[],color=CURVE_COLORS['Chl'],ls='--',label='Chl reconstruction'),Line2D([],[],ls='',marker='o',mfc='white',mec='#333333',ms=3,label='References'),Patch(fc='#BBBBBB',alpha=.4,label='95% interval')],18,2,ncol=4)
a=axes(f9,78,86,105,38)
lag=read(FROZEN/'audit_data/Fig8d_display_lags.csv');broad=lag[lag.land_cover.eq('Broadleaf forest')].set_index('definition')
defs=['references: all groups','references: dense groups','reconstruction: 14-day series, all groups','reconstruction: reference dates only, all groups']
rows=['References, all groups','References, dense groups','Reconstruction, 14-day series','Reconstruction, reference dates only']
for i,key in enumerate(defs):
 r=broad.loc[key];y=3-i;col=COLORS['Broadleaf forest'];lo,hi=max(0,r.ci_low),min(30,r.ci_high)
 a.hlines(y,lo,hi,color=col,lw=.6);a.plot(r.estimate,y,marker='o' if i<2 else 's',ms=3.4,mfc='white' if i<2 else col,mec=col)
 a.text(r.estimate+.8,y+.14,f'{r.estimate:.1f}',va='bottom')
 if r.ci_low<0 or r.ci_high>30:
  edge=0 if r.ci_low<0 else 30;step=1 if edge==0 else -1;a.annotate('',xy=(edge,y),xytext=(edge+step,y),arrowprops=dict(arrowstyle='-|>',lw=.6,color=col))
a.set(yticks=[3,2,1,0],yticklabels=rows,ylim=(-.5,3.8),xlim=(0,30),xticks=[0,10,20,30],xlabel='Lag of chlorophyll behind LAI (days)');a.tick_params(axis='y',length=0);a.axvline(0,color='#AAAAAA',ls='--',lw=.4,zorder=0)
a.spines['left'].set_visible(False)
check_values('Fig9b estimates',[l.get_xdata()[0] for l in a.lines if len(l.get_xdata())==1],broad.loc[defs].estimate,str(FROZEN/'audit_data/Fig8d_display_lags.csv'))
check_values('Fig9b intervals',[c.get_segments()[0][:,0] for c in a.collections],broad.loc[defs][['ci_low','ci_high']],str(FROZEN/'audit_data/Fig8d_display_lags.csv'))
save_figure(f9,'Fig9')
