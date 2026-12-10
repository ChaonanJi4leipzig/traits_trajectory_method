from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.style import *
from PIL import Image
ASSETS=DATA/'intermediate/workflow'
import json, csv, re, itertools, hashlib, shutil
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt, font_manager
from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch, Circle, Arc
from matplotlib.path import Path as MPath
from matplotlib.ft2font import FT2Font
from PIL import Image
D = json.loads((ASSETS/'display_source.json').read_text())
C = D['historical_palette']
GC = dict(zip(['Structure','Pigments','Water','Carbon fractions','Nutrients'],
              ['#2E9E6B','#E08A1E','#2C7FB8','#8E5A9B','#B24A5A']))
font_manager.fontManager.ttflist=[v for v in font_manager.fontManager.ttflist if v.name!='Arial']
for f in (ASSETS/'fonts').glob('*.TTF'):
    font_manager.fontManager.addfont(str(f))
fallback = ASSETS/'fonts/FreeSans.ttf'
assert fallback.exists()
font_manager.fontManager.addfont(str(fallback))
assert 0x207B in FT2Font(str(fallback)).get_charmap()
mpl.rcParams.update({'font.family':['Arial','FreeSans'], 'font.size':7.5,
    'axes.labelsize':9, 'axes.titlesize':9, 'xtick.labelsize':8, 'ytick.labelsize':8,
    'legend.fontsize':8, 'legend.frameon':False, 'pdf.fonttype':42, 'ps.fonttype':42,
    'svg.fonttype':'none', 'text.color':C['text'], 'hatch.linewidth':.35,
    'axes.unicode_minus':True, 'figure.facecolor':'white', 'savefig.facecolor':'white',
    'savefig.bbox':None, 'text.usetex':False})
W,H = 190.,180.
# Retain the historical coordinate grid while exporting an exact fixed 190 × 180 mm page.
GW,GH = 160.,153.
fig = plt.figure(figsize=(W/25.4,H/25.4), dpi=200)
ax = fig.add_axes([0,0,1,1]); ax.set(xlim=(0,GW),ylim=(GH,0)); ax.axis('off')
TEXT=[]; BOXES=[]; ARROWS=[]; IMAGES=[]; DATA=[]
def record(kind,item,value='',**kw):
    DATA.append(dict(kind=kind,item=str(item),value=value,**kw))
def txt(x,y,s,size=7.5,weight='normal',color=None,ha='left',owner=None,va='center'):
    o=ax.text(x,y,str(s),fontsize=size,fontweight=weight,color=color or C['text'],
              ha=ha,va=va,linespacing=1.10,zorder=20)
    TEXT.append(dict(obj=o,label=str(s),owner=owner))
    record('figure_label',s,x=x,y=y,font_pt=size)
    return o
def line(points,color=None,lw=.6,**kw):
    xx,yy=zip(*points)
    return ax.plot(xx,yy,color=color or C['hairline'],lw=lw,zorder=5,**kw)[0]
def box(key,x,y,w,h,fc='white',ec='none',lw=.5,container=False,rounded=0,**kw):
    if rounded:
        o=FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={rounded}',fc=fc,ec=ec,lw=lw,**kw)
    else:
        o=Rectangle((x,y),w,h,fc=fc,ec=ec,lw=lw,**kw)
    ax.add_patch(o); BOXES.append(dict(key=key,obj=o,container=container));return o

def card(key,x,y,w,h,fc='white'):
    return box(key,x,y,w,h,fc,container=True,rounded=1,zorder=1)
def circle(key,x,y,r,fc,container=False,**kw):
    o=Circle((x,y),r,fc=fc,ec='none',**kw);ax.add_patch(o)
    BOXES.append(dict(key=key,obj=o,container=container));return o

def arrow(points,color=None,lw=.7,external=False):
    path=MPath(points,[MPath.MOVETO]+[MPath.LINETO]*(len(points)-1))
    o=FancyArrowPatch(path=path,arrowstyle='-|>',mutation_scale=6 if external else 4.5,
                     lw=1.4 if external else lw,color=color or '#4A4A4A',
                     capstyle='round',joinstyle='round',zorder=7)
    ax.add_patch(o);ARROWS.append(dict(obj=o,points=points));return o

def stage(n,x,y,w,h,fc,title):
    box(f'stage{n}',x,y,w,h,fc,container=True,rounded=2,zorder=0)
    circle(f'number{n}',x+4,y+4.4,2.25,[C['enmap'],C['s2'],C['models'],C['evaluation']][n-1],True,zorder=3)
    txt(x+4,y+4.4,n,10.5,'bold','white','center',owner=f'number{n}')
    txt(x+8,y+4.4,title,11 if n!=2 else 10.1,'bold')

def image_chip(name,x,y,w,h):
    a=np.asarray(Image.open(ASSETS/name))
    ax.imshow(a,extent=[x,x+w,y+h,y],interpolation='nearest',zorder=4,aspect='auto')
    # Invisible QA boundary is independently tested against all labels.
    o=Rectangle((x,y),w,h,fc='none',ec='none');ax.add_patch(o)
    IMAGES.append(dict(key=name,obj=o,container=False))
    record('historical_embedded_image',name,sha256=hashlib.sha256((ASSETS/name).read_bytes()).hexdigest())

def text_width(s,size=7.5,weight='normal'):
    prop=font_manager.FontProperties(family=['Arial','FreeSans'],size=size,weight=weight)
    return fig.canvas.get_renderer().get_text_width_height_descent(s,prop,False)[0]/fig.dpi*25.4/(W/GW)

def pale(col):
    rgb=np.array(mpl.colors.to_rgb(col));return tuple(.13*rgb+.87)

stage(1,0,0,96,58,C['enmap_tint'],'Observations and reference')
stage(2,100,0,60,58,C['s2_tint'],'One sample: inputs and targets')
stage(3,0,62,160,39,C['models_tint'],'Models and validation')
stage(4,0,105,160,48,C['evaluation_tint'],'Four-level evaluation')
arrow([(96,29),(100,29)],external=True)
arrow([(130,58),(130,62)],external=True)
arrow([(80,101),(80,105)],external=True)

# 1. Historical imagery and spectral/reference chain; five consistent trait colours.
card('observations',1,8.5,94,48.5)
txt(3,11.7,'EnMAP L2A',9,'bold',C['enmap'])
for d in [2,1]:box(f'enmap_layer{d}',4+d*.8,17+d*.8,13,13,C['enmap_tint'],C['enmap'],.4,zorder=3)
image_chip('enmap_historical.png',4,17,13,13)
for j in range(1,15):
    line([(4+j*13/15,17),(4+j*13/15,30)],'white',.12,alpha=.55)
    line([(4,17+j*13/15),(17,17+j*13/15)],'white',.12,alpha=.55)
txt(3,33,'30 m · 224 bands',7.5,color=C['enmap'])
arrow([(18.5,23),(21,23)],C['enmap'])
wave=np.array(D['spectrum']['wavelength_nm']);vv=np.array([np.nan if v is None else v for v in D['spectrum']['reflectance']])
order=np.argsort(wave);wave=wave[order];vv=vv[order]
sx,sy,sw,sh=23,17,17,12
line([(sx,sy),(sx,sy+sh),(sx+sw,sy+sh)],C['enmap'],.5)
px=sx+(wave-400)/(2500-400)*sw
py=sy+sh-vv/(np.nanmax(vv)*1.12)*sh
ax.plot(px,py,color=C['enmap'],lw=.65,zorder=6)
txt(31.5,11.7,'Reflectance',9,color=C['enmap'],ha='center')
for val,ha in [(500,'left'),(2500,'right')]:txt(sx+(val-400)/2100*sw,31.5,val,8,ha=ha)
txt(31.3,31.5,'nm',8,color=C['secondary'],ha='center')
arrow([(40.5,23),(42,23)],C['enmap'])
card('ptm',42.5,16,13,15,C['enmap_tint'])
txt(49,19,'PTM',9,'bold',C['enmap'],'center',owner='ptm')
line([(44,22),(46,24),(48,22),(50,24),(52,22),(54,24)],C['enmap'],.65)
txt(49,26.8,'Cherif et al.',7.5,ha='center',owner='ptm')
txt(49,29.3,'2023',7.5,ha='center',owner='ptm')
arrow([(55.5,23),(57.5,23)],C['enmap'])
for i,g in enumerate(D['trait_groups']):
    gy=11.4+i*6.6;col=GC[g['name']]
    txt(58,gy,g['name'],9,color=col)
    widths=np.array([text_width(s)+1.15 for s in g['traits']])
    spare=35.5-.45*(len(widths)-1)-widths.sum()
    assert spare>=0,(g['name'],spare)
    widths+=spare/len(widths)
    cursor=58.
    for label,wi in zip(g['traits'],widths):
        key='trait_'+label
        box(key,cursor,gy+1.9,wi,3.15,pale(col),col,.35,rounded=.25,zorder=3)
        txt(cursor+wi/2,gy+3.475,label,7.5,ha='center',owner=key)
        record('trait_group',label,g['name'],group_colour=col)
        cursor+=wi+.45
    line([(57.4,gy+1.9),(56.9,gy+1.9),(56.9,gy+5.05),(57.4,gy+5.05)],col,.35)
txt(58,44.6,'20 trait references',9,'bold',C['enmap'])
# Scale break and footprint occupy a dedicated area away from the trait grid.
fx,fy,fw=27,34.8,4.8
box('background_footprint',fx-1,fy-1,fw+2,fw+2,'none',C['soil'],.5,linestyle=(0,(3,2)),zorder=4)
box('enmap_footprint',fx,fy,fw,fw,C['s2_tint'],C['enmap'],.65,zorder=4)
for i in [1,2]:
    line([(fx+i*fw/3,fy),(fx+i*fw/3,fy+fw)],C['s2'],.35)
    line([(fx,fy+i*fw/3),(fx+fw,fy+i*fw/3)],C['s2'],.35)
line([(fx+2*fw/3,fy),(fx+2*fw/3,fy+fw)],C['soil'],.65,ls=(0,(2,2)))
line([(fx,fy+2*fw/3),(fx+fw,fy+2*fw/3)],C['soil'],.65,ls=(0,(2,2)))
for dx in [0,1]:line([(fx+fw+.2+dx,fy+fw),(fx+fw+.7+dx,fy+fw-1.2)],C['soil'],.7)
txt(35,34.7,'300 m background',7.5,color=C['soil'])
txt(35,38.,'30 / 10 / 20 m',7.5,color=C['secondary'])
txt(3,40.,'Sentinel-2 L2A',9,'bold',C['s2'])
# The historical SVG raster already contains the five native-resolution time tiles.
image_chip('sentinel2_stack_historical.png',3.175,41.96,14.69,13.674)
for j in range(4):
    box('s2_tile_edge'+str(j),3+(4-j)*.8,44-(4-j)*.55,11.5,11.5,'none','white',.4,zorder=6)
box('s2_front_edge',3,44,11.5,11.5,'none','white',.4,zorder=6)
txt(18.5,50.,'10/20 m',7.5,color=C['s2'])
txt(18.5,53.,'10 bands',7.5,color=C['s2'])
from datetime import datetime
TL=D['timeline'];tx,tw,by=31.5,59.5,47.4
start=datetime(TL['year'],1,1);end=datetime(TL['year']+1,1,1)
def dtmap(s):return tx+(datetime.fromisoformat(s)-start).days/(end-start).days*tw
txt(tx,42.6,f"{TL['site_code']} · {TL['year']}",9,'bold',C['s2'])
line([(tx,by),(tx+tw,by)],C['hairline'],.5)
for d in TL['sentinel2_dates']:circle('s2_date_'+d,dtmap(d),by,.32,C['s2'],zorder=6)
for d in TL['enmap_dates']:line([(dtmap(d),by-1.2),(dtmap(d),by+1)],C['enmap'],.7)
for m,l in [(1,'Jan'),(7,'Jul'),(12,'Dec')]:txt(dtmap(f"{TL['year']}-{m:02d}-15"),50.,l,8,color=C['secondary'],ha='center')
zx,zw,zy=31.5,59.5,52.2
for j,(lo,hi,col) in enumerate([(-21,-7,C['s2_tint']),(-7,7,'#BFD5E9'),(7,21,C['s2_tint'])]):
    box('window'+str(j),zx+(lo+21)/42*zw,zy,(hi-lo)/42*zw,3.6,col,container=True,zorder=3)
txt(zx+zw/6,zy+1.8,'7–21 days',7.5,ha='center',color=C['s2'],owner='window0')
txt(zx+zw/2,zy+1.8,'within ±7 days',7.5,ha='center',color=C['s2'],owner='window1')
line([(zx+zw/2,zy-.4),(zx+zw/2,zy+.4)],C['enmap'],.7)
line([(zx+zw/2,zy+3.2),(zx+zw/2,zy+4.)],C['enmap'],.7)
line([(dtmap(TL['target_date']),by+1),(67.5,by+1),(67.5,51.2),(zx+zw/2,51.7)],C['hairline'],.35,ls=(0,(2,2)))

# 2. Input proportions are exact; a slim target card replaces the former funnel.
txt(103,8.2,'1 EnMAP pixel × 1 date',8.5,color=C['s2'])
card('inputs',101,10.3,58,31.)
txt(103,13.,'Inputs X',9,'bold')
txt(157,13.,'804 inputs',9,'bold',C['s2'],'right')
counts=[305,409,90];cols=[C['s2'],'#24517D',C['soil']]
barx,bary,barw=104,17,52
cum=barx
for i,(count,col) in enumerate(zip(counts,cols)):
    ww=barw*count/804;box('inputbar'+str(i),cum,bary,ww,3.4,col,zorder=3)
    txt(cum+ww/2,23.,count,8.5,'bold',col,'center');cum+=ww
for i,(cx,label) in enumerate(zip([111.,131.,151.],['Spatial','Temporal','Soil'])):
    txt(cx,27.,label,9,'bold',ha='center')
    if i==0:
        for a,b in itertools.product(range(2),repeat=2):box(f'cell{a}{b}',cx-1.8+a*2.,30.3+b*1.6,1.4,1.2,C['s2_tint'],C['s2'],.3,zorder=4)
    elif i==1:
        line([(cx-3,31.7),(cx+3,31.7)],C['s2'],.6)
        for j in range(3):circle('temporal'+str(j),cx-3+j*3,31.7,.35,C['s2'],zorder=6)
    else:
        for j in range(3):box('soil'+str(j),cx-2,30.4+j*1.1,4,.6,C['soil'],zorder=4)
    txt(cx,37.,['Cells +\nbackground','Scenes +\nsummaries','SoilGrids\ncontext'][i],7.5,color=C['secondary'],ha='center')
card('targets',101,42.5,58,14.5)
box('targetbar',104,44,52,3.8,C['enmap_tint'],container=True,zorder=3)
txt(130,45.9,'Targets Y: 20 traits',9,'bold',C['enmap'],'center',owner='targetbar')
traitcols=[GC[g['name']] for g in D['trait_groups'] for _ in g['traits']]
for j,col in enumerate(traitcols):box('targetchip'+str(j),104+j*2.6,50.4,2.1,3.8,pale(col),col,.4,zorder=4)

# 3. Only names and the original model pictograms appear in the left card.
card('models',1,69,95,28)
for j,(x,name,col) in enumerate(zip([3,26,49,72],['PLSR','XGBoost','MLP','Transformer'],C['families'])):
    card('model_'+name,x,70,22,26,'#F8FAFA')
    box('stripe_'+name,x,70,22,1,col,zorder=3)
    txt(x+11,74.5,name,9,'bold',col,'center',owner='model_'+name)
    # Vertically expand the historical glyph into space released by the removed text.
    def gy(y):return 80+(y-77)*1.75
    def iline(pp,c=col,lw=.65,**kw):return line([(xx,gy(yy)) for xx,yy in pp],c,lw,**kw)
    def ibox(key,xx,yy,w,h,fc=col,ec='none',lw=.5):
        return box(name+key,xx,gy(yy),w,h*1.75,fc,ec,lw,zorder=5)
    def icircle(key,xx,yy,r=.65):return circle(name+key,xx,gy(yy),r,col,zorder=6)
    if j==0:
        for q in range(4):ibox('in'+str(q),x+2,77+q*1.5,1.3,.8)
        arrow([(x+4,gy(80)),(x+8,gy(80))],col)
        for q in range(2):ibox('latent'+str(q),x+9,78+q*2.7,2,1.7)
        arrow([(x+12,gy(80)),(x+16,gy(80))],col)
        for q in range(4):ibox('out'+str(q),x+18,77+q*1.5,1.3,.8,C['enmap'])
    elif j==1:
        for q in range(3):
            xx=x+4+q*6
            iline([(xx,77.5),(xx,79),(xx-1.8,81),(xx-1.8,82.5)])
            iline([(xx,79),(xx+1.8,81),(xx+1.8,82.5)])
            for k,(dx,dy) in enumerate([(0,0),(-1.8,4),(1.8,4)]):icircle(str(q)+str(k),xx+dx,77.5+dy)
    elif j==2:
        for kk,(xx,nodes) in enumerate([(x+3,3),(x+8,4),(x+13,3)]):
            for k,yy in enumerate(np.linspace(77.8,83,nodes)):icircle('node'+str(kk)+str(k),xx,yy)
        for xx,nn,nn2 in [(x+3,3,4),(x+8,4,3)]:
            for yy in np.linspace(77.8,83,nn):
                for yy2 in np.linspace(77.8,83,nn2):iline([(xx+.7,yy),(xx+4.3,yy2)],lw=.22,alpha=.5)
        iline([(x+14,80.4),(x+17,80.4),(x+19,78.2)])
        iline([(x+17,80.4),(x+19,82.8)],C['soil'])
        ibox('head1',x+19,77.5,1.5,1.5,C['enmap']);ibox('head2',x+19,82,1.5,1.5,C['soil'])
    else:
        for q in range(5):ibox(str(q),x+2+q*3.3,80,2.3,2.3,C['models_tint'],col,.5)
        ax.add_patch(Arc((x+10,gy(80)),14,6*1.75,theta1=180,theta2=360,color=col,lw=.6,zorder=5))
        iline([(x+18,81),(x+20,78.5)],C['enmap']);iline([(x+18,81),(x+20,83.5)],C['soil'])
        ibox('head1',x+19.5,78,1.5,1.2,C['enmap']);ibox('head2',x+19.5,83,1.5,1.2,C['soil'])
card('validation',98,69,61,28,C['held_tint'])
card('held_year',99,70,28,26.8)
card('held_space',128,70,30,26.8)
txt(113,73.,'Held-out year',9,'bold',ha='center',owner='held_year')
txt(143,73.2,'Held-out spatial\nblocks',9,'bold',ha='center',owner='held_space')
for j,(year,count) in enumerate(zip([2022,2023,2024,2025,2026],[38,45,105,118,132])):
    yy=77+j*2.7
    txt(100,yy+1.15,year,7.5)
    key='yearbar'+str(year);box(key,108,yy,17,2.3,C['held'] if year==2024 else '#E4E5E7',container=True,zorder=4)
    txt(116.5,yy+1.15,count,7.5,ha='center',owner=key)
    if year==2024:
        for xx in [108,122.9]:box('gap'+str(xx),xx,yy,2.1,2.3,C['held_tint'],C['held'],.25,hatch='///',zorder=5)
txt(113,92.4,'43-day gap',8,color=C['held'],ha='center')
# A shared legend sits below both validation drawings, with ample label spacing.
for xx,state,col in [(100,'train','#D4D7DC'),(119,'test',C['held']),(138,'buffer',C['held_tint'])]:
    box('legend_'+state,xx,94.6,2.,1.4,col,'#CDA88F' if state=='buffer' else 'none',.25,
        hatch='///' if state=='buffer' else None,zorder=4)
    txt(xx+2.7,95.3,state,7.5)
gridx,gridy,cell=131.5,77.7,1.95
for b in D['spatial_crop']['blocks']:
    state=b['assignment'];fc={'test':C['held'],'buffer':C['held_tint'],'train':'#D4D7DC'}[state]
    box(f"spatial{b['row']}{b['col']}",gridx+b['col']*cell,gridy+b['row']*cell,cell,cell,fc,
        '#CDA88F' if state=='buffer' else 'white',.25,hatch='///' if state=='buffer' else None,zorder=4)
line([(145.,78.1),(145.,78.1+cell),(145.7,78.1+cell)],C['evaluation'],.7)
line([(144.3,78.1),(145.7,78.1)],C['evaluation'],.7)
txt(146.1,84.,'600 m',7.5)
txt(80,99.,'Known sites only; transfer to unseen sites not evaluated',7.5,color=C['secondary'],ha='center')

# 4. Same real LAI values and weighted means as the historical draft; no predictions.
card('reference_example',1,111,86,41)
card('result_group',89,111,70,41)
E=D['stage4_example'];scene=E['scenes'];years=E['years'];pixels=E['displayed_pixels']
txt(3,114.6,'LAI · ES-LMa · 2023–2026',9,'bold',C['evaluation'])
plotx,ploty,plotw,ploth=8.,121.,34.,22.
xmin=datetime(2023,1,1);xmax=datetime(2027,1,1)
def xp(d):return plotx+(datetime.fromisoformat(d)-xmin).days/(xmax-xmin).days*plotw
def yp(v):return ploty+ploth-v/7*ploth
line([(plotx,ploty),(plotx,ploty+ploth),(plotx+plotw,ploty+ploth)],C['hairline'],.45)
for tick in [0,7]:txt(plotx-1,yp(tick),tick,8,color=C['secondary'],ha='right')
for row in pixels:
    ax.scatter(xp(row['date']),yp(row['value']),s=.7,color=C['components'][3],alpha=.28,linewidths=0,zorder=4)
for row in years:line([(xp(f"{row['year']}-01-01"),yp(row['mean'])),(xp(f"{row['year']+1}-01-01"),yp(row['mean']))],C['components'][1],1.2)
ax.scatter([xp(r['date']) for r in scene],[yp(r['mean']) for r in scene],s=4,fc=C['components'][2],ec='white',lw=.2,zorder=6)
line([(plotx,yp(E['site_mean'])),(plotx+plotw,yp(E['site_mean']))],C['components'][0],1.)
for year in [2023,2024,2025,2026]:txt(xp(f'{year}-07-01'),146.,'’'+str(year)[2:],8,color=C['secondary'],ha='center')
txt(plotx,118.,'m² m⁻²',8,color=C['secondary'])
levels=['Between sites, descriptive','Differences between years','Differences between dates\nwithin a year','Among pixels within a scene']
baselines=['','Other years at this site','Same season in other years','Scene mean']
for j,(level,base,col,yy) in enumerate(zip(levels,baselines,C['components'],[120.5,127.,135.,143.5])):
    line([(44,yy),(46.5,yy)],col,1.)
    txt(47.5,yy,level,7.5,'bold',C['text'])
    if base:txt(47.5,yy+([0,2.7,4.2,2.7][j]),base,7.5,color=C['secondary'])
    if j==0:lead=[(plotx+plotw,yp(E['site_mean'])),(43,yp(E['site_mean'])),(44,yy)]
    elif j==1:
        r=years[-1];lead=[(xp(f"{r['year']}-06-01"),yp(r['mean'])),(43,yy),(44,yy)]
    elif j==2:
        r=scene[len(scene)//2];lead=[(xp(r['date']),yp(r['mean'])),(43,yy),(44,yy)]
    else:
        r=pixels[-1];lead=[(xp(r['date']),yp(r['value'])),(43,yy),(44,yy)]
    line(lead,col,.35,alpha=.8)
txt(3,150.,'error reduction = 1 − SSE(model) / SSE(baseline)',7.5,color=C['evaluation'])
for j in range(4):
    xx=90+(j%2)*34;yy=113+(j//2)*19.
    card('result'+str(j),xx,yy,33,18.5,'#F6F7F9')
    gx,gy=xx+2,yy+4;col=C['evaluation']
    if j==0:line([(gx,gy+8),(gx+1.8,gy+8),(gx+1.8,gy+5),(gx+3.6,gy+5),(gx+3.6,gy+2),(gx+5.4,gy+2)],col,.8)
    elif j==1:
        for q in range(3):
            line([(gx,gy+q*3),(gx+5,gy+q*3)],col,.6)
            circle('forest'+str(q),gx+2+q*.5,gy+q*3,.65,col,zorder=6)
    elif j==2:
        for ep in [(gx+5,gy+6),(gx+2.5,gy),(gx,gy+7)]:arrow([(gx+2.5,gy+6),ep],col)
    else:
        for q in range(3):
            line([(gx,gy+q*3+1),(gx+.7,gy+q*3+1.7),(gx+1.8,gy+q*3)],col,.7)
            line([(gx+2.8,gy+q*3+.8),(gx+5.4,gy+q*3+.8)],col,.5)
    titles=['Where accuracy\nis lost','Level of variation','Trait axes','What can be used']
    txt(xx+8,yy+3.8,titles[j],9,'bold',owner='result'+str(j))
    descriptions=['Band set, sensor,\ncontext, sample size','Error reduction\nand amplitude kept','In space and time','Trait maps and\ntime series']
    txt(xx+8,yy+[11.1,9.5,8.5,9.5][j],descriptions[j],7.5,owner='result'+str(j))


fig.savefig(WORK/'workflow.pdf',dpi=600,pad_inches=0,metadata={'Title':'Fig. 2','Subject':'INTERIM; paper_candidate=false','Creator':'Python / matplotlib'})
plt.close(fig)
# The accepted workflow includes a nutrient-token reorder and a one-glyph font repair.
# These PDF edits preserve the historical figure geometry exactly.
font_manager.fontManager.ttflist=[v for v in font_manager.fontManager.ttflist if v.name!='Arial']
for p in FONTS.glob('*'):
    if p.suffix.lower()=='.ttf':font_manager.fontManager.addfont(str(p))
src=WORK/'workflow.pdf';before=fitz.open(src);doc=fitz.open(src);page=doc[0]
spans=[s for b in page.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans'] if s['text'] in ORDER[11:]]
assert [s['text'] for s in spans]==['N','P','S','K','Cu','Ca','Mg','Mn','B']
cells={}
drawings=page.get_drawings()
for t in spans:
    shapes=[d for d in drawings if d['type']=='fs' and d['rect'].contains(fitz.Rect(t['bbox'])) and d['rect'].width<20]
    assert len(shapes)==1
    cells[t['text']]=(t,shapes[0])
r=fitz.Rect(194.9,132.05,315.1,143.25)
page.add_redact_annot(r,fill=(1,1,1));page.apply_redactions(images=0,graphics=0,text=0)
font=font_manager.findfont('Arial',fallback_to_default=False)
ft=fitz.Font(fontfile=font);page.insert_font(fontname='FixArial',fontfile=font)
x=cells['N'][1]['rect'].x0;gap=cells['P'][1]['rect'].x0-cells['N'][1]['rect'].x1
boxes=[]
for trait in ORDER[11:]:
    old,shape=cells[trait];oldrect=shape['rect'];rect=fitz.Rect(x,oldrect.y0,x+oldrect.width,oldrect.y1)
    page.draw_rect(rect,color=shape['color'],fill=shape['fill'],width=shape['width'],overlay=True)
    width=ft.text_length(trait,fontsize=7.5);origin=fitz.Point((rect.x0+rect.x1-width)/2,old['origin'][1])
    page.insert_text(origin,trait,fontsize=7.5,fontname='FixArial',color=(34/255,)*3,overlay=True)
    boxes.append(dict(trait=trait,rect=list(rect),origin=list(origin)));x=rect.x1+gap
assert abs(boxes[-1]['rect'][2]-cells['B'][1]['rect'].x1)<.001
out=WORK/'workflow_ordered.pdf';doc.save(out,garbage=4,deflate=True)

src=WORK/'workflow_ordered.pdf'
a=fitz.open(src);doc=fitz.open(src);p=doc[0];sp=[s for b in p.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans'] if 'Arial' not in s['font']]
assert len(sp)==1 and sp[0]['text']=='⁻';s=sp[0];r=fitz.Rect(s['bbox']);p.add_redact_annot(r,fill=(1,1,1));p.apply_redactions(images=0,graphics=0,text=0)
font=font_manager.findfont('Arial',fallback_to_default=False);p.insert_font(fontname='ArialGlyphRepair',fontfile=font);p.insert_text(fitz.Point(s['origin']),'⁻',fontsize=s['size'],fontname='ArialGlyphRepair',color=(.4,.4,.4))
target=FIGURES/'Fig2.pdf';doc.save(target,garbage=4,deflate=True);b=fitz.open(target)
old=a[0].get_pixmap(dpi=400,alpha=False);new=b[0].get_pixmap(dpi=400,alpha=False);aa=np.frombuffer(old.samples,np.uint8).reshape(old.height,old.width,3);bb=np.frombuffer(new.samples,np.uint8).reshape(new.height,new.width,3)
y,x=np.where(np.any(aa!=bb,axis=2));changed=[x.min()*72/400,y.min()*72/400,(x.max()+1)*72/400,(y.max()+1)*72/400];assert fitz.Rect(r.x0-2,r.y0-2,r.x1+2,r.y1+2).contains(fitz.Rect(changed))
assert set(re.findall(r'[-+]?\d+(?:\.\d+)?',a[0].get_text()))==set(re.findall(r'[-+]?\d+(?:\.\d+)?',b[0].get_text()))
Image.fromarray(bb).save(FIGURES/'Fig2.png',dpi=(400,400))

print('Fig2',flush=True)
