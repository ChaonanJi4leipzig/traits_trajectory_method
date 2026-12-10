from src.bootstrap import *
NAMES=ORDER+['PC1','PC2','PC3']
CLASSES=['Evergreen needleleaf forest','Broadleaf and mixed forest','Grassland','Cropland','Other','Tree cover, type unknown']
def means(a,c):
 a=np.asarray(a);a=a[:,None] if a.ndim==1 else a;n=np.bincount(c);s=np.stack([np.bincount(c,weights=a[:,j],minlength=len(n)) for j in range(a.shape[1])],1);return s/n[:,None]

def eligible(dates,year):return (dates<pd.Timestamp(year,1,1)-pd.Timedelta(days=43))|(dates>=pd.Timestamp(year+1,1,1)+pd.Timedelta(days=43))

def nulls(meta,y,kind='N1_30',exclude_year=None):
 ec,evs=pd.factorize(meta.event_id,sort=True);em=means(y,ec);n=np.bincount(ec);ev=meta.drop_duplicates('event_id').set_index('event_id').loc[evs].copy();b=np.full_like(em,np.nan)
 for i,r in enumerate(ev.itertuples()):
  use=ev.site_id.eq(r.site_id)&eligible(ev.date,int(r.year))
  if exclude_year is not None:use &= eligible(ev.date,int(exclude_year))
  if kind.startswith('N1_'):
   dd=abs(ev.doy-r.doy);use &= np.minimum(dd,366-dd)<=int(kind.split('_')[1])
  if kind=='N1h':
   dd=ev.loc[use];d=np.sort(dd.doy.unique());span=366-np.max(np.diff(np.r_[d,d[0]+366])) if len(d)>1 else 0
   if len(dd)<6 or dd.date.dt.month.nunique()<4 or span<120:continue
   order=2 if len(dd)>=12 and dd.date.dt.month.nunique()>=8 else 1
   def design(d):
    a=2*np.pi*np.asarray(d)/365.2425;return np.column_stack([np.ones(len(a))]+[f(k*a) for k in range(1,order+1) for f in (np.cos,np.sin)])
   w=np.sqrt(n[use]);beta=np.linalg.lstsq(design(dd.doy)*w[:,None],em[use]*w[:,None],rcond=None)[0];b[i]=design([r.doy])@beta
  elif use.any():b[i]=np.average(em[use],axis=0,weights=n[use])
 return b[ec]

def components(meta,a):
 sc=pd.factorize(meta.site_id,sort=True)[0];yc=pd.factorize(pd.MultiIndex.from_frame(meta[['site_id','year']]),sort=True)[0];ec=pd.factorize(meta.event_id,sort=True)[0]
 s=means(a,sc)[sc];yr=means(a,yc)[yc];ev=means(a,ec)[ec]
 return {'site':s,'year':yr-s,'date':ev-yr,'pixel':a-ev,'legacy_date':ev-s}
def groupmean(m,a,keys):
    c=pd.factorize(pd.MultiIndex.from_frame(m[keys]),sort=True)[0]
    return means(a,c)[c]
def calculate(m,A,label,population,details=False):
    sites=np.sort(m.site_id.unique());W=weights(sites);sc=np.searchsorted(sites,m.site_id);ns=len(sites)
    n=np.bincount(sc,minlength=ns);den=(W@n)[:,None]
    sums=lambda v:np.stack([np.bincount(sc,weights=v[:,j],minlength=ns) for j in range(v.shape[1])],1)
    # All conditional means inherit pixel counts, exactly as original components.
    st=groupmean(m,A,[label,'site_id']);yr=groupmean(m,A,[label,'site_id','year']);ev=groupmean(m,A,[label,'event_id']);scene=groupmean(m,A,['event_id'])
    with np.errstate(divide='ignore',invalid='ignore'):
        mu=W@sums(A)/den;total=W@sums(A*A)/den-mu*mu
        spatial=W@sums(st*st)/den-mu*mu
        class_second=np.zeros_like(total)
        for cover in CLASSES:
            ix=m[label].eq(cover).to_numpy();nn=np.bincount(sc[ix],minlength=ns);cn=(W@nn)[:,None]
            ss=np.stack([np.bincount(sc[ix],weights=A[ix,j],minlength=ns) for j in range(A.shape[1])],1)
            sx=(W@ss).astype(float)
            class_second+=np.divide(sx*sx,cn,out=np.zeros_like(sx),where=cn>0)/den
        between=np.maximum(0,class_second-mu*mu)
        values={'class':between,'site_within_class':np.maximum(0,spatial-between),'year':W@sums((yr-st)**2)/den,'date':W@sums((ev-yr)**2)/den,'within_scene_class':W@sums((A-ev)**2)/den}
        assert np.allclose(sum(values.values()),total,atol=1e-8),np.max(abs(sum(values.values())-total))
        values['within_scene_between_class_diagnostic']=W@sums((ev-scene)**2)/den
        rows=[]
        for level,v in values.items():
            base=dict(label=label,population=population,level=level,additive=level!='within_scene_between_class_diagnostic',n_rows=len(m),n_scenes=m.event_id.nunique())
            rows+=statrows(v,ns,base,NAMES,'variance')
            rows+=statrows(v/total,ns,base,NAMES,'total_share')
        share=between/spatial
        rows+=statrows(share,ns,dict(label=label,population=population,level='class_of_spatial',additive=False,n_rows=len(m)),NAMES,'spatial_share')
        contrast=share[:,20]-share[:,21]
        rows+=statrows(contrast,ns,dict(label=label,population=population,level='PC1_minus_PC2',additive=False),['PC1-PC2'],'spatial_share_contrast')
    return (values,total,spatial,rows) if details else (rows,share)