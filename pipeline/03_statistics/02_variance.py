from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.covers import *
from src.decomposition import *
from src.product_statistics import fixed_pca, scene_means
CLASSES = OLDCL[:2] + ['Grassland', 'Cropland'] + OLDCL[3:]
BOUT = CURRENT
records = []

def out(name, q):
    q.to_csv(BOUT / name, index=False, float_format='%.17g')

def counts(d, name, key='P'):
    for cl, g in d.groupby(key):
        records.append(dict(estimate=name, cover=cl, n_pixel_dates=len(g), n_pixels=len(g[['site_id', 'x', 'y']].drop_duplicates()) if {'x', 'y'} <= set(g) else np.nan, n_scenes=g.event_id.nunique() if 'event_id' in g else g.date.nunique(), n_sites=g.site_id.nunique()))
rr = pd.read_parquet(PREP / 'raster_reference.parquet')
assert rr.new_fold.gt(0).all()
rr = mapcover(rr)
rr = rr[gate30(rr)].reset_index(drop=True)
counts(rr, 'Fig7c enlarged references')
rows, share = calculate(rr, rr[['ref_' + t for t in NAMES]].to_numpy(), 'P', 'expanded_reference')
out('variance_split.csv', pd.DataFrame(rows))
m = pd.read_parquet(PREP / 'temporal_metadata.parquet')
m.date = pd.to_datetime(m.date)
m['doy'] = m.date.dt.dayofyear
z = np.load(PREP / 'temporal_matrices.npz')
oldm = m.copy()
m = mapcover(m)
k = gate30(m)
Y = z['Y'][k]
P = z['P'][k]
m = m[k].reset_index(drop=True)
counts(m, 'evaluation split >=30')
pc = np.load(REFERENCE_PCA)
project = lambda a: (a - pc['mean']) / pc['sd'] @ pc['loadings'][:, :3]
rows, share = calculate(m, np.c_[Y, project(Y)], 'P', 'evaluation')
out('variance_evaluation_split.csv', pd.DataFrame(rows))
stability = []
for tag, sub in [('all', rr), ('May_September', rr[pd.to_datetime(rr.date).dt.month.between(5, 9)])]:
    g = sub.groupby(['site_id', 'P', 'year', 'event_id'], sort=True).agg(n_pixels=('site_id', 'size'), **{p: (p, 'mean') for p in ['ref_PC1', 'ref_PC2', 'ref_PC3']}).reset_index()
    A = g[['ref_PC1', 'ref_PC2', 'ref_PC3']].to_numpy()
    ww = g.n_pixels.to_numpy()
    ss = np.sort(g.site_id.unique())
    W = weights(ss)
    cc = np.searchsorted(ss, g.site_id)
    agg = lambda a, c, n: np.stack([np.bincount(c, weights=a[:, j], minlength=n) for j in range(a.shape[1])], 1)

    def gm(keys):
        c = pd.factorize(pd.MultiIndex.from_frame(g[keys]), sort=True)[0]
        n = np.bincount(c, weights=ww)
        return agg(A * ww[:, None], c, len(n))[c] / n[c, None]
    st = gm(['site_id', 'P'])
    yr = gm(['site_id', 'P', 'year'])
    den = W @ np.bincount(cc, weights=ww, minlength=len(ss))
    rawsum = lambda a: W @ agg(a * ww[:, None], cc, len(ss)) / den[:, None]
    mu = rawsum(A)
    spatial = rawsum(st * st) - mu * mu
    temporal = rawsum((yr - st) ** 2) + rawsum((A - yr) ** 2)
    stability += statrows(temporal / spatial, len(ss), dict(sub_item=tag, n_pixels=len(sub), n_scenes=sub.event_id.nunique()), ['PC1', 'PC2', 'PC3'], 'temporal_over_between_group_variance')
out('stability_split.csv', pd.DataFrame(stability))
print('B variance/stability done', flush=True)
