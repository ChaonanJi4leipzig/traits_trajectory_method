from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.seasonal_plot import *
latest = figure(170)
panel_c(latest)
latest_axes = list(latest.axes)
f8 = figure(91)
f = f8
letter(f8, 2, 2, 'a')
letter(f8, 94, 2, 'b')
d = read(CURRENT / 'stability_split.csv').rename(columns={'trait': 'variable', 'estimate': 'value'})
a = axes(f, 18, 26, 61, 53)
for j in range(3):
    q = d[d.variable.eq('PC' + str(j + 1))].set_index('sub_item').loc[['all', 'May_September']]
    x = np.arange(2) + (j - 1) * 0.16
    a.errorbar(x, q.value, yerr=[q.value - q.ci_low, q.ci_high - q.value], fmt=['o', 's', '^'][j], color=PC_COLORS[j], ms=3.5, lw=0.6)
a.set(yscale='log', ylim=(0.05, 4.2), xlim=(-0.4, 1.4), xticks=[0, 1], xticklabels=['All scenes', 'May–September'], yticks=[0.1, 0.3, 1, 3], ylabel='Temporal variance /\nvariance between groups')
a.yaxis.set_major_formatter(mpl.ticker.StrMethodFormatter('{x:g}'))
a.axhline(1, color='#888888', ls='--', lw=0.6, zorder=0)
legend(a, [Line2D([], [], ls='', marker=m, color=c, ms=3, label='PC' + str(j + 1)) for j, (c, m) in enumerate(zip(PC_COLORS, ['o', 's', '^']))], loc='upper right', ncol=3)
relocate(latest_axes[0], f8, 109, 19, 76, 61, 'Fig8b latest loops')
relocate(latest_axes[1], f8, 111, 21, 24, 1.4, 'Fig8b month key')
label(f8, 111, 23, 'Jan', fontsize=7.5)
label(f8, 135, 23, 'Dec', fontsize=7.5, ha='right')
label(f8, 137, 20.5, 'Month', fontsize=8)
save_figure(f8, 'Fig8')
