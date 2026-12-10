from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.covers import *
LC = DATA / 'intermediate/cover'

def metrics(meta, Y, P):
    s = np.sort(meta.site_id.unique())
    w = weights(s)
    c = np.searchsorted(s, meta.site_id)
    n = (w @ np.bincount(c, minlength=len(s)))[:, None]
    ss = lambda a: np.stack([np.bincount(c, weights=a[:, j], minlength=len(s)) for j in range(20)], 1)
    err = w @ ss((Y - P) ** 2)
    sy = w @ ss(Y)
    syy = w @ ss(Y * Y)
    v = 1 - err / (syy - sy * sy / n)
    ran = np.quantile(Y, 0.95, axis=0) - np.quantile(Y, 0.05, axis=0)
    nr = np.sqrt(err / n) / ran
    return ({'R2': v, 'nRMSE': nr}, ran)
rows = []
counts = []
for scope in ['temporal', 'spatial']:
    label = pd.read_parquet(LC / 'pixel_class_for_known_pixels.parquet')
    meta = pd.read_parquet(PREP / f'{scope}_metadata.parquet')
    z = np.load(PREP / f'{scope}_matrices.npz')
    Y, P = (z['Y'], z['P'])
    meta = meta.merge(label[['site_id', 'x', 'y', 'worldcover_code']], on=['site_id', 'x', 'y'], how='left', validate='many_to_one')
    meta['cover'] = meta.P.replace({'Evergreen needleleaf forest': 'Needleleaf forest', 'Broadleaf and mixed forest': 'Broadleaf forest', 'Grassland and cropland': 'Grassland'})
    meta.loc[meta.worldcover_code.eq(40), 'cover'] = 'Cropland'
    pure = meta.purity.isna() | meta.purity.ge(0.6)
    n = meta[pure].groupby(['event_id', 'cover']).size()
    keep = pure.to_numpy() & (pd.MultiIndex.from_frame(meta[['event_id', 'cover']]).map(n).fillna(0).to_numpy() >= 30)
    for cover in ['Needleleaf forest', 'Broadleaf forest', 'Grassland', 'Cropland']:
        k = keep & meta.cover.eq(cover).to_numpy()
        g = meta[k]
        counts.append(dict(scope=scope, cover=cover, n_pixels=len(g), n_unique_pixels=len(g[['site_id', 'x', 'y']].drop_duplicates()), n_scenes=g.event_id.nunique(), n_sites=g.site_id.nunique(), purity_known=int(g.purity.notna().sum())))
        vals, ran = metrics(g, Y[k], P[k])
        for metric, v in vals.items():
            v = np.column_stack([v.mean(1), v])
            e, lo, hi, nn = ci(v, g.site_id.nunique())
            for j, t in enumerate(['Mean20'] + ORDER):
                rows.append(dict(panel='b', scope=scope, model='MLP', cover=cover, trait=t, metric=metric, estimate=e[j], ci_low=lo[j], ci_high=hi[j], n_pixels=len(g), n_scenes=g.event_id.nunique(), n_sites=g.site_id.nunique()))
pd.DataFrame(rows).to_csv(CURRENT / 'accuracy20.csv', index=False)
pd.DataFrame(counts).to_csv(CURRENT / 'accuracy_support.csv', index=False)
registry = pd.read_csv(DATA / 'intermediate/e1_seed_mean_metrics.csv')
registry['display_model'] = registry.model.map({'plsr': 'PLSR', 'xgboost': 'XGBoost', 'mlp': 'MLP', 'transformer': 'Transformer'})
acc = pd.read_csv(CURRENT / 'accuracy20.csv')
acc = acc[acc.panel.eq('b')].copy().reset_index(drop=True)
newrows = []
denrows = []
proof = []
allowed = pd.read_csv(DEVELOPMENT_EVENTS)
allowed = allowed[allowed.new_role.eq('development') & allowed.new_fold.gt(0)].set_index('event_id')
for model in ['PLSR', 'XGBoost', 'MLP', 'Transformer']:
    original_run = Path(registry.loc[registry.display_model.eq(model), 'source_file'].iloc[0]).parent
    slug = {'PLSR': 'plsr', 'XGBoost': 'xgboost', 'MLP': 'mlp', 'Transformer': 'transformer'}[model]
    candidates = list((DATA / 'intermediate/scores').glob('*/scores/metrics.csv'))
    matches = [path for path in candidates if path.parent.parent.name.endswith('_' + slug)]
    assert len(matches) == 1, (model, len(matches))
    metric = pd.read_csv(matches[0])
    metric = metric[metric.trait.isin(ORDER)]
    for scope in ['temporal', 'spatial']:
        src = DATA / f'predictions/predictions_{scope}.parquet'
        code = {'PLSR': 'PLSR', 'XGBoost': 'XGB', 'MLP': 'MLP', 'Transformer': 'TRF'}[model]
        meta = pd.read_parquet(src, columns=['event_id', 'site_id', 'fold'], filters=[('model', '==', code), ('trait', '==', 'LAI')])
        assert len(meta) > 0
        assert set(meta.event_id) <= set(allowed.index)
        assert meta.site_id.eq(meta.event_id.map(allowed.site_id)).all()
        assert not meta.fold.astype(str).eq('0').any()
        short = {'PLSR': 'PLSR', 'XGBoost': 'XGB', 'MLP': 'MLP', 'Transformer': 'TRF'}[model]
        cache = CACHE
        cm = pd.read_parquet(cache / f'{scope}_{short}_metadata.parquet')
        Y = np.load(cache / f'{scope}_{short}.npz')['Y']
        sites = np.sort(cm.site_id.unique())
        W = weights(sites)
        sc = np.searchsorted(sites, cm.site_id)
        ns = len(sites)
        aggregate = lambda a: np.stack([np.bincount(sc, weights=a[:, j], minlength=ns) for j in range(20)], 1)
        n = (W @ np.bincount(sc, minlength=ns))[:, None]
        sy = W @ aggregate(Y)
        syy = W @ aggregate(Y * Y)
        sst = syy - sy * sy / n
        ran = np.quantile(Y, 0.95, axis=0) - np.quantile(Y, 0.05, axis=0)
        cache_sse = CURRENT / f'site_sse_{scope}_{code}.parquet'
        raw = pd.read_parquet(src, columns=['seed', 'site_id', 'trait', 'reference', 'prediction'], filters=[('model', '==', code)])
        raw = raw[raw.trait.isin(ORDER)]
        raw['sse'] = (raw.prediction - raw.reference) ** 2
        grouped = raw.groupby(['seed', 'site_id', 'trait']).sse.sum()
        seeds = np.sort(raw.seed.unique())
        del raw
        grouped.reset_index().to_parquet(cache_sse, index=False)
        vals = {'R2': [], 'nRMSE': []}
        for seed in seeds:
            sm = grouped.loc[seed].unstack('trait').reindex(index=sites, columns=ORDER).fillna(0).to_numpy()
            err = W @ sm
            rr = 1 - err / sst
            nr = np.sqrt(err / n) / ran
            vals['R2'].append(rr)
            vals['nRMSE'].append(nr)
            for j, t in enumerate(ORDER):
                z = metric[metric.scope.eq(scope) & metric.seed.eq(seed) & metric.trait.eq(t)].iloc[0]
                proof.append(dict(model=model, scope=scope, seed=seed, trait=t, max_difference=max(abs(z.r2 - rr[0, j]), abs(z.nrmse_P95_P05 - nr[0, j])), stored_rmse=z.rmse, computed_rmse=nr[0, j] * ran[j]))
        scores = registry[registry.display_model.eq(model) & registry.scope.eq(scope)].set_index('trait')
        for metricname, vs in vals.items():
            v = np.mean(vs, axis=0)
            stored = scores.loc[ORDER, 'r2_seed_mean' if metricname == 'R2' else 'nrmse_seed_mean'].to_numpy()
            assert np.max(abs(v[0] - stored)) < 1e-10
            v = np.column_stack([v.mean(1), v])
            e, l, h, nn = ci(v, ns)
            for j, t in enumerate(['Mean20'] + ORDER):
                newrows.append(dict(panel='a', scope=scope, model=model, cover='', trait=t, metric=metricname, estimate=e[j], ci_low=l[j], ci_high=h[j], n_pixels=len(cm), n_scenes=cm.event_id.nunique(), n_sites=ns))
        for j, t in enumerate(ORDER):
            r = metric[metric.scope.eq(scope) & metric.trait.eq(t)]
            denrows.append(dict(scope=scope, model=model, trait=t, p05=np.quantile(Y[:, j], 0.05), p95=np.quantile(Y[:, j], 0.95), rmse=r.rmse.mean(), rmse_definition='arithmetic mean of stored per-seed RMSE; not ensemble RMSE', seed_count=len(seeds), source=str(original_run / 'scores/metrics.csv')))
        print('seedwise verified', scope, model, flush=True)
acc = pd.concat([acc, pd.DataFrame(newrows)], ignore_index=True)
assert len(acc) == 672
acc.to_csv(CURRENT / 'accuracy20.csv', index=False)
pd.DataFrame(denrows).to_csv(CURRENT / 'reference_ranges.csv', index=False)
pd.DataFrame(proof).to_csv(WORK / 'QA/seedwise_reproduction.csv', index=False)
assert pd.DataFrame(proof).max_difference.max() < 1e-10
print('FIG4a corrected to frozen seed-wise mean, including paired whole-site uncertainty', flush=True)
