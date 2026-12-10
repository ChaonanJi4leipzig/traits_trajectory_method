from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.plotting import *
mpl.rcParams.update({'font.size': 7.5, 'axes.labelsize': 8, 'axes.titlesize': 8, 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'legend.fontsize': 7.5})

def s10():
    d = read(NEW_SI / 'FigS10.csv')
    f = figure(174)
    lo = min(-0.05, d.ci_low.min() - 0.035)
    hi = max(0.85, d.ci_high.max() + 0.035)
    for j, scope in enumerate(['temporal', 'spatial']):
        letter(f, 2 + 94 * j, 2, 'ab'[j], True, size=8)
        a = axes(f, 26 + 85 * j, 26, 72, 135)
        hs = []
        for k, cl in enumerate(CLASSES[:3]):
            q = d[d.scope.eq(scope) & d.land_cover.eq(cl)].set_index('trait').loc[ORDER]
            points(a, q, np.arange(20) + (k - 1) * 0.22, color=COLORS[cl], marker=SHAPES[cl])
            r = q.iloc[0]
            hs.append(Line2D([], [], ls='', color=COLORS[cl], marker=SHAPES[cl], ms=3, label=f'{cl}: {r.n_pixels:,} / {r.n_scenes} / {r.n_sites}'))
        rowstyle(a, ORDER)
        zero(a)
        a.set(xlim=(lo, hi), xticks=[0, 0.2, 0.4, 0.6, 0.8], xlabel='R²')
        heading(a, ['Held-out years', 'Held-out spatial blocks'][j])
        legend(a, hs, loc='lower left', bbox_to_anchor=(0, 1.07), borderaxespad=0, title='Pixel-date rows / scenes / sites', title_fontsize=7.5)
    save_figure(f, 'FigS9', 600)
s10()
