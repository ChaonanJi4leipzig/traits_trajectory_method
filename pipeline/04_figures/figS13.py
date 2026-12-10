from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.plotting import *
mpl.rcParams.update({'font.size':7.5,'axes.labelsize':8,'axes.titlesize':8,'xtick.labelsize':7.5,'ytick.labelsize':7.5,'legend.fontsize':7.5})
def s14():
    d=read(NEW_SI/'FigS14.csv');q=d[d.kind.isin(['class_thinning_summary','class_full_sample'])].copy();q['k']=q.k.astype(str).str.replace('.0','',regex=False);f=figure(100,w=90);a=axes(f,17,15,68,70)
    for j,cl in enumerate(CLASSES[:2]):
        z=q[q.land_cover.eq(cl)].set_index('k').loc[['3','4','5','all']];x=np.arange(4)+(j-.5)*.10
        a.errorbar(x,z.estimate,yerr=[z.estimate-z.ci_low,z.ci_high-z.estimate],fmt=SHAPES[cl]+'-',ms=3,mfc='white',color=COLORS[cl],lw=.7,label=cl);a.axhline(z.loc['all','estimate'],color=COLORS[cl],ls='--',lw=.6)
    a.set(xticks=range(4),xticklabels=['3','4','5','All'],yticks=[-30,-10,10,30],xlabel='Number of spring reference dates',ylabel='Chlorophyll − LAI spring lag (days)');legend(a,loc='upper right')
    save_figure(f,'FigS13',600)

s14()
