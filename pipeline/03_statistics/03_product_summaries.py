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

def seasonal_draws(q, sites, W):
    out = np.full((B + 1, len(CLASSES), 12, 3), np.nan)
    support = np.zeros((len(CLASSES), 12), int)
    for c, cover in enumerate(CLASSES):
        for mo in range(1, 13):
            g = q[q.land_cover.eq(cover) & q.month.eq(mo)]
            support[c, mo - 1] = g.site_id.nunique()
            if len(g) < 3:
                continue
            ix = np.searchsorted(sites, g.site_id)
            vals = g[['PC1', 'PC2', 'PC3']].to_numpy()
            for b, w in enumerate(W[:, ix]):
                if w.sum():
                    out[b, c, mo - 1] = np.median(np.repeat(vals, w.astype(int), axis=0), axis=0)
    amp = np.full((B + 1, len(CLASSES), 3), np.nan)
    for c in range(len(CLASSES)):
        valid = np.isfinite(out[0, c, :, 0])
        months = np.arange(1, 13)[valid]
        if len(months) >= 6 and (months <= 6).sum() >= 2 and ((months > 6).sum() >= 2):
            amp[:, c] = np.nanpercentile(out[:, c], 95, axis=1) - np.nanpercentile(out[:, c], 5, axis=1)
    return (out, amp, support)
pop = pd.read_parquet(ES / 'sampled_pixels.parquet')
sel = pop.frame_eligible & pop.purity_stratum.eq('pure') & pop.land_cover.eq('Grassland and cropland')
splitpop = pop[sel].copy()
splitpop['split'] = np.where(splitpop.landcover.eq(30), 'Grassland', 'Cropland')
lookup = splitpop.set_index('pixel_id').split
amps = []
scene_sets = {'reconstruction': [], 'reference': [], 'grid14': []}
detail = []
for sid, g in splitpop.groupby('site_id'):
    ids = set(g.pixel_id)
    ap = EP / f'pure_{sid}_amplitudes.parquet'
    if ap.exists():
        a = pd.read_parquet(ap)
        a = a[a.pixel_id.isin(ids)].copy()
        a.land_cover = a.pixel_id.map(lookup)
        amps.append(a)
    cols = ['pixel_id', 'site_id', 'year', 'date', 'land_cover', 'acquisition', 'grid14', 'LAI', 'Chl', 'PC1', 'PC2', 'PC3']
    d = pd.concat([pd.read_parquet(p, columns=cols, filters=[('landcover', 'in', [30, 40]), ('purity_stratum', '==', 'pure'), ('frame_eligible', '==', True)]) for p in sorted((ES / 'predictions').glob(f'site_{sid}_*.parquet'))], ignore_index=True)
    d = d[d.pixel_id.isin(ids)].copy()
    d.land_cover = d.pixel_id.map(lookup)
    rp = ES / f'references/site_{sid}.parquet'
    rm = pd.read_parquet(rp, columns=['target_event_id', 'new_fold'])
    assert rm.new_fold.gt(0).all()
    ref = pd.read_parquet(rp, filters=[('class_code', '==', 3), ('purity_stratum', '==', 'pure'), ('frame_eligible', '==', True), ('valid', '==', True)])
    ref = ref[ref.pixel_id.isin(ids)].copy()
    ref.land_cover = ref.pixel_id.map(lookup)
    if len(ref):
        ref[['PC1', 'PC2', 'PC3']] = fixed_pca(ref)
    for src, q in [('reconstruction', d[d.acquisition]), ('grid14', d[d.grid14]), ('reference', ref)]:
        sm = scene_means(q) if len(q) else pd.DataFrame()
        if len(sm):
            scene_sets[src].append(sm)
        for cl in ['Grassland', 'Cropland']:
            z = q[q.land_cover.eq(cl)]
            smc = sm[sm.land_cover.eq(cl)] if len(sm) else pd.DataFrame()
            dates = set(pd.to_datetime(smc.date)) if len(smc) else set()
            actual_dates = pd.to_datetime(z.target_event_id.str.split(':', n=1).str[1]) if 'target_event_id' in z else pd.to_datetime(z.date)
            z = z[actual_dates.isin(dates)]
            detail.append(dict(site_id=sid, cover=cl, source=src, n_pixels=z.pixel_id.nunique(), n_pixel_dates=len(z), n_scenes=len(dates)))
    print('B product site', sid, flush=True)
aw = pd.concat(amps, ignore_index=True)
out('amplitudes_pixel_split.csv', aw)
for src, ls in scene_sets.items():
    out('product_scenes_' + src + '_split.csv', pd.concat(ls, ignore_index=True))
out('product_support_by_site.csv', pd.DataFrame(detail))

def median_stats(a):
    s = a.groupby('site_id').amplitude.median().dropna()
    W = weights(np.sort(s.index))
    v = np.array([np.median(np.repeat(s.sort_index().to_numpy(), w.astype(int))) for w in W])
    e, l, h, n = ci(v, len(s))
    return dict(estimate=e, ci_low=l, ci_high=h, n_sites=len(s), n_pixels=a.pixel_id.nunique(), n_pixel_dates=np.nan, n_scenes=np.nan, defined_draws=n)
amprows = []
for (cl, src, t), g in aw.groupby(['land_cover', 'source', 'trait']):
    amprows.append(dict(land_cover=cl, source=src, trait=t, population='pure', **median_stats(g)))
loops = []
for src in ['reconstruction', 'reference']:
    a = pd.concat(scene_sets[src], ignore_index=True)
    q = a.groupby(['site_id', 'land_cover', 'month'])[['PC1', 'PC2', 'PC3']].median().reset_index()
    oldparts = [pd.read_parquet(p, columns=['site_id']) for p in sorted(EP.glob('pure_*_' + ('acquisitions' if src == 'reconstruction' else 'references') + '.parquet'))]
    sites = np.sort(pd.concat(oldparts).site_id.unique())
    W = weights(sites)
    oldclasses = CLASSES
    CLASSES = ['Grassland', 'Cropland']
    lp, amp, support = seasonal_draws(q, sites, W)
    CLASSES = oldclasses
    for i, cl in enumerate(['Grassland', 'Cropland']):
        for mo in range(1, 13):
            for j, axis in enumerate(['PC1', 'PC2', 'PC3']):
                e, l, h, n = ci(lp[:, i, mo - 1, j], support[i, mo - 1])
                loops.append(dict(source=src, land_cover=cl, month=mo, axis=axis, median=e, ci_low=l, ci_high=h, n_sites=support[i, mo - 1]))
        g = a[a.land_cover.eq(cl)]
        ns = q[q.land_cover.eq(cl)].site_id.nunique()
        e, l, h, n = ci(amp[:, i, 1], ns)
        ds = pd.DataFrame(detail)
        dc = ds[ds.cover.eq(cl) & ds.source.eq(src)]
        amprows.append(dict(land_cover=cl, source=src, trait='PC2', population='pure', estimate=e, ci_low=l, ci_high=h, n_sites=ns, n_pixels=dc.n_pixels.sum(), n_pixel_dates=dc.n_pixel_dates.sum(), n_scenes=dc.n_scenes.sum(), defined_draws=n))
out('amplitude_split.csv', pd.DataFrame(amprows))
out('loops_split.csv', pd.DataFrame(loops))
amp_support = []
for (cl, src, t), a in aw.groupby(['land_cover', 'source', 'trait']):
    ids = set(a.pixel_id)
    rec = []
    for sid in a.site_id.unique():
        if src == 'reference':
            q = pd.read_parquet(ES / f'references/site_{sid}.parquet', columns=['pixel_id', 'target_event_id', 'valid'])
            q = q[q.valid & q.pixel_id.isin(ids)]
            ev = q.target_event_id
        else:
            qs = [pd.read_parquet(p, columns=['pixel_id', 'site_id', 'date', 'acquisition'], filters=[('landcover', 'in', [30, 40]), ('purity_stratum', '==', 'pure')]) for p in sorted((ES / 'predictions').glob(f'site_{sid}_*.parquet'))]
            q = pd.concat(qs)
            q = q[q.acquisition & q.pixel_id.isin(ids)]
            ev = q.site_id.astype(str) + ':' + q.date.astype(str)
        rec.append(dict(site_id=sid, n_scenes=ev.nunique(), n_pixel_dates=len(q), n_pixels=q.pixel_id.nunique()))
    ds = pd.DataFrame(rec)
    amp_support.append(dict(land_cover=cl, source=src, trait=t, n_scenes=ds.n_scenes.sum(), n_pixel_dates=ds.n_pixel_dates.sum(), n_pixels=ds.n_pixels.sum(), n_sites=len(ds)))
out('amplitude_support.csv', pd.DataFrame(amp_support))
pp = pd.read_parquet(EP / 'pure_6_population.parquet')
ex = pp[pp.land_cover.eq('Grassland and cropland')]
out('example_site6_class_counts.csv', ex.groupby('landcover').agg(n_pixels=('pixel_id', 'nunique')).reset_index())
print('B product summaries done', flush=True)
