from src.bootstrap import *
OLDCL=['Evergreen needleleaf forest','Broadleaf and mixed forest','Grassland and cropland','Other','Tree cover, type unknown']
def mapcover(d):
 d=d.copy()
 for sid,ix in d.groupby('site_id').groups.items():
  z=np.load(ES/f'frame/site_{sid}.npz');wc=z['landcover'][d.loc[ix,'y'].to_numpy(int),d.loc[ix,'x'].to_numpy(int)]
  if 'P' in d:
   old=d.loc[ix,'P'];mask=old.eq(OLDCL[2]).to_numpy();assert np.isin(wc[mask],[30,40]).all()
   d.loc[np.asarray(ix)[mask],'P']=np.where(wc[mask]==30,'Grassland','Cropland')
 return d

def gate30(d,key='P'):
 n=d.groupby(['event_id',key]).size();return (pd.MultiIndex.from_frame(d[['event_id',key]]).map(n).to_numpy()>=30)
