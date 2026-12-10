from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.panels import *
from src.checks import *
AX['Fig8']=time_series_panels();AX['Fig9']=anomaly_panel()
ORIG_CLASSES=CLASSES.copy();CLASSES=['Needleleaf forest','Broadleaf forest','Grassland','Cropland','Other cover','Tree cover of unresolved leaf type']
COLORS.update(Grassland='#EE7733',Cropland='#332288');SHAPES.update(Grassland='s',Cropland='X')
MAP.update({'Evergreen needleleaf forest':'Needleleaf forest','Broadleaf and mixed forest':'Broadleaf forest','Other':'Other cover','Tree cover, type unknown':'Tree cover of unresolved leaf type'})
def class_handles(cs=None):
 return [Line2D([],[],ls='',marker=SHAPES[c],color=COLORS[c],ms=3.4,label=c) for c in (CLASSES[:4] if cs is None else cs)]
amp=read(CURRENT/'amplitude_split.csv')
original_amp=read(V11/'Fig7_panel_c.csv')
combined=pd.concat([original_amp[original_amp.land_cover.isin(CLASSES[:2])&original_amp.population.eq('pure')],amp],ignore_index=True)
def amplitude_axes(a,trait):
 a.clear()
 for k,cl in enumerate(CLASSES[:4]):
  for src,off in [('reference',-.14),('reconstruction',.08)]:
   z=combined[combined.trait.eq(trait)&combined.land_cover.eq(cl)&combined.source.eq(src)]
   if not len(z):continue
   rr=z.iloc[0]
   if not np.isfinite(rr.estimate):continue
   a.vlines(k+off,rr.ci_low,rr.ci_high,color=COLORS[cl],lw=.6)
   a.plot(k+off,rr.estimate,marker=SHAPES[cl],ms=3.4,mfc='white' if src=='reference' or rr.get('n_sites',10)<3 else COLORS[cl],mec=COLORS[cl],mew=.7)
 a.set(xlim=(-.55,3.55),xticks=range(4),xticklabels=['Needleleaf','Broadleaf','Grassland','Cropland'])
 if trait=='PC2':a.set(ylim=(0,5),yticks=[0,2,4],ylabel='PC2 amplitude')
 elif trait=='LAI':a.set(ylim=(0,3.1),yticks=[0,1,2,3],ylabel='LAI amplitude (m² m⁻²)')
 else:a.set(ylim=(0,24),yticks=[0,10,20],ylabel='Chl amplitude (µg cm⁻²)')
ampfig=figure(228)
for j,t in [(8,'LAI'),(9,'Chl')]:
 AX['Fig8'][j]=axes(ampfig,17,120,51,30);amplitude_axes(AX['Fig8'][j],t)
# Relabel the unchanged 646-pixel example honestly; both classes are present.

# Fig6: compact time series, followed immediately by the support comparison.
f=figure(230);panel(f,2,1.3,'a');panel(f,2,102.8,'b')
for j in range(3):
 for twin in range(2):
  a=move('Fig8',1+2*j+twin,f,25,12+28*j,137,16,'Fig6a')
  if j==0:nolegend(a)
figlegend(f,[Line2D([],[],color='#333333',label='14-day MLP product (median)'),Patch(fc='#BBBBBB',alpha=.4,label='Interquartile range'),Line2D([],[],ls='',marker='o',mfc='white',mec='#333333',ms=3,label='References')],25,1.3,ncol=3)
shared=read(DATA/'intermediate/support/figure_inputs/fig8c_same_sites_dates.csv')
for j,trait in enumerate(['LAI','Chl']):
 a=move('Fig8',8+j,f,25+88*j,117,66,23,'Fig6b original '+trait);nolegend(a)
 # Preserve original all-support values and styling; shift reconstruction horizontally
 # to make the specified ref-all, ref-shared, rec-all, rec-shared order explicit.
 for line in a.lines:
  xx=np.asarray(line.get_xdata(),dtype=float);line.set_xdata(xx+.02)
 for col in a.collections:
  if isinstance(col,mpl.collections.LineCollection):
   segs=[]
   for seg in col.get_segments():
    seg=seg.copy();seg[:,0]+=.02;segs.append(seg)
   col.set_segments(segs)
 for k,cl in enumerate(CLASSES[:2]):
  for src,off in [('reference',-.02),('reconstruction',.28)]:
   q=shared[shared.quantity.eq('seasonal_amplitude')&shared.trait.eq(trait)&shared.land_cover.eq(cl)&shared.source.eq(src)].iloc[0]
   a.vlines(k+off,q.ci_low,q.ci_high,color=COLORS[cl],lw=.6)
   a.plot(k+off,q.value,marker=SHAPES[cl],ms=4.6,mfc='white' if src=='reference' else COLORS[cl],mec='#222222',mew=.85,zorder=5)
 a.set_xlim(-.55,3.55)
figlegend(f,[Line2D([],[],ls='',marker='o',mfc='white',mec='#777777',mew=.7,ms=3.4,label='References, all sites and dates'),Line2D([],[],ls='',marker='o',mfc='#777777',mec='#777777',mew=.7,ms=3.4,label='Reconstruction, all sites and dates'),Line2D([],[],ls='',marker='o',mfc='white',mec='#222222',mew=.85,ms=4.6,label='References, shared sites and 14-day windows'),Line2D([],[],ls='',marker='o',mfc='#777777',mec='#222222',mew=.85,ms=4.6,label='Reconstruction, shared sites and 14-day windows')],25,102.8,ncol=2)

f6=f
scatter=move('Fig9',2,f6,25,163,64.5,57,'Fig6c merged frozen scatter')
nolegend(scatter)
for t in list(scatter.texts):
 if t.get_text():t.remove()
merged_stats=read(V10/'anomaly_statistics.csv')
merged_stats=merged_stats[merged_stats.label.eq('P')&merged_stats.trait.eq('LAI')&merged_stats.subset.eq('all')].set_index('metric')
r=merged_stats.loc['Theil_Sen_slope'];assert f'{r.estimate:.2f} [{r.ci_low:.2f}, {r.ci_high:.2f}]'=='0.74 [0.64, 0.83]'
scatter.text(.98,.025,'0.74 [0.64, 0.83]',transform=scatter.transAxes,ha='right',va='bottom')
letter(f6,2,153,'c')
figlegend(f6,class_handles(ORIG_CLASSES[:4]),109,166,ncol=1)
figlegend(f6,[Line2D([],[],ls='--',color='#888888',label='1:1'),Line2D([],[],color='#222222',label='Theil–Sen fit')],109,199,ncol=1)
qm=read(FROZEN/'Fig9/Fig9_b.csv');qm.land_cover=qm.land_cover.replace(MAP)
for co,cl in zip(scatter.collections,[c for c in ORIG_CLASSES[:4] if c in qm.land_cover.unique()]):
 co.set_offsets(qm[qm.land_cover.eq(cl)][['display_x','display_y']].to_numpy())
 check_values('Fig6c merged '+cl,co.get_offsets(),qm[qm.land_cover.eq(cl)][['display_x','display_y']].to_numpy(),str(FROZEN/'Fig9/Fig9_b.csv'))
fit=read(FROZEN/'Fig9/display_fit.csv').iloc[0]
check_values('Fig6c merged fit',scatter.lines[-1].get_ydata(),fit.intercept+fit.slope*np.asarray(scatter.lines[-1].get_xdata()),str(FROZEN/'Fig9/display_fit.csv'))
ts=read(FROZEN/'audit_data/Fig8b_series.csv')
for j,sid in enumerate([15,56,6]):
 for twin,trait in enumerate(['LAI','Chl']):
  aa=f6.axes[j*2+twin];q=ts[ts.site_id.eq(sid)&ts.trait.eq(trait)]
  for line,src in zip(aa.lines,['reconstruction','reference']):
   z=q[q.source.eq(src)].sort_values('date');check_values('Fig6a '+str(sid)+' '+trait+' '+src,line.get_ydata(),z['median'],str(FROZEN/'audit_data/Fig8b_series.csv'))
for aa,trait in zip(f6.axes[6:8],['LAI','Chl']):
 expected=[]
 for cl in CLASSES[:4]:
  for src in ['reference','reconstruction']:expected.append(combined[combined.trait.eq(trait)&combined.land_cover.eq(cl)&combined.source.eq(src)].estimate.iloc[0])
 for cl in CLASSES[:2]:
  for src in ['reference','reconstruction']:expected.append(shared[shared.quantity.eq('seasonal_amplitude')&shared.trait.eq(trait)&shared.land_cover.eq(cl)&shared.source.eq(src)].value.iloc[0])
 check_values('Fig6b '+trait,[float(np.asarray(l.get_ydata())[0]) for l in aa.lines],expected,'frozen forest amplitude + amplitude_split.csv + fig8c_same_sites_dates.csv')
save_figure(f6,'Fig6')
