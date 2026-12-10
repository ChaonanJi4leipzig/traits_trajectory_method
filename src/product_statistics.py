from src.decomposition import *
def fixed_pca(d):
 z=np.load(REFERENCE_PCA);return ((d[ORDER].to_numpy('f8')-z['mean'])/z['sd'])@z['loadings'][:,:3]

def scene_means(d):
 if 'target_event_id' in d:
  d=d.copy();d['date']=pd.to_datetime(d.target_event_id.str.split(':',n=1).str[1])
  d=d.groupby(['pixel_id','site_id','year','land_cover','target_event_id']).agg(date=('date','first'),**{t:(t,'mean') for t in ['LAI','Chl','PC1','PC2','PC3']}).reset_index()
 k=['site_id','year','date','land_cover'];q=d.groupby(k).agg(**{t:(t,'mean') for t in ['LAI','Chl','PC1','PC2','PC3']},n_pixels=('pixel_id','nunique')).reset_index();q=q[q.n_pixels>=30].copy();q['doy']=pd.to_datetime(q.date).dt.dayofyear;q['bin']=(q.doy-1)//14;q['month']=pd.to_datetime(q.date).dt.month;return q
