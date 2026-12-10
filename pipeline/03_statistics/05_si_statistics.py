from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.covers import *
from src.decomposition import *

def splitmeta(m):
    m = m.copy()
    lab = pd.read_parquet(DATA / 'intermediate/cover/pixel_class_for_known_pixels.parquet')
    m = m.merge(lab[['site_id', 'x', 'y', 'worldcover_code']], on=['site_id', 'x', 'y'], how='left', validate='many_to_one')
    m['land_cover'] = m.P.replace({'Evergreen needleleaf forest': 'Needleleaf forest', 'Broadleaf and mixed forest': 'Broadleaf forest', 'Other': 'Other cover', 'Tree cover, type unknown': 'Tree cover of unresolved leaf type', 'Grassland and cropland': 'Grassland'})
    m.loc[m.worldcover_code.eq(40), 'land_cover'] = 'Cropland'
    return m
m = pd.read_parquet(PREP / 'temporal_metadata.parquet')
m = splitmeta(m)
z = np.load(PREP / 'temporal_matrices.npz')
pca = np.load(REFERENCE_PCA)
m['PC2'] = ((z['Y'] - pca['mean']) / pca['sd'] @ pca['loadings'][:, :3])[:, 1]
geometry = pd.read_csv(DATA / 'intermediate/geometry/pixel_geometry_flags.csv')
full = pd.read_csv(DATA / 'intermediate/geometry/scene_class_geometry.csv')
sza = full.groupby('event_id').sza.first()
m['sza'] = m.event_id.map(sza)
assert m.sza.notna().all()
q = m.groupby(['site_id', 'event_id', 'date', 'land_cover']).agg(scene_PC2=('PC2', 'mean'), sza=('sza', 'mean'), n_pixels=('sample_id', 'size')).reset_index()
q = q[q.n_pixels.ge(30)]
q.to_csv(CURRENT / 'solar_scatter_split.csv', index=False)
ref = pd.read_csv(CURRENT / 'product_scenes_reference_split.csv')
grid = pd.read_csv(CURRENT / 'product_scenes_grid14_split.csv')
pairs = []
for (site, year, cl), r in ref.groupby(['site_id', 'year', 'land_cover']):
    g = grid[grid.site_id.eq(site) & grid.year.eq(year) & grid.land_cover.eq(cl)].copy()
    if not len(g):
        continue
    gd = pd.to_datetime(g.date).to_numpy('datetime64[ns]')
    for rr in r.itertuples():
        delta = (gd - np.datetime64(pd.Timestamp(rr.date).normalize())) / np.timedelta64(1, 'D')
        j = int(np.argmin(abs(delta)))
        if abs(delta[j]) > 7:
            continue
        a = g.iloc[j]
        pairs.append(dict(site_id=site, year=year, land_cover=cl, date=rr.date, step_date=a.date, delta_days=delta[j], reference_PC2=rr.PC2, product_PC2=a.PC2, n_reference_pixels=rr.n_pixels, n_product_pixels=a.n_pixels))
old = pd.read_csv(DATA / 'intermediate/product/pure/PC2_reference_matches.csv')
pairs = pd.concat([old[~old.land_cover.eq('Grassland and cropland')], pd.DataFrame(pairs)], ignore_index=True)
corr = []
kept = []
for (site, yr, cl), g in pairs.groupby(['site_id', 'year', 'land_cover']):
    if len(g) >= 3 and np.ptp(g.reference_PC2) > 0 and (np.ptp(g.product_PC2) > 0):
        corr.append(dict(site_id=site, year=yr, land_cover=cl, r_PC2=np.corrcoef(g.reference_PC2, g.product_PC2)[0, 1], n_events=len(g)))
        g = g.copy()
        g['reference_PC2_deviation'] = g.reference_PC2 - g.reference_PC2.mean()
        g['product_PC2_deviation'] = g.product_PC2 - g.product_PC2.mean()
        kept.append(g)
pairs = pd.concat(kept, ignore_index=True)
corr = pd.DataFrame(corr)
stats = []
for panel in ['a', 'b']:
    if panel == 'b':
        stored = pd.read_csv(NEW_SI / 'FigS11.csv')
        r = stored[stored.kind.eq('mean_within_group_correlation') & stored.panel.eq('b')].iloc[0]
        stats.append({key: r[key] for key in ['panel', 'estimate', 'ci_low', 'ci_high', 'n_points', 'n_siteyear_classes', 'n_siteyears', 'n_sites']})
        continue
    g = corr[corr.land_cover.eq('Other cover')] if panel == 'b' else corr[~corr.land_cover.eq('Other cover')]
    a = pairs[pairs.land_cover.isin(g.land_cover.unique())]
    site = g.groupby('site_id').r_PC2.mean().sort_index()
    w = weights(site.index)
    v = w @ site.to_numpy() / w.sum(1)
    e, l, h, n = ci(v, len(site))
    stats.append(dict(panel=panel, estimate=e, ci_low=l, ci_high=h, n_points=len(a), n_siteyear_classes=len(g), n_siteyears=len(g[['site_id', 'year']].drop_duplicates()), n_sites=len(site)))
pairs['panel'] = np.where(pairs.land_cover.eq('Other cover'), 'b', 'a')
pairs.to_csv(CURRENT / 'pc2_pairs_split.csv', index=False)
corr.to_csv(CURRENT / 'pc2_correlations_split.csv', index=False)
pd.DataFrame(stats).to_csv(CURRENT / 'pc2_agreement_split.csv', index=False)
table = pd.read_csv(DATA / 'intermediate/table_inputs/TableS13_merged.csv')
raw = pd.read_parquet(CACHE / 'temporal_MLP_metadata.parquet')
raw.date = pd.to_datetime(raw.date)
raw = raw.merge(pd.read_parquet(DATA / 'intermediate/cover/pixel_class_for_known_pixels.parquet')[['site_id', 'x', 'y', 'worldcover_code']], on=['site_id', 'x', 'y'], how='left', validate='many_to_one')
diag = pd.read_parquet(DATA / 'intermediate/diagnostics/pixel_diagnostics.parquet')
print('diag cols', list(diag.columns), flush=True)
zz = np.load(CACHE / 'temporal_MLP.npz')
pc1 = ((zz['Y'] - pca['mean']) / pca['sd'] @ pca['loadings'][:, :3])[:, 0]
assert np.array_equal(raw.sample_id, diag.sample_id)
new = []
ndvi_col = next((c for c in ['s2_ndvi', 'NDVI', 'ndvi', 's2_NDVI', 'nearest_s2_ndvi'] if c in diag))
for part, k in [('b', raw.date.dt.month.isin([11, 12, 1, 2, 3]).to_numpy()), ('c', pc1 > 8)]:
    for code, cover in [(30, 'Grassland'), (40, 'Cropland')]:
        ix = k & raw.worldcover_code.eq(code).to_numpy()
        g = raw[ix]
        new.append(dict(part=part, trait_or_cover=cover, metric='November–March support' if part == 'b' else 'Reference PC1 > 8', n_pixels=len(g), n_scenes=g.event_id.nunique(), n_sites=g.site_id.nunique(), median_NDVI=diag.loc[ix, ndvi_col].median() if part == 'c' else np.nan, median_reference_LAI=np.median(zz['Y'][ix, 0]) if part == 'c' else np.nan, n_finite_NDVI=diag.loc[ix, ndvi_col].notna().sum() if part == 'c' else np.nan))
table = pd.concat([table[~table.trait_or_cover.eq('Grassland and cropland')], pd.DataFrame(new)], ignore_index=True)
table.to_csv(CURRENT / 'TableS13_split.csv', index=False)
print('SI summaries done', flush=True)
