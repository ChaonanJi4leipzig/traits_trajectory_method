from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.pca import *
from src.decomposition import components
import hashlib
SOURCES = {}
LEVELS = ['site', 'year', 'date', 'pixel']
CLASSES = ['Needleleaf forest', 'Broadleaf forest', 'Grassland', 'Cropland']
OUT = OUTPUT_ROOT / 'intermediate/level_pca'

def read(p):
    return pd.read_csv(p)

def par(path):
    SOURCES[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return pd.read_parquet(path)

def nz(path, key):
    SOURCES[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return np.load(path)[key]
cache = CACHE
m = par(cache / 'temporal_MLP_metadata.parquet')
Y = nz(cache / 'temporal_MLP.npz', 'Y')
allow = pd.read_csv(DEVELOPMENT_EVENTS)
assert allow.new_role.eq('development').all() and allow.new_fold.gt(0).all()
assert set(m.event_id) <= set(allow.event_id)
assert m.fold.astype(str).eq(m.year.astype(str)).all()
assert len(m) == len(Y) == 48656 and np.isfinite(Y).all()
sites = np.sort(m.site_id.unique())
code = np.searchsorted(sites, m.site_id)
sd = Y.std(0)
overall = covdraw((Y - Y.mean(0)) / sd, code, np.ones((1, len(sites))))
ev, U = np.linalg.eigh(overall[0])
U = U[:, ::-1]
old = read(DATA / 'intermediate/seasonal/Fig7_panel_a.csv')
cy = components(m, Y)
check = []
for lev in LEVELS:
    C = covdraw(cy[lev] / sd, code, np.ones((1, len(sites))))
    e, v = np.linalg.eigh(C[0])
    e = e[::-1]
    v = v[:, ::-1]
    for j in range(3):
        q = old[old.component.eq(lev) & old.PC.eq(j + 1)].iloc[0]
        share = e[j] / e.sum()
        cong = abs(v[:, j] @ U[:, j])
        assert abs(share - q.estimate) < 1e-10
        assert abs(cong - q.congruence) < 1e-10
        check.append(dict(component=lev, PC=j + 1, share=share, stored_share=q.estimate, congruence=cong, stored_congruence=q.congruence))
pd.DataFrame(check).to_csv(OUT / 'all_pixel_reproduction.csv', index=False)
lc = par(DATA / 'intermediate/cover/pixel_class_for_known_pixels.parquet')
m = m.merge(lc[['site_id', 'x', 'y', 'pixel_class', 'purity']], on=['site_id', 'x', 'y'], how='left', sort=False, validate='many_to_one')
assert m.pixel_class.notna().all()
m['P'] = m.pixel_class.replace({'Evergreen needleleaf forest': 'Needleleaf forest', 'Broadleaf and mixed forest': 'Broadleaf forest'})
for sid, ix in m.groupby('site_id').groups.items():
    path = ES / f'frame/site_{sid}.npz'
    wc = nz(path, 'landcover')[m.loc[ix, 'y'].to_numpy(int), m.loc[ix, 'x'].to_numpy(int)]
    mask = m.loc[ix, 'P'].eq('Grassland and cropland').to_numpy()
    assert np.isin(wc[mask], [30, 40]).all()
    m.loc[np.asarray(ix)[mask], 'P'] = np.where(wc[mask] == 30, 'Grassland', 'Cropland')
purity = m.purity.isna() | m.purity.ge(0.6)
n = m.loc[purity].groupby(['event_id', 'P']).size()
keep = purity.to_numpy() & (pd.MultiIndex.from_frame(m[['event_id', 'P']]).map(n).fillna(0).to_numpy() >= 30)
rows = []
support = []
levelsupport = []
draws = {}
for cl in CLASSES:
    ix = keep & m.P.eq(cl).to_numpy()
    meta = m.loc[ix].reset_index(drop=True)
    a = Y[ix]
    ss = np.sort(meta.site_id.unique())
    c = np.searchsorted(ss, meta.site_id)
    W = weights(ss)
    sy = meta[['site_id', 'year']].drop_duplicates()
    scenes = meta.drop_duplicates('event_id')
    supp = dict(cover=cl, pixel_dates=len(meta), pixels=len(meta[['site_id', 'x', 'y']].drop_duplicates()), scenes=meta.event_id.nunique(), sites=len(ss), site_years=len(sy), sites_with_multiple_years=int((sy.groupby('site_id').size() >= 2).sum()), site_years_with_multiple_scenes=int((scenes.groupby(['site_id', 'year']).size() >= 2).sum()), purity_known=int(meta.purity.notna().sum()), purity_missing=int(meta.purity.isna().sum()))
    support.append(supp)
    csd = a.std(0)
    assert np.all(csd > 0)
    C = covdraw((a - a.mean(0)) / csd, c, W)
    ee, own = np.linalg.eigh(C)
    own = own[:, :, ::-1]
    comp = components(meta, a)
    for lev in LEVELS:
        C = covdraw(comp[lev] / csd, c, W)
        e, v = np.linalg.eigh(C)
        e = e[:, ::-1]
        v = v[:, :, ::-1]
        ranks = (e > np.maximum(e[:, 0:1], 1e-30) * 1e-10).sum(1)
        reason = ''
        if lev == 'site' and len(ss) < 3:
            reason = 'fewer than three sites'
        elif lev == 'year' and len(sy) - len(ss) < 3:
            reason = 'fewer than three independent site-year contrasts'
        elif lev == 'date' and len(scenes) - len(sy) < 3:
            reason = 'fewer than three independent scene contrasts'
        elif lev == 'pixel' and len(meta) - len(scenes) < 3:
            reason = 'fewer than three within-scene contrasts'
        levelsupport.append(dict(**supp, component=lev, covariance_rank=int(ranks[0]), omitted=bool(reason), reason=reason))
        for j in range(3):
            omit = bool(reason) or ranks[0] < j + 1
            vals = e[:, j] / e.sum(1)
            valid = ranks >= j + 1
            vals = np.where(valid, vals, np.nan)
            owncong = abs(np.sum(v[:, :, j] * own[:, :, j], axis=1))
            commoncong = abs(v[0, :, j] @ U[:, j])
            rows.append(dict(cover=cl, component=lev, PC=j + 1, **summary(vals), congruence_all_pixel_overall=float(commoncong), congruence_own_overall=float(owncong[0]), own_congruence_ci_low=float(np.nanquantile(owncong[1:], 0.025)), own_congruence_ci_high=float(np.nanquantile(owncong[1:], 0.975)), open_symbol=commoncong < 0.95, omitted=omit, reason=reason or ('covariance rank below PC rank' if omit else '')))
            draws[f'{cl}_{lev}_PC{j + 1}'] = vals
    print(cl, supp, flush=True)
pd.DataFrame(rows).to_csv(OUT / 'panel_a_estimates.csv', index=False, float_format='%.17g')
pd.DataFrame(support).to_csv(OUT / 'panel_a_support.csv', index=False)
pd.DataFrame(levelsupport).to_csv(OUT / 'panel_a_level_support.csv', index=False)
np.savez_compressed(OUT / 'panel_a_bootstrap.npz', **draws)
(OUT / 'calculation_sources.json').write_text(json.dumps(SOURCES, indent=2))
print('Panel a complete', flush=True)
