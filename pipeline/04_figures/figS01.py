from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.plotting import *
mpl.rcParams.update({'font.size': 7.5, 'axes.labelsize': 8, 'axes.titlesize': 8, 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'legend.fontsize': 7.5})

def s1():
    d = read(NEW_SI / 'FigS1.csv')
    mass = source(6)
    mass = mass[mass.panel.eq('b')]
    f = figure(230)
    letter(f, 2, 2, 'a', True, size=8)
    load = d[d.kind.eq('loading')]
    stat = d[d.kind.eq('weighting_statistic')]
    for j in range(3):
        a = axes(f, 26 + 55 * j, 15, 49, 65)
        q = load[load.PC.eq(j + 1)].set_index('trait').loc[ORDER]
        a.barh(np.arange(20), q.pixel_loading, color=[TC[t] for t in ORDER], height=0.62, lw=0)
        a.plot(q.equal_site_loading, np.arange(20), ls='', marker='o', ms=2.5, mfc='white', mec='#222222', mew=0.5)
        rowstyle(a, ORDER, False)
        if j:
            a.set_yticklabels([])
        a.set(xlim=(-0.7, 0.7), xticks=[-0.5, 0, 0.5], xlabel='Loading (–)' if j == 1 else '')
        z = stat[stat.PC.eq(j + 1) & stat.metric.eq('Tucker congruence')].iloc[0]
        ang = stat[stat.PC.eq(j + 1) & stat.metric.eq('Individual-axis angle (degrees)')].iloc[0]
        heading(a, f'PC{j + 1}; Tucker = {z.estimate:.4f}\nAngle = {ang.estimate:.2f}°')
        zero(a)
    legend(f.axes[0], [Patch(fc='#999999', label='Pixel-weighted fit'), Line2D([], [], ls='', marker='o', mfc='white', mec='#222222', ms=3, label='Site-equal fit')], loc='lower left', bbox_to_anchor=(0, 1.12), ncol=2)
    letter(f, 2, 94, 'b', True, size=8)
    a = axes(f, 16, 104, 169, 26)
    q = d[d.kind.eq('trait_omission_rotation')].set_index('omitted_trait').loc[ORDER].reset_index()
    a.bar(np.arange(20), q.estimate, color=[TC[t] for t in q.omitted_trait], width=0.65, lw=0)
    a.errorbar(np.arange(20), q.estimate, yerr=[q.estimate - q.ci_low, q.ci_high - q.estimate], fmt='none', ecolor='#444444', lw=0.5, capsize=1)
    a.axhline(3, color='#777777', ls='--', lw=0.5)
    a.set(xticks=np.arange(20), xticklabels=q.omitted_trait, xlim=(-0.6, 19.6), ylim=(0, 24), yticks=[0, 5, 10, 15, 20], ylabel='Plane rotation (°)')
    a.tick_params(axis='x', labelrotation=90)
    letter(f, 2, 153, 'c', True, size=8)
    for j in range(3):
        a = axes(f, 26 + 55 * j, 163, 49, 56)
        q = mass[mass.quantity.eq('loading') & mass.PC.eq(j + 1)].set_index('trait').loc[ORDER]
        a.barh(np.arange(20), q.estimate, color=[TC[t] for t in ORDER], height=0.62, lw=0)
        a.hlines(np.arange(20), q.ci_low, q.ci_high, color='#555555', lw=0.45)
        rowstyle(a, ORDER, False)
        if j:
            a.set_yticklabels([])
        a.set(xlim=(-0.7, 0.7), xticks=[-0.5, 0, 0.5], xlabel='Loading (–)' if j == 1 else '')
        zero(a)
        v = mass[mass.quantity.eq('variance_share') & mass.PC.eq(j + 1)].estimate.iloc[0]
        heading(a, f'PC{j + 1} ({v:.1%})')
    save_figure(f, 'FigS1', 600)
s1()
