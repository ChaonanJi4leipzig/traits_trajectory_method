from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.panels import *
AX['Fig5']=input_panels()
# A3
f=figure(148);panel(f,2,2,'a');panel(f,2,77,'b')
move('Fig5',0,f,15,12,104,48,'Fig3a spectrum');move('Fig5',1,f,142,12,43,48,'Fig3a agreement')
d=read(FROZEN/'Fig5/Fig5_b.csv');q=d[d.table.eq('ladder')&d.family.eq('MLP')&d.component.eq('total')].set_index('arm').loc[['A1','A2','A3']]
v=np.r_[1,q.estimate];lo=np.r_[1,q.seed_min];hi=np.r_[1,q.seed_max]
a=axes(f,20,85,162,39)
for i in range(4):
 a.hlines(v[i],i-.29,i+.29,color=MC['MLP'],lw=2)
 if i<3:a.plot([i+.29,i+.5,i+.5,i+.71],[v[i],v[i],v[i+1],v[i+1]],color=MC['MLP'],lw=.8)
 a.errorbar(i,v[i],yerr=[[v[i]-lo[i]],[hi[i]-v[i]]],fmt='o',ms=3,color=MC['MLP'],capsize=2,lw=.7)
 if i<3:a.text(i+.5,(v[i]+v[i+1])/2,f'{v[i+1]-v[i]:+.3f}',ha='center',va='center',bbox=dict(fc='white',ec='none',pad=1))
a.text(3,v[3]+.07,f'{v[3]:.3f}',ha='center')
a.set(xlim=(-.5,3.5),ylim=(0,1.1),yticks=[0,.5,1],ylabel='R²',xticks=range(4),xticklabels=['EnMAP\nspectrum','EnMAP resampled to\nSentinel-2 bands','Observed single-date\nSentinel-2','Sentinel-2 with temporal,\nspatial and soil inputs'])
save_figure(f,'Fig3')
