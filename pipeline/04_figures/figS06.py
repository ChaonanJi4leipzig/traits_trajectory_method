from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.plotting import *
mpl.rcParams.update({'font.size':7.5,'axes.labelsize':8,'axes.titlesize':8,'xtick.labelsize':7.5,'ytick.labelsize':7.5,'legend.fontsize':7.5})
def s8():
    d=old(18);q=d[d.data_table.eq('FigS18')].copy();q.model=q.model.replace({'XGB':'XGBoost','TRF':'Transformer'});f=figure(157);a=axes(f,28,13,157,129)
    for i,m in enumerate(MODELS):
        z=q[q.model.eq(m)].set_index('trait').reindex(ORDER);a.plot(z.first_persistent_winning_bin_median_gap,np.arange(20)+(i-1.5)*.18,ls='',marker=FM[m],color=MC[m],ms=3)
    rowstyle(a,ORDER);a.set(xlim=(0,105),xticks=[0,25,50,75,100],xlabel='Nearest-reference scene gap at crossover (days)');legend(a,model_handles(),loc='upper right',ncol=2)
    save_figure(f,'FigS6',600)

s8()
