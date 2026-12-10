from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.plotting import *
mpl.rcParams.update({'font.size': 7.5, 'axes.labelsize': 8, 'axes.titlesize': 8, 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'legend.fontsize': 7.5})

def s7():
    d = old(11)
    summary = d[d.data_table.eq('FigS11')]
    f = figure(75)
    for j, k in enumerate(['date', 'pixel']):
        letter(f, 2 + 96 * j, 2, 'ab'[j], True, size=8)
        a = axes(f, 30 + 94 * j, 14, 62, 47)
        q = summary[summary.component.eq(k)].set_index('group').loc[['T', 'S', 'G']]
        points(a, q, np.arange(3), color=MC['MLP'])
        rowstyle(a, ['Temporal context', 'Spatial context', 'Genus context'], False)
        zero(a)
        a.set(xlim=(-0.21, 0.08) if not j else (-0.015, 0.045), xticks=[-0.2, -0.1, 0, 0.05] if not j else [0, 0.01, 0.02, 0.03, 0.04], xlabel='Shapley accuracy gain (–)')
        heading(a, ['Between dates', 'Within scenes'][j])
        if j:
            a.set_yticklabels([])
    save_figure(f, 'FigS5', 600)
s7()
