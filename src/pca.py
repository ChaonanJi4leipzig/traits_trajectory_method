from src.bootstrap import *
def weights(sites):
 n=len(sites);return np.vstack([np.ones(n,int),np.random.default_rng(SEED).multinomial(n,np.full(n,1/n),size=B)])

def summary(v):
 v=np.asarray(v);a=v[1:];a=a[np.isfinite(a)];lo,hi=np.quantile(a,[.025,.975]) if len(a) else [np.nan,np.nan]
 return dict(estimate=float(v[0]),ci_low=float(lo),ci_high=float(hi),defined_draws=len(a),bootstrap_seed=SEED,bootstrap_draws=B)

def agg(a,c,n):
 a=np.asarray(a);return np.stack([np.bincount(c,weights=a[:,j],minlength=n) for j in range(a.shape[1])],1)

def covdraw(a,c,W,w=None):
 w=np.ones(len(a)) if w is None else np.asarray(w);ns=W.shape[1]
 n=np.bincount(c,weights=w,minlength=ns);sx=agg(a*w[:,None],c,ns);xx=np.zeros((ns,a.shape[1],a.shape[1]))
 for s in range(ns):
  take=c==s;xx[s]=a[take].T@(a[take]*w[take,None])
 mass=W@n;mu=(W@sx)/mass[:,None]
 return np.einsum('bs,sij->bij',W,xx)/mass[:,None,None]-mu[:,:,None]*mu[:,None,:]
