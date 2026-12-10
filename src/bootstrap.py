from src.runtime import *
import numpy as np,pandas as pd,json,warnings
from scipy.stats import theilslopes,spearmanr
import pyarrow as pa
pa.set_cpu_count(1);pa.set_io_thread_count(1)
B=BOOTSTRAP_DRAWS
ORDER=['LAI', 'LMA', 'Chl', 'Car', 'Anthocyanin', 'EWT', 'C', 'NSC', 'Lignin', 'Cellulose', 'Fibre', 'N', 'P', 'K', 'S', 'Ca', 'Mg', 'B', 'Cu', 'Mn']
def weights(sites):
    n=len(sites)
    return np.vstack([np.ones(n,int),np.random.default_rng(SEED).multinomial(n,np.ones(n)/n,size=B)])

def ci(v,nsite):
    v=np.asarray(v);point=v[0];nn=np.isfinite(v[1:]).sum(axis=0)
    low,high=np.nanquantile(v[1:],[.025,.975],axis=0)
    low=np.where((nn>=950)&(nsite>=3),low,np.nan);high=np.where((nn>=950)&(nsite>=3),high,np.nan)
    return point,low,high,nn

def statrows(v,nsite,base,traits,metric):
    v=np.asarray(v);v=v[:,None] if v.ndim==1 else v
    e,l,h,n=ci(v,nsite)
    return [dict(**base,trait=t,metric=metric,estimate=e[j],ci_low=l[j],ci_high=h[j],defined_draws=n[j],n_sites=nsite) for j,t in enumerate(traits)]

def pair_metrics(q,x='reference_anomaly',y='prediction_anomaly',sites=None,W=None):
    q=q.dropna(subset=[x,y]).copy()
    if sites is None:sites=np.sort(q.site_id.unique())
    if W is None:W=weights(sites)
    out=np.full((B+1,3),np.nan)
    if not len(q):return out
    xv=q[x].to_numpy();yv=q[y].to_numpy();ix=np.searchsorted(sites,q.site_id)
    for b,w in enumerate(W[:,ix]):
        ids=np.repeat(np.arange(len(q)),w.astype(int));xx=xv[ids];yy=yv[ids]
        if len(xx)<2 or np.ptp(xx)==0:continue
        out[b]=[theilslopes(yy,xx).slope,spearmanr(xx,yy).statistic,np.mean(np.sign(xx)==np.sign(yy))]
    return out
