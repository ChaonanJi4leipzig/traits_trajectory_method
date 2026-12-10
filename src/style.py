from src.runtime import *
import json, hashlib, re, ast, shutil
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt, font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle, Polygon
from matplotlib.text import Text
from matplotlib.transforms import Bbox
from matplotlib.legend import Legend
from matplotlib import dates as mdates

import fitz
for p in FONTS.glob('*'):
    if p.suffix.lower()=='.ttf':font_manager.fontManager.addfont(str(p))
font_manager.fontManager.ttflist=[v for v in font_manager.fontManager.ttflist if v.name!='Arial' or Path(v.fname).is_relative_to(FONTS)]
assert font_manager.findfont('Arial',fallback_to_default=False)
mpl.rcParams.update({'font.family':'Arial','font.size':8,'axes.labelsize':9,'axes.titlesize':9,'figure.titlesize':9,
 'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'legend.frameon':False,'axes.spines.top':False,
 'axes.spines.right':False,'axes.linewidth':.5,'xtick.direction':'out','ytick.direction':'out',
 'xtick.major.size':2,'ytick.major.size':2,'xtick.major.pad':2,'ytick.major.pad':2,'axes.labelpad':3,
 'axes.titlepad':3,'pdf.fonttype':42,'ps.fonttype':42,'axes.unicode_minus':True,'figure.facecolor':'white',
 'savefig.facecolor':'white','savefig.bbox':None,'lines.linewidth':.7})
ORDER=['LAI','LMA','Chl','Car','Anthocyanin','EWT','C','NSC','Lignin','Cellulose','Fibre','N','P','K','S','Ca','Mg','B','Cu','Mn']
TRAITS=ORDER
GROUPS={'Structure':ORDER[:2],'Pigments':ORDER[2:5],'Water':ORDER[5:6],'Carbon fractions':ORDER[6:11],'Nutrients':ORDER[11:]}
GC=dict(zip(GROUPS,['#2E9E6B','#E08A1E','#2C7FB8','#8E5A9B','#B24A5A']))
TC={t:GC[g] for g,ts in GROUPS.items() for t in ts}
CLASSES=['Needleleaf forest','Broadleaf forest','Grassland and cropland','Other cover','Tree cover of unresolved leaf type']
COLORS=dict(zip(CLASSES,['#228833','#CCBB44','#EE7733','#AA3377','#777777']))
SHAPES=dict(zip(CLASSES,['^','o','s','D','p']))
MAP={c.lower():c for c in CLASSES}
MAP.update(dict(zip(['ENF','Broadleaf & mixed forest','Broadleaf and mixed forest','Grassland & cropland','Grassland + cropland','Other non-forest','Evergreen needleleaf forest','Other','Tree cover, type unknown','Unresolved tree cover'],[CLASSES[0],CLASSES[1],CLASSES[1],CLASSES[2],CLASSES[2],CLASSES[3],CLASSES[0],CLASSES[3],CLASSES[4],CLASSES[4]])))
MODELS=['PLSR','XGBoost','MLP','Transformer']
FM=dict(zip(MODELS,['s','^','o','D']))
MC=dict(zip(MODELS,['#7F7F7F','#E69F00','#0072B2','#009E73']))
PC_COLORS=['#666666','#009E73','#0072B2']
LEVEL_COLORS=dict(zip(['site','year','date','pixel'],['#243B53','#4F8B87','#C6AA70','#D8CBC3']))
PARTITION_COLORS={'class':'#8F8073','site_within_class':LEVEL_COLORS['site'],'year':LEVEL_COLORS['year'],'date':LEVEL_COLORS['date'],'within_scene_class':LEVEL_COLORS['pixel']}
SI_FINAL_MAP={1:1,2:2,3:3,5:4,6:5,7:6,8:7,9:8,10:9,15:10,11:11,13:12,14:13}
CURVE_COLORS={'LAI':'#284D70','Chl':'#9C3D54'}
FULL='LAI, leaf area index; LMA, leaf mass per area; Chl, chlorophyll; Car, carotenoids; Anthocyanin, anthocyanins; EWT, equivalent water thickness; C, carbon; NSC, non-structural carbohydrates; Lignin, lignin; Cellulose, cellulose; Fibre, fibre; N, nitrogen; P, phosphorus; K, potassium; S, sulfur; Ca, calcium; Mg, magnesium; B, boron; Cu, copper; Mn, manganese.'

def read(p,**kw):
    p=Path(p)
    assert not any(v in str(p).lower() for v in ['fold0','lockbox'])
    return pd.read_csv(p,low_memory=False,**kw)
def source(n):
    d=read(V10/f'Fig{n}_source.csv')
    if 'land_cover' in d:d.land_cover=d.land_cover.replace(MAP)
    return d
def old(n):return read(OLD_SI/f'FigS{n}_plotting_data.csv')
def tab(d,name):return d[d.table.eq(name)].dropna(axis=1,how='all').copy()

def figure(h,w=190):return plt.figure(figsize=(w/25.4,h/25.4),dpi=150)

def axes(f,x,y,w,h,**kw):
    W,H=f.get_size_inches()*25.4
    return f.add_axes([x/W,(H-y-h)/H,w/W,h/H],**kw)

def label(f,x,y,s,**kw):
    W,H=f.get_size_inches()*25.4
    return f.text(x/W,1-y/H,s,va='top',**kw)

def letter(f,x,y,s,si=False,size=10):return label(f,x,y,'('+s+')' if si else s,fontweight='bold',fontsize=size)

def heading(a,s):return a.set_title(s,loc='left',pad=4,fontweight='normal')

def legend(a,handles=None,loc='best',ncol=1,**kw):
    opts=dict(frameon=False,borderpad=.15,labelspacing=.25,handlelength=1,handletextpad=.4,columnspacing=.8)
    opts.update(kw)
    return a.legend(handles=handles,loc=loc,ncol=ncol,**opts)

def model_handles():return [Line2D([],[],ls='',marker=FM[m],color=MC[m],ms=3.4,label=m) for m in MODELS]

def class_handles(cs=CLASSES[:3]):return [Line2D([],[],ls='',marker=SHAPES[c],color=COLORS[c],ms=3.4,label=c) for c in cs]

def rowstyle(a,names,shade=True):
    a.set(yticks=np.arange(len(names)),yticklabels=names,ylim=(len(names)-.4,-.6))
    a.tick_params(axis='y',length=0)
    if shade:
        for i,t in enumerate(names):
            p=a.axhspan(i-.5,i+.5,color=TC.get(t,'#777777'),alpha=.075,lw=0,zorder=-8);p._container=True

def points(a,q,yy,model=None,color=None,marker='o',filled=True):
    c=color or MC[model];m=FM[model] if model else marker
    a.hlines(yy,q.ci_low,q.ci_high,color=c,lw=.55,zorder=2)
    a.plot(q.estimate,yy,ls='',marker=m,ms=3.3,mfc=c if filled else 'white',mec=c,mew=.6,zorder=3)

def zero(a):a.axvline(0,color='#AAAAAA',ls='--',lw=.4,zorder=-4)

def clean(s):
    for a,b in [('Over time within sites','Between dates within sites'),('Over time','Between dates'),('MLP predictions','MLP reconstruction'),('Land cover','Cover type'),('skill','accuracy'),('Skill','Accuracy'),('stratum-years','group-years'),('strata','site-cover-type groups'),('stratum','group'),('predicted / reference','reconstruction / references'),('95 %','95%'),('Ref.','References'),('Rec.','Reconstruction')]:s=s.replace(a,b)
    s=s.replace(' (–)','').replace('; –)',')').replace(' (dimensionless)','').replace(' (ratio)','').replace(' (score)','')
    return re.sub(r'(\d) %',r'\1%',s)
