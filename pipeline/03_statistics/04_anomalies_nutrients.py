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
m = pd.read_parquet(PREP / 'temporal_metadata.parquet')
m.date = pd.to_datetime(m.date)
m['doy'] = m.date.dt.dayofyear
z = np.load(PREP / 'temporal_matrices.npz')
m = mapcover(m)
k = gate30(m)
Y = z['Y'][k]
P = z['P'][k]
m = m[k].reset_index(drop=True)
counts(m, 'evaluation split >=30')
pc = np.load(REFERENCE_PCA)
project = lambda a: (a - pc['mean']) / pc['sd'] @ pc['loadings'][:, :3]
mm = m.copy()
YY = Y.copy()
PP = P.copy()
BASE_META = mm
BASE_Y = YY
BASE_P = PP
savecsv = {}

def csv(name, q):
    savecsv[name] = q.copy()
    out('anomaly_' + Path(name).name, q)

def js(name, obj):
    (BOUT / ('anomaly_' + Path(name).name)).write_text(json.dumps(obj, default=str, indent=2))
TRAITS = ['LAI', 'Chl', 'EWT', 'PC3']
SOURCES = {}

def main():
    m = BASE_META.copy()
    Y = np.c_[BASE_Y, project(BASE_Y)]
    P = np.c_[BASE_P, project(BASE_P)]
    pick = [(ORDER + ['PC1', 'PC2', 'PC3']).index(t) for t in TRAITS]
    Y = Y[:, pick]
    P = P[:, pick]
    baselines = {}
    allrows = []
    for label in ['S', 'P']:
        mm = m.copy()
        mm['site_id'] = mm.site_id.astype(str) + '|' + mm[label]
        mm['event_id'] = mm.event_id + '|' + mm[label]
        baselines[label] = nulls(mm, Y, 'N1_30')
    paired = np.isfinite(baselines['S']).all(1) & np.isfinite(baselines['P']).all(1)
    for label in ['S', 'P']:
        for mode, keep in [('native', np.isfinite(baselines[label]).all(1)), ('paired_targets', paired)]:
            q = m.loc[keep, ['site_id', 'event_id', 'date', 'year', 'doy', label]].rename(columns={label: 'land_cover'}).copy()
            for j, t in enumerate(TRAITS):
                q['reference_' + t] = Y[keep, j] - baselines[label][keep, j]
                q['prediction_' + t] = P[keep, j] - baselines[label][keep, j]
            keys = ['site_id', 'event_id', 'land_cover', 'date', 'year', 'doy']
            e = q.groupby(keys)[[c for c in q if c.startswith(('reference_', 'prediction_'))]].mean().reset_index()
            e['n_pixels'] = q.groupby(keys).size().to_numpy()
            e['label'] = label
            e['population'] = mode
            allrows.append(e)
    events = pd.concat(allrows, ignore_index=True)
    csv('A4/scene_anomalies.csv', events)
    yearly = events.groupby(['label', 'population', 'site_id', 'land_cover', 'year'])[[c for c in events if c.startswith(('reference_', 'prediction_'))]].mean().reset_index()
    ny = yearly.groupby(['label', 'population', 'site_id', 'land_cover']).year.nunique()
    yearly['n_years'] = pd.MultiIndex.from_frame(yearly[['label', 'population', 'site_id', 'land_cover']]).map(ny).to_numpy()
    yearly['main'] = yearly.n_years.ge(3)
    main = yearly[yearly.main & yearly.population.eq('paired_targets')]
    keys = {l: set(map(tuple, main.loc[main.label.eq(l), ['site_id', 'year']].to_numpy())) for l in ['S', 'P']}
    common = keys['S'] & keys['P']
    accepted = {l: set(map(tuple, main.loc[main.label.eq(l), ['site_id', 'land_cover', 'year']].to_numpy())) for l in ['S', 'P']}
    strict = paired.copy()
    for label in ['S', 'P']:
        strict &= pd.MultiIndex.from_frame(m[['site_id', label, 'year']]).isin(accepted[label])
    for label in ['S', 'P']:
        q = m.loc[strict, ['site_id', 'event_id', 'date', 'year', 'doy', label]].rename(columns={label: 'land_cover'}).copy()
        for j, t in enumerate(TRAITS):
            q['reference_' + t] = Y[strict, j] - baselines[label][strict, j]
            q['prediction_' + t] = P[strict, j] - baselines[label][strict, j]
        keys = ['site_id', 'event_id', 'land_cover', 'date', 'year', 'doy']
        e = q.groupby(keys)[[c for c in q if c.startswith(('reference_', 'prediction_'))]].mean().reset_index()
        e['n_pixels'] = q.groupby(keys).size().to_numpy()
        e['label'] = label
        e['population'] = 'paired_main_targets'
        allrows.append(e)
    events = pd.concat(allrows, ignore_index=True)
    csv('A4/scene_anomalies.csv', events)
    strict_year = events[events.population.eq('paired_main_targets')].groupby(['label', 'population', 'site_id', 'land_cover', 'year'])[[c for c in events if c.startswith(('reference_', 'prediction_'))]].mean().reset_index()
    ny = strict_year.groupby(['label', 'population', 'site_id', 'land_cover']).year.nunique()
    strict_year['n_years'] = pd.MultiIndex.from_frame(strict_year[['label', 'population', 'site_id', 'land_cover']]).map(ny).to_numpy()
    strict_year['main'] = strict_year.n_years.ge(3)
    assert strict_year.main.all()
    yearly = pd.concat([yearly, strict_year], ignore_index=True)
    yearly['common_main'] = yearly.population.eq('paired_main_targets') & yearly.main
    csv('A4/identical_main_target_pixels.csv', m.loc[strict, ['sample_id', 'site_id', 'event_id', 'year', 'y', 'x', 'S', 'P']])
    js('A4/paired_target_audit.json', dict(finite_target_rows=int(paired.sum()), identical_main_target_rows=int(strict.sum()), retained_sites=m.loc[strict, 'site_id'].nunique(), scene_pixels_S=int(events.loc[events.population.eq('paired_main_targets') & events.label.eq('S'), 'n_pixels'].sum()), scene_pixels_P=int(events.loc[events.population.eq('paired_main_targets') & events.label.eq('P'), 'n_pixels'].sum()), donor_climatology='fixed; original reference definitions unchanged', implementation='global same-pixels rule enforced after both stratum eligibility gates; no outcome-directed threshold change'))
    csv('A4/stratum_year_anomalies.csv', yearly)
    csv('A10/anomaly_support.csv', yearly.groupby(['label', 'population', 'land_cover', 'main']).agg(stratum_years=('year', 'size'), sites=('site_id', 'nunique')).reset_index())
    sites = np.sort(m.site_id.unique())
    W = weights(sites)
    stats = []
    ranges = []
    draws = {}
    for label in ['S', 'P']:
        q = yearly[yearly.label.eq(label) & yearly.common_main]
        for t in TRAITS:
            for subset in ['all', 'forest']:
                g = q if subset == 'all' else q[q.land_cover.isin(CLASSES[:2])]
                v = pair_metrics(g, 'reference_' + t, 'prediction_' + t, sites, W)
                for j, metric in enumerate(['Theil_Sen_slope', 'Spearman_rho', 'sign_agreement']):
                    stats += statrows(v[:, j], g.site_id.nunique(), dict(label=label, trait_group=t, subset=subset, n_strata=len(g[['site_id', 'land_cover']].drop_duplicates()), n_stratum_years=len(g)), [t], metric)
                if subset == 'forest':
                    vals = g['reference_' + t].to_numpy()
                    ix = np.searchsorted(sites, g.site_id)
                    r = np.full((B + 1, 3), np.nan)
                    for b, w in enumerate(W[:, ix]):
                        good = w > 0
                        if good.any():
                            r[b] = [vals[good].min(), vals[good].max(), abs(vals[good]).max()]
                    for j, metric in enumerate(['minimum', 'maximum', 'max_absolute']):
                        ranges += statrows(r[:, j], g.site_id.nunique(), dict(label=label, subset=subset), [t], metric)
                    draws[label + '_' + t] = r
    for t in TRAITS:
        ns = min((yearly.loc[yearly.common_main & yearly.label.eq(l) & yearly.land_cover.isin(CLASSES[:2]), 'site_id'].nunique() for l in ['S', 'P']))
        ranges += statrows(draws['S_' + t][:, 2] - draws['P_' + t][:, 2], ns, dict(label='S-P', subset='forest'), [t], 'max_absolute_shrink')
    csv('A4/anomaly_statistics.csv', pd.DataFrame(stats))
    csv('A4/forest_ranges.csv', pd.DataFrame(ranges))
    np.savez_compressed(CURRENT / 'anomaly_range_draws.npz', **draws)
    prop = {}
    for label in ['S', 'P']:
        pop = m[['site_id', label]].drop_duplicates().rename(columns={label: 'land_cover'})
        num = yearly[yearly.label.eq(label) & yearly.population.eq('native') & yearly.main][['site_id', 'land_cover']].drop_duplicates()
        pop['eligible'] = pd.MultiIndex.from_frame(pop[['site_id', 'land_cover']]).isin(pd.MultiIndex.from_frame(num))
        ix = np.searchsorted(sites, pop.site_id)
        n = np.bincount(ix, minlength=len(sites))
        yes = np.bincount(ix, weights=pop.eligible, minlength=len(sites))
        prop[label] = W @ yes / (W @ n)
    out = []
    for label, v in [*prop.items(), ('P-S', prop['P'] - prop['S'])]:
        out += statrows(v, len(sites), dict(label=label), ['main3year_proportion'], 'support_fraction')
    csv('A10/main_support_fraction.csv', pd.DataFrame(out))
    js('A4/sources.json', SOURCES)
    print('A4 COMPLETE', flush=True)
main()
print('B anomaly done', flush=True)
sites = np.sort(mm.site_id.unique())
W = weights(sites)
SM = np.zeros((len(sites), 20))
SB = SM.copy()
crows = []
valid_metas = []
for cl in CLASSES[:4]:
    k = mm.P.eq(cl).to_numpy()
    a = mm[k].reset_index(drop=True)
    y = YY[k]
    p = PP[k]
    b = nulls(a, y, 'N1_30')
    keep = np.isfinite(b).all(1)
    a = a[keep].reset_index(drop=True)
    y = y[keep]
    p = p[keep]
    b = b[keep]
    if not len(a):
        continue
    yc = components(a, y)['date']
    pc0 = components(a, p)['date']
    bc = components(a, b)['date']
    c = np.searchsorted(sites, a.site_id)
    agg = lambda v: np.stack([np.bincount(c, weights=v[:, j], minlength=len(sites)) for j in range(20)], 1)
    sm = agg((pc0 - yc) ** 2)
    sb = agg((bc - yc) ** 2)
    SM += sm
    SB += sb
    active = np.flatnonzero(sb.sum(1) > 0)
    v = 1 - weights(sites[active]) @ sm[active] / (weights(sites[active]) @ sb[active])
    e, l, h, n = ci(v.mean(1), len(active))
    valid_metas.append(a)
    crows.append(dict(cover=cl, estimate=e, ci_low=l, ci_high=h, n_pixels=len(a), n_scenes=a.event_id.nunique(), n_sites=a.site_id.nunique()))
active = np.flatnonzero(SB.sum(1) > 0)
v = 1 - weights(sites[active]) @ SM[active] / (weights(sites[active]) @ SB[active])
e, l, h, n = ci(v.mean(1), len(active))
vm = pd.concat(valid_metas)
crows.append(dict(cover='Pooled four primary classes', estimate=e, ci_low=l, ci_high=h, n_pixels=sum((x['n_pixels'] for x in crows)), n_scenes=vm.event_id.nunique(), n_sites=vm.site_id.nunique()))
out('between_date_four_classes.csv', pd.DataFrame(crows))
out('support_split.csv', pd.DataFrame(records))
trows = []
for scope in ['temporal', 'spatial']:
    z = np.load(PREP / f'{scope}_matrices.npz')
    meta = mapcover(pd.read_parquet(PREP / f'{scope}_metadata.parquet'))
    k = gate30(meta)
    meta = meta[k].reset_index(drop=True)
    y = z['Y'][k]
    p = z['P'][k]
    ss = np.sort(meta.site_id.unique())
    w = weights(ss)
    c = np.searchsorted(ss, meta.site_id)
    for tag, keys in [('Scene mean removed', ['event_id']), ('Scene and cover-type mean removed', ['event_id', 'P'])]:
        yc = y - groupmean(meta, y, keys)
        pc0 = p - groupmean(meta, p, keys)
        sm = np.stack([np.bincount(c, weights=(pc0[:, j] - yc[:, j]) ** 2, minlength=len(ss)) for j in range(20)], 1)
        sb = np.stack([np.bincount(c, weights=yc[:, j] ** 2, minlength=len(ss)) for j in range(20)], 1)
        v = 1 - w @ sm / (w @ sb)
        for t in ['N', 'P', 'K', 'Ca', 'Mg']:
            j = ORDER.index(t)
            e, l, h, n = ci(v[:, j], len(ss))
            trows.append(dict(scope=scope, method=tag, trait=t, estimate=e, ci_low=l, ci_high=h, n_pixels=len(meta), n_scenes=meta.event_id.nunique(), n_sites=len(ss)))
out('nutrient_split.csv', pd.DataFrame(trows))
print('B COMPUTE COMPLETE', flush=True)
