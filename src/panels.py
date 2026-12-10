from src.plotting import *

def frozen_source(n):
    return pd.concat([read(FROZEN / f'Fig{n}/Fig{n}_{k}.csv') for k in ['a', 'b', 'c', 'd'] if (FROZEN / f'Fig{n}/Fig{n}_{k}.csv').exists()], ignore_index=True)

def reference_panels():
    shares = read(FROZEN / 'Fig3/Fig3_a.csv')
    loads = read(FROZEN / 'Fig3/Fig3_b.csv')
    f = figure(167)
    letter(f, 2, 15, 'a')
    letter(f, 87, 15, 'b')
    a = axes(f, 25, 19, 56, 137 * 20 / 23)
    names = ORDER
    left = np.zeros(20)
    levs = ['site', 'year', 'date', 'pixel']
    cs = [LEVEL_COLORS[k] for k in levs]
    for c, k in zip(cs, levs):
        v = shares[shares.level.eq(k)].set_index('trait').loc[names, 'percentage'].to_numpy()
        a.barh(np.arange(20), v, left=left, color=c, height=0.7, lw=0)
        left += v
    rowstyle(a, names, False)
    a.set(xlim=(0, 100), xticks=[0, 25, 50, 75, 100], xlabel='Reference variance (%)')
    f.legend(handles=[Patch(fc=c, label=n) for c, n in zip(cs, ['Between sites', 'Between years', 'Between dates', 'Within scenes'])], loc='upper left', bbox_to_anchor=(0.12, 0.995), ncol=4, frameon=False, handlelength=0.8, columnspacing=0.7, handletextpad=0.4)
    for j in range(3):
        a = axes(f, 108 + 27 * j, 19, 24, 124)
        q = loads[loads.quantity.eq('loading') & loads.PC.eq(j + 1)].set_index('trait').loc[ORDER]
        a.barh(np.arange(20), q.estimate, color=[TC[t] for t in ORDER], height=0.62, lw=0)
        a.hlines(np.arange(20), q.ci_low, q.ci_high, color='#555555', lw=0.45)
        rowstyle(a, ORDER, False)
        if j:
            a.set_yticklabels([])
        a.set(xlim=(-0.7, 0.7), xticks=[-0.5, 0, 0.5], xlabel='Loading' if j == 1 else '')
        zero(a)
        v = loads[loads.quantity.eq('variance_share') & loads.PC.eq(j + 1)].estimate.iloc[0]
        heading(a, f'PC{j + 1} ({v:.1%})')
    f.legend(handles=[Patch(fc=c, label=g) for g, c in GC.items()] + [Line2D([], [], color='#555555', label='95% interval')], loc='upper left', bbox_to_anchor=(0.51, 0.092), ncol=2, handlelength=0.8, columnspacing=0.8, handletextpad=0.4)
    return dict(enumerate(f.axes))

def level_panels():
    d = frozen_source(4)
    f = figure(174)
    for j, k in enumerate(['pixel', 'legacy_date']):
        a = axes(f, 15 + j * 43, 127, 31, 34)
        q = tab(d, 'amplitude')
        q = q[q.component.eq(k)]
        a.plot([0, 1.15], [0, 1.15], ls='--', color='#999999', lw=0.5)
        for m in MODELS:
            z = q[q.family.eq(m)]
            a.scatter(z.r, z.alpha, s=10, marker=FM[m], color=MC[m], lw=0)
        a.set(xlim=(0, 1.15), ylim=(0, 1.15), xticks=[0, 0.5, 1], yticks=[0, 0.5, 1], xticklabels=['0', '0.5', '1'], yticklabels=['0', '0.5', '1'])
        heading(a, ['Within scenes', 'Over time'][j])
        if not j:
            a.set_ylabel('SD ratio (–)')
        else:
            a.set_yticklabels([])
    legend(f.axes[0], [Line2D([], [], ls='--', color='#999999', label='SD ratio = r')], loc='upper left', borderaxespad=0.2)
    label(f, 52, 167, 'Correlation, r', ha='center', fontsize=9)
    return {6: f.axes[0], 7: f.axes[1]}

def input_panels():
    d = frozen_source(5)
    f = figure(158)
    a = axes(f, 15, 6, 104, 48)
    for _, g in tab(d, 'srf').groupby('band'):
        a.fill_between(g.wavelength_nm, -0.065, -0.065 + 0.055 * g.response / g.response.max(), color='#DDDDDD', lw=0)
    q = tab(d, 'spectrum')
    a.plot(q.wavelength_nm, q.reflectance, color='#666666', lw=0.8)
    q = tab(d, 'bands')
    a.scatter(q.wavelength_nm, q.simulated, s=16, facecolors='white', edgecolors='#555555', lw=0.7)
    a.scatter(q.wavelength_nm, q.real, s=9, color='#111111')
    a.set(xlim=(400, 2500), ylim=(-0.07, 0.75), xticks=[500, 1000, 1500, 2000, 2500], yticks=[0, 0.3, 0.6], xlabel='Wavelength (nm)', ylabel='Reflectance (–)')
    legend(a, [Patch(fc='#DDDDDD', label='Sentinel-2 band responses'), Line2D([], [], c='#666666', label='EnMAP spectrum'), Line2D([], [], ls='', marker='o', mfc='white', mec='#555555', ms=3, label='Sentinel-2 bands (simulated)'), Line2D([], [], ls='', marker='o', color='#111111', ms=3, label='Sentinel-2 observed')], loc='upper left')
    a = axes(f, 142, 6, 43, 48)
    q = tab(d, 'agreement')
    a.scatter(q.r2, np.arange(len(q)), s=8, color='#444444')
    rowstyle(a, list(q.quantity), False)
    a.set(xlim=(0, 1), xticks=[0, 0.5, 1], xlabel='Band/index R² (–)')
    a = axes(f, 137, 81, 48, 53)
    long = tab(d, 'learning')
    fits = tab(d, 'fits')
    denom = long[long.L1.astype(str).isin(['1', '1.0'])].training_events.iloc[0]
    for k, c, ls, lab in [('date', MC['MLP'], '-', 'Over time within sites'), ('pixel', MC['MLP'], '--', 'Within scenes')]:
        z = long[long.component.eq(k)].groupby(['L1', 'selection_seed', 'training_events'], dropna=False).error.mean().reset_index()
        fs = fits[fits.component.eq(k) & fits.trait.eq('trait_macro')].set_index('metric')
        xx = np.geomspace(z.training_events.min(), z.training_events.max() * 1.08, 150)
        yy = 1 - fs.loc['asymptote_a', 'estimate'] - fs.loc['coefficient_b', 'estimate'] * xx ** (-fs.loc['exponent_c', 'estimate'])
        a.plot(z.training_events / denom, 1 - z.error, 'o', ms=2, color=c, alpha=0.35)
        a.plot(xx / denom, yy, color=c, ls=ls, label=lab)
        r = fs.loc['asymptote_a']
        a.vlines(10.3, 1 - r.ci_high, min(1 - r.ci_low, 0.7), color=c, lw=0.6)
        if 1 - r.ci_low > 0.7:
            a.annotate('', xy=(10.3, 0.7), xytext=(10.3, 0.65), arrowprops=dict(arrowstyle='-|>', lw=0.6, color=c))
    a.set_xscale('log', base=2)
    a.set(xlim=(0.9, 11.5), ylim=(0, 0.7), xticks=[1, 2, 4, 8], xticklabels=['1', '2', '4', '8'], yticks=[0, 0.3, 0.6], xlabel='Scenes per site', ylabel='R² (–)')
    legend(a, [Line2D([], [], color=MC['MLP'], ls='-', label='Over time within sites'), Line2D([], [], color=MC['MLP'], ls='--', label='Within scenes'), Line2D([], [], ls='', marker='o', color=MC['MLP'], alpha=0.35, label='Stored observations'), Line2D([], [], ls='', marker='|', color=MC['MLP'], label='Asymptote, 95% interval')], loc='upper left')
    return {0: f.axes[0], 1: f.axes[1], 5: f.axes[2]}

def cover_panels():
    d = source(5)
    f = figure(195)
    a = axes(f, 134, 67, 50, 15)
    land = read(NEW_SI / 'TableS6.csv')
    land = land[land.population.eq('Enlarged references') & land.denominator.eq('Among site-level cover-type means')].set_index('axis')
    for i, pc in enumerate(['PC1', 'PC2', 'PC3']):
        r = land.loc[pc]
        a.hlines(i, r.ci_low, r.ci_high, color=PARTITION_COLORS['class'], lw=0.7)
        a.plot(r.estimate, i, 'o', color=PARTITION_COLORS['class'], ms=3.5)
        a.text(r.ci_high + 3, i, ['64%', '6%', '47%'][i], va='center')
    a.set(yticks=[0, 1, 2], yticklabels=['PC1', 'PC2', 'PC3'], ylim=(2.6, -0.6), xlim=(0, 100), xticks=[0, 25, 50, 75, 100])
    heading(a, 'Land cover share among site-level\ncover-type means (%)')
    w = d[d.panel.eq('b')]
    names = ORDER
    for j, scope in enumerate(['temporal', 'spatial']):
        a = axes(f, 31 + 85 * j, 101, 68, 83.5)
        for k, lab in enumerate(['S', 'P']):
            z = w[w.scope.eq(scope) & w.label.eq(lab)].set_index('trait').loc[ORDER]
            for i, t in enumerate(names):
                points(a, z.iloc[[i]], np.array([i + (k - 0.5) * 0.25]), color=TC.get(t, '#111111'), filled=bool(k))
        rowstyle(a, names)
        if j:
            a.set_yticklabels([])
        a.set(xlim=(0.035, 0.85), xticks=[0.1, 0.3, 0.5, 0.7], xlabel='Within-scene R² (–)')
        heading(a, ['Held-out years', 'Held-out spatial blocks'][j])
    lg = legend(f.axes[-2], [Line2D([], [], ls='', marker='o', ms=3, mfc='white', mec='#222222', label='Scene mean removed'), Line2D([], [], ls='', marker='o', ms=3, color='#222222', label='Scene and cover-type mean removed')], loc='lower left', bbox_to_anchor=(0, 1.08), ncol=2, borderaxespad=0)
    f.axes[-2].add_artist(lg)
    legend(f.axes[-2], [Patch(fc=c, label=g) for g, c in GC.items()], loc='upper right', bbox_to_anchor=(1, 0.82), handlelength=0.7)
    return {3: f.axes[0], 4: f.axes[1], 5: f.axes[2]}

def time_series_panels():
    ts = read(FROZEN / 'audit_data/Fig8b_series.csv')
    ts['date'] = pd.to_datetime(ts.date, format='mixed')
    f = figure(228)
    selected = [(15, 'Schechenfilz Nord', CLASSES[0]), (56, 'Les Vosges forest', CLASSES[1]), (6, 'Dagowsee', CLASSES[2])]
    for j, (sid, name, cl) in enumerate(selected):
        a = axes(f, 103, 23 + 29 * j, 68, 17)
        a2 = a.twinx()
        a2.spines['top'].set_visible(False)
        a2.spines['right'].set_visible(True)
        for trait, aa in [('LAI', a), ('Chl', a2)]:
            g = ts[ts.site_id.eq(sid) & ts.trait.eq(trait)]
            color = CURVE_COLORS[trait]
            rec = g[g.source.eq('reconstruction')].sort_values('date')
            ref = g[g.source.eq('reference')].sort_values('date')
            aa.fill_between(rec.date, rec.q25, rec.q75, color=color, alpha=0.12, lw=0)
            aa.plot(rec.date, rec['median'], color=color, lw=0.65, ls='-' if trait == 'LAI' else '--')
            aa.plot(ref.date, ref['median'], ls='', marker='o', ms=2.5, mfc='white', mec=color, mew=0.6)
            aa.set_ylim(0, 6 if trait == 'LAI' else 60)
            aa.set_yticks([0, 3, 6] if trait == 'LAI' else [0, 30, 60])
            aa.tick_params(axis='y', colors=color)
        a.set(xlim=(pd.Timestamp('2022-01-01'), pd.Timestamp('2026-12-31')), xticks=[pd.Timestamp(f'{y}-01-01') for y in range(2022, 2027)])
        a.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
        a.tick_params(axis='x', pad=4)
        a.set_ylabel('LAI (m² m⁻²)', color=CURVE_COLORS['LAI'])
        a2.set_ylabel('Chl (µg cm⁻²)', color=CURVE_COLORS['Chl'])
        heading(a, name + ' · ' + ('Grassland (218 pixels) and Cropland (428 pixels)' if sid == 6 else cl))
        if j < 2:
            a.set_xticklabels([])
        else:
            a.set_xlabel('Year')
        if j == 0:
            legend(a, [Line2D([], [], color='#333333', label='14-day reconstruction (median)'), Patch(fc='#BBBBBB', alpha=0.4, label='Band: interquartile range'), Line2D([], [], ls='', marker='o', mfc='white', mec='#333333', ms=3, label='References')], loc='lower left', bbox_to_anchor=(0, 1.55), borderaxespad=0)
    f.axes[4].set_title('Dagowsee · Grassland (218 pixels) and Cropland (428 pixels)', loc='left')
    return {i + 1: a for i, a in enumerate(f.axes)}

def spring_panels():
    curve = read(FROZEN / 'Fig8/Fig8_d_curves.csv')
    f = figure(228)
    for j, cl in enumerate([CLASSES[1], CLASSES[0]]):
        a = axes(f, 15 + j * 47, 177, 34, 37)
        for trait, ls in [('LAI', '-'), ('Chl', '--')]:
            col = CURVE_COLORS[trait]
            z = curve[curve.land_cover.eq(cl) & curve.trait.eq(trait) & curve.doy.between(60, 200)]
            rec = z[z.source.eq('reconstruction')]
            ref = z[z.source.eq('reference')]
            a.fill_between(rec.doy, rec.ci_low, rec.ci_high, color=col, alpha=0.12, lw=0)
            a.plot(rec.doy, rec.estimate, color=col, ls=ls)
            a.plot(ref.doy, ref.estimate, ls='', marker='o', ms=2.5, mfc='white', mec=col, mew=0.6)
        a.set(xlim=(60, 200), ylim=(-0.2, 1.4), xticks=[60, 100, 150, 200], yticks=[0, 0.5, 1], xlabel='Day of year', ylabel='Normalised trait' if not j else '')
        heading(a, cl)
        if j:
            a.set_yticklabels([])
        if not j:
            legend(a, [Line2D([], [], color=CURVE_COLORS['LAI'], label='LAI reconstruction'), Line2D([], [], color=CURVE_COLORS['Chl'], ls='--', label='Chl reconstruction'), Line2D([], [], ls='', marker='o', mfc='white', mec='#333333', ms=3, label='References'), Patch(fc='#BBBBBB', alpha=0.4, label='95% interval')], loc='lower left', bbox_to_anchor=(0, 1.22), ncol=2, borderaxespad=0)
    return {10: f.axes[0], 11: f.axes[1]}

def anomaly_panel():
    q = source(8)
    f = figure(130)
    classes_present = [c for c in CLASSES[:4] if c in q.land_cover.unique()]
    vals = np.r_[q.reference_LAI, q.prediction_LAI]
    plot_h = 96
    b = axes(f, 121.5, 6, 64.5, plot_h)
    b.set_label('anomaly scatter')
    limits = np.percentile(vals, [1, 99])
    span = limits[1] - limits[0]
    x = np.array(limits)
    for c in classes_present:
        g = q[q.land_cover.eq(c)]
        xx = g.reference_LAI.to_numpy()
        yy = g.prediction_LAI.to_numpy()
        xc = np.clip(xx, *limits)
        yc = np.clip(yy, *limits)
        b.scatter(xc, yc, s=13, marker=SHAPES[c], c=COLORS[c], alpha=1 if c in CLASSES[:2] else 0.4, ec='none', zorder=3)
        for xv, yv, xclip, yclip in zip(xx, yy, xc, yc):
            if xv != xclip or yv != yclip:
                vec = np.array([xv - xclip, yv - yclip])
                vec /= np.linalg.norm(vec)
                b.annotate('', xy=(xclip, yclip), xytext=(xclip - vec[0] * span * 0.05, yclip - vec[1] * span * 0.05), arrowprops=dict(arrowstyle='-|>', mutation_scale=8, color=COLORS[c], lw=0.7), annotation_clip=False)
    b.plot(x, x, c='#888888', ls='--', lw=0.5)
    s = read(FROZEN / 'Fig9/display_fit.csv').iloc[0]
    b.plot(x, s.intercept + s.slope * x, c='#222222', lw=0.8)
    b.set(xlim=limits, ylim=limits, xlabel='Reference LAI anomaly (m²/m²)', ylabel='Reconstruction anomaly (m²/m²)')
    b.xaxis.set_major_locator(mpl.ticker.FixedLocator([-0.5, 0, 0.5]))
    b.yaxis.set_major_locator(mpl.ticker.FixedLocator([-0.5, 0, 0.5]))
    stats = read(V10 / 'anomaly_statistics.csv')
    z = stats[stats.label.eq('P') & stats.trait.eq('LAI') & stats.subset.eq('all')].set_index('metric')
    slope = z.loc['Theil_Sen_slope']
    rho = z.loc['Spearman_rho', 'estimate']
    agree = z.loc['sign_agreement', 'estimate']
    label = f'Slope {slope.estimate:.2f} [{slope.ci_low:.2f}, {slope.ci_high:.2f}]\nSpearman ρ = {rho:.2f}\nSign agreement = {agree:.1%}\n36 strata · 136 stratum-years'
    b.text(0.98, 0.025, label, transform=b.transAxes, ha='right', va='bottom', linespacing=1.5)
    b.set_xlabel('References: LAI anomaly (m² m⁻²)')
    b.set_ylabel('Reconstruction anomaly (m² m⁻²)')
    return {2: b}

def paired_panels():
    d = old(12)
    f = figure(168)
    for j, k in enumerate(['pixel', 'date']):
        letter(f, 2 + 96 * j, 2, 'ab'[j], True)
        a = axes(f, 27 + 94 * j, 14, 64, 140)
        for i, (gap, c, m) in enumerate([(3, '#0072B2', 'o'), (5, '#CC6677', 's'), (10, '#009E73', '^')]):
            q = d[d.component.eq(k) & d.max_gap_days.eq(gap)].set_index('trait').loc[ORDER]
            points(a, q, np.arange(20) + (i - 1) * 0.22, color=c, marker=m)
        rowstyle(a, ORDER)
        zero(a)
        if j:
            a.set_yticklabels([])
        a.set(xlim=(-1.5, 1.05) if j else (-0.2, 1.05), xticks=[-1, -0.5, 0, 0.5, 1] if j else [0, 0.25, 0.5, 0.75, 1], xlabel='Scene-mean proxy (–)' if j else 'Within-pair correlation (–)')
    f.legend(handles=[Line2D([], [], ls='', marker=m, color=c, ms=3, label=f'≤{g} days') for g, c, m in [(3, '#0072B2', 'o'), (5, '#CC6677', 's'), (10, '#009E73', '^')]], loc='upper left', bbox_to_anchor=(0.14, 0.995), ncol=3, frameon=False)
    return dict(enumerate(f.axes))

def alltrait_panels():
    d = old(9)
    overall = source(3)
    f = figure(230)
    for j, (scope, k, title) in enumerate([('temporal', 'year', 'Between years'), ('temporal', 'date', 'Between dates'), ('temporal', 'pixel', 'Within scenes'), ('spatial', 'pixel', 'Within scenes: blocks')]):
        letter(f, 17 + 41 * j, 13, 'abcd'[j], True)
        a = axes(f, 25 + 41 * j, 20, 35, 84)
        for i, m in enumerate(MODELS):
            q = d[d.scope.eq(scope) & d.component.eq(k) & d.model.eq(m)].set_index('trait').loc[ORDER]
            points(a, q, np.arange(20) + (i - 1.5) * 0.15, model=m)
        rowstyle(a, ORDER)
        if j:
            a.set_yticklabels([])
        a.set(xlim=(-0.6, 1.05), xticks=[-0.5, 0, 0.5, 1], xlabel='Accuracy (–)')
        zero(a)
        heading(a, title)
    letter(f, 2, 118, 'e', True)
    scores = tab(overall, 'accuracy')
    bench = tab(overall, 'pixel_mean_benchmark')
    names = ['Mean of 20 traits'] + ORDER
    yy = np.arange(21)
    for j, metric in enumerate(['r2', 'nrmse_P95_P05']):
        a = axes(f, 30 + 84 * j, 133, 70, 83)
        for i, m in enumerate(MODELS):
            q = scores[scores.scope.eq('temporal') & scores.family.eq(m)].set_index('trait')
            v = np.r_[q[metric].mean(), q.loc[ORDER, metric]]
            a.plot(v, yy + (i - 1.5) * 0.13, ls='', marker=FM[m], ms=2.6, color=MC[m])
        q = scores[scores.scope.eq('spatial') & scores.family.eq('MLP')].set_index('trait')
        v = np.r_[q[metric].mean(), q.loc[ORDER, metric]]
        a.plot(v, yy + 0.31, ls='', marker=FM['MLP'], mfc=MC['MLP'], mec='#222222', ms=2.8, mew=0.6)
        q = bench.set_index('trait').loc[ORDER]
        v = q[metric].to_numpy()
        valid = v >= 0
        a.plot(v[valid], yy[1:][valid] + 0.43, ls='', marker='+', ms=3, color='#555555')
        if j == 0:
            for y in yy[1:][~valid] + 0.43:
                a.annotate('', xy=(0, y), xytext=(0.07, y), arrowprops=dict(arrowstyle='-|>', mutation_scale=6, lw=0.4, color='#555555'))
        rowstyle(a, names)
        if j:
            a.set_yticklabels([])
        a.set(xlim=(0, 1.05), xticks=[0, 0.25, 0.5, 0.75, 1], xlabel='Overall R² (–)' if j == 0 else 'nRMSE (P95 − P05; –)')
    f.legend(handles=model_handles(), loc='upper left', bbox_to_anchor=(0.13, 0.995), ncol=4, frameon=False, handlelength=1, handletextpad=0.4, columnspacing=0.8)
    legend(f.axes[-2], [Line2D([], [], ls='', marker='o', color=MC['MLP'], ms=3, label='MLP: held-out years'), Line2D([], [], ls='', marker='o', mfc=MC['MLP'], mec='#222222', ms=3, label='MLP: spatial blocks'), Line2D([], [], ls='', marker='+', color='#555555', ms=3, label='Pixel mean')], loc='lower left', bbox_to_anchor=(0, 1.02), ncol=3)
    cap = '**All-trait model comparisons retain the level-specific accuracy hierarchy.** (a) Between-year accuracy against the other-year site climatology. (b) Between-date accuracy against the other-year ±30-day seasonal climatology. (c) Within-scene accuracy on held-out years. (d) Within-scene accuracy on held-out spatial blocks. (e) Overall R² and P95–P05-normalised RMSE for the 20 traits and their mean, moved from the main spectral-information figure; the extra black-outlined filled MLP circles denote spatial blocks, and plus signs show the frozen pixel-mean benchmark, with left arrows for negative R². Model colours and shapes are fixed throughout: PLSR, grey squares; XGBoost, orange triangles; MLP, blue circles; Transformer, green diamonds. Whiskers in a–d are 95% whole-site bootstrap intervals; e retains the point estimates of the original display. Temporal year/within-scene support is 48,656 rows, 419 scenes and 37 sites; date-baseline support is 37,336 rows, 321 scenes and 33 sites; spatial support is 49,525 rows, 426 scenes and 41 sites. Stochastic predictions average seeds 42–46. The pixel-mean benchmark is evaluated on its original smaller support. ' + FULL
    return dict(enumerate(f.axes))

def si10_panels():
    d = read(NEW_SI / 'FigS15.csv')
    f = figure(99)
    a = axes(f, 15, 10, 44, 49)
    letter(f, 2, 2, 'a', True)
    subsets = ['All scenes', 'May–September', 'Solar zenith <50°', 'Snow-free']
    for j in range(3):
        q = d[d.kind.eq('variance') & d.metric.eq('Temporal / all spatial variance') & d.PC.eq(j + 1)].set_index('subset').loc[subsets]
        x = np.arange(4) + (j - 1) * 0.18
        a.errorbar(x, q.estimate, yerr=[q.estimate - q.ci_low, q.ci_high - q.estimate], fmt=['o', 's', '^'][j], ms=3, lw=0.6, mfc='white', color=PC_COLORS[j], label=f'PC{j + 1}')
    a.set(xticks=range(4), xticklabels=['All', 'May–Sep', 'Zenith\n<50°', 'Snow-\nfree'], ylabel='Temporal / all spatial variance', ylim=(0, 0.46), yticks=[0, 0.1, 0.2, 0.3, 0.4])
    legend(a, loc='upper left', ncol=3, handlelength=0.7, columnspacing=0.5)
    a = axes(f, 141, 10, 46, 49)
    letter(f, 127, 2, 'c', True)
    for si, src in enumerate(['reference', 'reconstruction']):
        for ki, subset in enumerate(['All scenes', 'May–September']):
            q = d[d.kind.eq('amplitude_ratio') & d.source.eq(src) & d.subset.eq(subset)].set_index('trait').loc[['LAI', 'Chl', 'PC2']]
            x = np.arange(3) + (si * 2 + ki - 1.5) * 0.12
            a.errorbar(x, q.estimate, yerr=[q.estimate - q.ci_low, q.ci_high - q.estimate], fmt=['o', 's'][ki], ms=3, mfc='white' if si == 0 else '#555555', mec='#555555', color='#555555', lw=0.6, label=('References' if si == 0 else 'Reconstruction') + ', ' + ('all' if ki == 0 else 'May–Sep'))
    a.axhline(1, color='#888888', ls='--', lw=0.5)
    a.set(xticks=range(3), xticklabels=['LAI', 'Chlorophyll', 'PC2'], ylabel='Needleleaf / broadleaf amplitude ratio', yticks=[0.4, 0.7, 1, 1.3])
    legend(a, loc='upper left', bbox_to_anchor=(0, -0.27), borderaxespad=0)
    return {0: f.axes[0], 2: f.axes[1]}
