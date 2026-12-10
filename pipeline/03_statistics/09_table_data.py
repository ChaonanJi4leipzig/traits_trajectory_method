from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.covers import *
from src.decomposition import *
OUT = CURRENT / 'tables'
OUT.mkdir(exist_ok=True)

def split(d):
    d = d.copy()
    for sid, ix in d.groupby('site_id').groups.items():
        z = np.load(ES / f'frame/site_{sid}.npz')
        wc = z['landcover'][d.loc[ix, 'y'].to_numpy(int), d.loc[ix, 'x'].to_numpy(int)]
        k = d.loc[ix, 'P'].eq('Grassland and cropland').to_numpy()
        assert np.isin(wc[k], [30, 40]).all()
        d.loc[np.asarray(ix)[k], 'P'] = np.where(wc[k] == 30, 'Grassland', 'Cropland')
    n = d.groupby(['event_id', 'P']).size()
    return d[pd.MultiIndex.from_frame(d[['event_id', 'P']]).map(n).to_numpy() >= 30].reset_index(drop=True)
df = pd.read_csv(DATA / 'intermediate/table_inputs/TableS1_merged.csv')
insert = df.columns.get_loc('Grassland and cropland (%)')
g = []
c = []
for sid in df.site_id:
    if str(sid) == 'Total':
        g.append(np.nan)
        c.append(np.nan)
        continue
    a = np.load(ES / f'frame/site_{sid}.npz')['landcover']
    g.append(np.mean(a == 30) * 100)
    c.append(np.mean(a == 40) * 100)
df = df.drop(columns=['Grassland and cropland (%)'])
df.insert(insert, 'Grassland (%)', g)
df.insert(insert + 1, 'Cropland (%)', c)
covercols = ['Needleleaf forest (%)', 'Broadleaf forest (%)', 'Grassland (%)', 'Cropland (%)', 'Other cover (%)', 'Unresolved tree cover (%)']
df.loc[df.site_id.ne('Total'), 'dominant_pixel_cover'] = df.loc[df.site_id.ne('Total'), covercols].idxmax(axis=1).str.replace(' (%)', '', regex=False)
df.to_csv(OUT / 'TableS1.csv', index=False)
rows = []
support = []
for pop in ['evaluation', 'expanded_reference']:
    if pop == 'expanded_reference':
        m = split(pd.read_parquet(PREP / 'raster_reference.parquet'))
        A = m[['ref_' + t for t in NAMES]].to_numpy()
    else:
        original = pd.read_parquet(PREP / 'temporal_metadata.parquet')
        m = split(original)
        z = np.load(PREP / 'temporal_matrices.npz')
        ix = pd.Index(original.sample_id).get_indexer(m.sample_id)
        y = z['Y'][ix]
        pc = np.load(REFERENCE_PCA)
        A = np.c_[y, (y - pc['mean']) / pc['sd'] @ pc['loadings'][:, :3]]
    values, total, spatial, unused = calculate(m, A, 'P', pop, details=True)
    sites = np.sort(m.site_id.unique())
    W = weights(sites)
    sc = np.searchsorted(sites, m.site_id)
    ns = len(sites)
    den = (W @ np.bincount(sc, minlength=ns))[:, None]
    sums = lambda a: np.stack([np.bincount(sc, weights=a[:, j], minlength=ns) for j in range(a.shape[1])], 1)
    st = groupmean(m, A, ['site_id'])
    scene = groupmean(m, A, ['event_id'])
    mu = W @ sums(A) / den
    allsp = W @ sums(st * st) / den - mu * mu + W @ sums((A - scene) ** 2) / den
    for j, t in enumerate(NAMES):
        if not t.startswith('PC'):
            continue
        for denom, v in [('Among site-level cover-type means', values['class'] / spatial), ('All spatial variance', values['class'] / allsp)]:
            e, l, h, n = ci(v[:, j] * 100, ns)
            rows.append(dict(population='Enlarged references' if pop == 'expanded_reference' else 'Held-out years', axis=t, denominator=denom, unit='%', n_rows=len(m), n_scenes=m.event_id.nunique(), n_sites=ns, estimate=e, ci_low=l, ci_high=h, defined_draws=n))
    for cl, q in m.groupby('P'):
        support.append(dict(population=pop, cover=cl, n_pixel_dates=len(q), n_pixels=len(q[['site_id', 'x', 'y']].drop_duplicates()), n_scenes=q.event_id.nunique(), n_sites=q.site_id.nunique()))
df = pd.DataFrame(rows)
df.to_csv(OUT / 'TableS7.csv', index=False)
pd.DataFrame(support).to_csv(CURRENT / 'variance_support_split.csv', index=False)
orig = pd.read_csv(DATA / 'intermediate/accepted_tables/TableS8.csv')
amp = pd.read_csv(CURRENT / 'amplitude_split.csv')
asp = pd.read_csv(CURRENT / 'amplitude_support.csv')
for i, r in amp.iterrows():
    if r.trait != 'PC2':
        z = asp[asp.land_cover.eq(r.land_cover) & asp.source.eq(r.source) & asp.trait.eq(r.trait)].iloc[0]
        for col in ['n_pixels', 'n_pixel_dates', 'n_scenes', 'n_sites']:
            amp.loc[i, col] = z[col]
amp.to_csv(CURRENT / 'amplitude_split.csv', index=False)
forest = orig[orig.cover_or_ratio.isin(['Needleleaf forest', 'Broadleaf forest', 'Needleleaf-to-broadleaf ratio']) & ~orig.trait.eq('Sites')].rename(columns={'cover_or_ratio': 'land_cover'}).drop(columns=['manuscript_display'])
df = pd.concat([forest, amp], ignore_index=True)
df['support_flag'] = np.where(df.n_sites.lt(3), 'fewer than three sites', np.where(df.estimate.notna(), '', 'not estimable'))
df.to_csv(OUT / 'TableS8_split.csv', index=False)
pretty = df[['trait', 'source', 'land_cover', 'estimate', 'ci_low', 'ci_high', 'n_pixels', 'n_scenes', 'n_sites', 'support_flag']]
df = pd.read_csv(CURRENT / 'nutrient_split.csv')
df = df[df.scope.eq('temporal')].drop(columns='scope').rename(columns={'method': 'adjustment'})
df.to_csv(OUT / 'TableS12.csv', index=False)
df = pd.read_csv(CURRENT / 'TableS13_split.csv')
df.to_csv(OUT / 'TableS13.csv', index=False)
