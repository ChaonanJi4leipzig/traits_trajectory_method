from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.plotting import *
mpl.rcParams.update({'font.size': 7.5, 'axes.labelsize': 8, 'axes.titlesize': 8, 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'legend.fontsize': 7.5})

def s3():
    d = old(5)
    load = d[d.data_table.eq('FigS5')]
    tail = d[d.data_table.eq('FigS5_tail')]
    f = figure(180)
    letter(f, 2, 2, 'a', True, size=8)
    for j in range(3):
        a = axes(f, 26 + 55 * j, 13, 49, 73)
        for k, mask in enumerate(['All pixels', 'Physical mask']):
            q = load[load.PC.eq(j + 1) & load['mask'].eq(mask)].set_index('trait').loc[ORDER]
            a.plot(q.loading, np.arange(20) + (k - 0.5) * 0.23, ls='', marker=['o', 's'][k], ms=3, mfc='white' if k else '#444444', mec='#444444', mew=0.5)
        rowstyle(a, ORDER)
        zero(a)
        if j:
            a.set_yticklabels([])
        a.set(xlim=(-0.7, 0.7), xticks=[-0.5, 0, 0.5], xlabel='Loading (–)')
        heading(a, f'PC{j + 1}')
    legend(f.axes[0], [Line2D([], [], ls='', marker='o', color='#444444', ms=3, label='All pixels'), Line2D([], [], ls='', marker='s', mfc='white', mec='#444444', ms=3, label='Physical mask')], loc='lower left', bbox_to_anchor=(0, 1.1), ncol=2)
    for j, (col, lab, lim, ticks) in enumerate([('LAI', 'LAI (m² m⁻²)', (0, 8), [0, 2, 4, 6, 8]), ('NDVI', 'NDVI (–)', (-0.3, 1), [0, 0.3, 0.6, 0.9])]):
        letter(f, 2 + 96 * j, 104, 'bc'[j], True, size=8)
        a = axes(f, 18 + 94 * j, 113, 73, 53)
        good = ~tail.mask_main.astype(str).str.lower().eq('true')
        a.scatter(tail.loc[good, col], tail.loc[good, 'PC1'], s=1, color='#B7B7B7', alpha=0.3, lw=0, rasterized=False)
        a.scatter(tail.loc[~good, col], tail.loc[~good, 'PC1'], s=2, facecolors='none', edgecolors='#555555', alpha=0.3, lw=0.25)
        high = tail.tail_overall.astype(str).str.lower().eq('true')
        a.scatter(tail.loc[high, col], tail.loc[high, 'PC1'], s=6, facecolors='none', edgecolors='#6B3F25', lw=0.35)
        a.set(xlabel=lab, ylabel='PC1 (score)', xlim=lim, xticks=ticks, yticks=[-5, 0, 5, 10, 15])
    save_figure(f, 'FigS3', 600)
s3()
