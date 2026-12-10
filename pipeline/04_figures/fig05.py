from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.panels import *
AX['Fig4']=level_panels()
# A5 levels as stored, without overall; all four displayed groups.
f=figure(127);panel(f,2,2,'a');panel(f,2,76,'b');figlegend(f,model_handles()+[Line2D([],[],ls='',marker='o',mfc='white',mec=MC['MLP'],ms=4,label='MLP, within cover types')],25,2,ncol=3)
scores=read(FROZEN/'Fig4/Fig4_a.csv');a=axes(f,42,19,140,41)
keys=[('temporal','year'),('temporal','date'),('temporal','pixel'),('spatial','pixel')]
for i,m in enumerate(MODELS):
 q=pd.concat([scores[scores.scope.eq(sc)&scores.component.eq(k)&scores.family.eq(m)] for sc,k in keys]);points(a,q,np.arange(4)+(i-1.5)*.15,model=m)
step=read(DATA/'intermediate/date_cover/steps.csv');r=step[step.step.eq('2_pooled_within_cover')&step.trait.eq('Mean of 20 traits')&step.metric.eq('accuracy')].iloc[0]
a.hlines(1+.36,r.ci_low,r.ci_high,color=MC['MLP'],lw=.7);a.plot(r.estimate,1+.36,marker='o',ms=4,mfc='white',mec=MC['MLP'])
a.set(yticks=range(4),yticklabels=['Between years','Between dates','Within scenes\n(held-out years)','Within scenes\n(spatial blocks)'],ylim=(3.6,-.6),xlim=(-.05,1),xlabel='Accuracy',xticks=[0,.25,.5,.75,1]);zero(a)
for j in range(2):move('Fig4',6+j,f,25+87*j,85,68,31,'Fig5b')
label(f,100,122,'Correlation, r',ha='center',fontsize=9)
save_figure(f,'Fig5')
