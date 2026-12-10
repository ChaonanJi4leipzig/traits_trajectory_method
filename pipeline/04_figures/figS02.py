from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.plotting import *
mpl.rcParams.update({'font.size': 7.5, 'axes.labelsize': 8, 'axes.titlesize': 8, 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'legend.fontsize': 7.5})

def s2():
    d = old(4)
    d = d[d.data_table.eq('FigS4')]
    f = figure(88)
    variants = [('All pixels', 'pixel'), ('All pixels', 'pooled_month_equal'), ('All pixels', 'site_month_equal'), ('Physical mask', 'pixel'), ('Physical mask', 'pooled_month_equal'), ('Physical mask', 'site_month_equal')]
    for j, (metric, title) in enumerate([('Temporal / between-site variance', 'Temporal / between-site\nvariance (ratio)'), ('Temporal / all spatial variance', 'Temporal / spatial\nvariance (ratio)'), ('MLP between-date variance retained', 'MLP between-date\nvariance retained (ratio)')]):
        letter(f, [2, 88, 138][j], 2, 'abc'[j], True, size=8)
        a = axes(f, 45 + 50 * j, 17, 40, 55)
        if j == 2:
            q = d[d.metric.eq(metric)].sort_values('PC')
            for i, r in enumerate(q.itertuples()):
                points(a, q.iloc[[i]], np.array([i]), color=PC_COLORS[i], marker=['o', 's', '^'][i])
            rowstyle(a, ['PC1', 'PC2', 'PC3'], False)
            a.set(xlim=(0, 1.2), xticks=[0, 0.4, 0.8, 1.2], xlabel=title)
            continue
        for pc in [1, 2, 3]:
            q = d[d.metric.eq(metric) & d.PC.eq(pc)].set_index(['mask', 'weighting']).loc[variants]
            points(a, q, np.arange(6) + (pc - 2) * 0.19, color=PC_COLORS[pc - 1], marker=['o', 's', '^'][pc - 1])
        rowstyle(a, ['All pixels\npixel weights', 'All pixels\nmonth-equal weights', 'All pixels\nsite–month-equal weights', 'Physical mask\npixel weights', 'Physical mask\nmonth-equal weights', 'Physical mask\nsite–month-equal weights'], False)
        if j:
            a.set_yticklabels([])
        a.set(xlabel=title)
        lim = 5.5 if j == 0 else 0.7 if j == 1 else 1.2
        a.set(xlim=(0, lim), xticks=[0, 1.5, 3, 4.5] if j == 0 else [0, 0.2, 0.4, 0.6] if j == 1 else [0, 0.4, 0.8, 1.2])
    legend(f.axes[0], [Line2D([], [], ls='', marker=m, color=c, ms=3, label=f'PC{i + 1}') for i, (c, m) in enumerate(zip(PC_COLORS, ['o', 's', '^']))], loc='lower left', bbox_to_anchor=(0, 1.04), ncol=3)
    save_figure(f, 'FigS2', 600)
s2()
