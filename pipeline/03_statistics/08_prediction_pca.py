from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.pca import *

def summary(v):
    return dict(estimate=float(v[0]), ci_low=float(np.nanquantile(v[1:], 0.025)), ci_high=float(np.nanquantile(v[1:], 0.975)), defined_draws=int(np.isfinite(v[1:]).sum()))

def gate(m):
    allow = pd.read_csv(DEVELOPMENT_EVENTS)
    assert set(m.event_id) <= set(allow.event_id)
    return m

def save(name, d):
    d.to_csv(CURRENT / name, index=False, float_format='%.17g')
m = gate(pd.read_parquet(CACHE / 'temporal_MLP_metadata.parquet'))
z = np.load(CACHE / 'temporal_MLP.npz')
Y = z['Y']
P = z['P']
assert Y.shape == P.shape == (48656, 20) and m.event_id.nunique() == 419 and (m.site_id.nunique() == 37)
fixed = np.load(REFERENCE_PCA)
mu = fixed['mean']
sd = fixed['sd']
ref = fixed['loadings']
assert np.allclose(mu, Y.mean(0)) and np.allclose(sd, Y.std(0))
ss = np.sort(m.site_id.unique())
W = weights(ss)
cc = np.searchsorted(ss, m.site_id)
eigens = {}
rows = []
loads = []
for source, a in [('References', Y), ('MLP predictions', P)]:
    C = covdraw((a - mu) / sd, cc, W)
    ev, U = np.linalg.eigh(C)
    ev = ev[:, ::-1]
    U = U[:, :, ::-1]
    for j in range(20):
        U[0, :, j] *= 1 if U[0, :, j] @ ref[:, j] >= 0 else -1
        U[1:, :, j] *= np.where(U[1:, :, j] @ U[0, :, j] >= 0, 1, -1)[:, None]
    eigens[source] = (ev, U)
    for j in range(3):
        rows.append(dict(source=source, metric='variance_share', PC=j + 1, **summary(ev[:, j] / ev.sum(1))))
        for i, t in enumerate(ORDER):
            loads.append(dict(source=source, trait=t, PC=j + 1, **summary(U[:, i, j])))
    rows.append(dict(source=source, metric='participation_ratio', PC=0, **summary(ev.sum(1) ** 2 / (ev ** 2).sum(1))))
print('PCA done', flush=True)
old = pd.read_csv(FROZEN / 'Fig3/Fig3_b.csv')
for j in range(3):
    q = old[old.quantity.eq('loading') & old.PC.eq(j + 1)].set_index('trait').loc[ORDER]
    assert np.allclose(eigens['References'][1][0, :, j], q.estimate, atol=1e-10)
    cong = abs(np.einsum('bi,bi->b', eigens['References'][1][:, :, j], eigens['MLP predictions'][1][:, :, j]))
    rows.append(dict(source='MLP predictions vs references', metric='Tucker_congruence', PC=j + 1, **summary(cong)))
save('pca_metrics.csv', pd.DataFrame(rows))
save('pca_loadings.csv', pd.DataFrame(loads))
np.savez_compressed(CURRENT / 'pca_bootstrap.npz', **{k.replace(' ', '_') + '_eigenvalues': v[0] for k, v in eigens.items()})
