from src.style import *
AX={}
def signature(a):
 h=hashlib.sha256()
 for l in a.lines:
  h.update(repr((np.asarray(l.get_xdata()).tolist(),np.asarray(l.get_ydata()).tolist(),l.get_color(),l.get_marker(),l.get_markersize(),l.get_markerfacecolor(),l.get_markeredgecolor())).encode())
 for c in a.collections:
  h.update(repr((np.asarray(c.get_offsets()).tolist(),[p.vertices.tolist() for p in c.get_paths()],c.get_facecolors().tolist(),c.get_edgecolors().tolist())).encode())
 for p in a.patches:
  h.update(repr(((p._path_original.vertices if type(p).__name__=='FancyArrowPatch' and p._path_original is not None else p.get_path().vertices).tolist(),p.get_facecolor(),p.get_edgecolor())).encode())
 return h.hexdigest()

def move(key,index,f,x,y,w,h,tag):
 a=AX[key][index];before=signature(a)
 lims=(a.get_xlim(),a.get_ylim());oldfig=a.figure
 a.remove()
 # Keep existing transData / transAxes and view limits; Axes.set_figure would reset them.
 a.figure=f;a.bbox._transform=f.transSubfigure;a.bbox.set_children(a._position,f.transSubfigure);a.bbox.invalidate()
 for artist in a.findobj():artist.figure=f
 f.add_axes(a)
 if not hasattr(f,'_source_figures'):f._source_figures=[]
 f._source_figures.append(oldfig)
 assert (a.get_xlim(),a.get_ylim())==lims
 H=f.get_size_inches()[1]*25.4;a.set_position([x/190,(H-y-h)/H,w/190,h/H])
 # Reparenting preserves all marks; only geometry changes.
 assert signature(a)==before
 return a

def nolegend(a):
 for l in list(a.get_children()):
  if isinstance(l,Legend):l.remove()

def panel(f,x,y,s):letter(f,x,y,s)

def figlegend(f,handles,x,y,ncol=1,**kw):
 H=f.get_size_inches()[1]*25.4
 opts=dict(loc='upper left',bbox_to_anchor=(x/190,1-y/H),ncol=ncol,frameon=False,borderaxespad=0,handlelength=1,handletextpad=.4,columnspacing=.8,labelspacing=.3);opts.update(kw)
 return f.legend(handles=handles,**opts)

def save_figure(f,name,dpi=400):
    for t in f.findobj(Text):
        if t.get_text():t.set_text(clean(t.get_text()))
    for a in f.axes:
        a.xaxis.set_minor_locator(mpl.ticker.NullLocator());a.yaxis.set_minor_locator(mpl.ticker.NullLocator())
    for ext,drawdpi in [('pdf',600 if dpi==600 else 72),('png',dpi)]:
        for sf in getattr(f,'_source_figures',[]):sf.set_dpi(drawdpi)
        f.savefig(FIGURES/f'{name}.{ext}',dpi=drawdpi)
    print(name,flush=True)
def relocate(a,f,x,y,w,h,tag='panel'):
    AX['temporary']={0:a}
    return move('temporary',0,f,x,y,w,h,tag)
def finish(f,item,frames=None,caption=''):
    save_figure(f,item,600)
