from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.plotting import *
mpl.rcParams.update({'font.size':7.5,'axes.labelsize':8,'axes.titlesize':8,'xtick.labelsize':7.5,'ytick.labelsize':7.5,'legend.fontsize':7.5})
def s6():
    d=old(10);p=d.pivot(index='trait',columns='quantity',values='r2_leave_event_out').loc[ORDER];f=figure(132);a=axes(f,27,9,142,107)
    im=a.pcolormesh(np.arange(len(p.columns)+1)-.5,np.arange(21)-.5,p.to_numpy(),vmin=0,vmax=max(.5,p.max().max()),cmap='Blues',shading='flat',edgecolors='none',rasterized=False)
    a.set(xlim=(-.5,len(p.columns)-.5),ylim=(19.5,-.5))
    a.set(yticks=np.arange(20),yticklabels=ORDER,xticks=np.arange(len(p.columns)),xticklabels=p.columns,xlabel='Single Sentinel-2 band or index',ylabel='');a.tick_params(axis='x',labelrotation=90);a.tick_params(axis='both',length=0)
    cb=axes(f,175,9,3,107);cbar=f.colorbar(im,cax=cb);cbar.set_ticks([0,.1,.2,.3,.4]);cbar.set_label('Leave-scene-out R² (–)')
    for collection in cb.collections:collection.set_rasterized(False)
    save_figure(f,'FigS4',600)

s6()
