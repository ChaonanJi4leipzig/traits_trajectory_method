from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.plotting import *
mpl.rcParams.update({'font.size': 7.5, 'axes.labelsize': 8, 'axes.titlesize': 8, 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'legend.fontsize': 7.5})

def s13():
    d = read(NEW_SI / 'FigS13.csv')
    amps = d[d.kind.eq('amplitude')]
    ratios = d[d.kind.eq('amplitude_ratio')]
    f = figure(180, w=90)
    letter(f, 2, 3, 'a', True, size=8)
    for j, t in enumerate(['LAI', 'Chl']):
        a = axes(f, 16 + 44 * j, 15, 27, 56)
        for ci, cl in enumerate(CLASSES[:2]):
            for si, src in enumerate(['reference', 'reconstruction']):
                for pi, pur in enumerate(['pure', 'mixed']):
                    r = amps[amps.trait.eq(t) & amps.land_cover.eq(cl) & amps.source.eq(src) & amps.scope.eq(pur)].iloc[0]
                    x = ci + (si * 2 + pi - 1.5) * 0.11
                    a.errorbar(x, r.estimate, yerr=[[r.estimate - r.ci_low], [r.ci_high - r.estimate]], fmt=SHAPES[cl], ms=3 if pur == 'pure' else 2, mfc='white' if src == 'reference' else COLORS[cl], mec=COLORS[cl], ecolor=COLORS[cl], mew=0.6, lw=0.6, linestyle='none', elinewidth=0.6 if pur == 'pure' else 0.35)
        a.set(xticks=[0, 1], xticklabels=['Needleleaf\nforest', 'Broadleaf\nforest'], xlim=(-0.5, 1.5), ylim=(0, amps[amps.trait.eq(t)].ci_high.max() * 1.08), yticks=[0, 0.5, 1, 1.5, 2] if t == 'LAI' else [0, 5, 10, 15, 20], ylabel='LAI amplitude (m² m⁻²)' if t == 'LAI' else 'Chlorophyll amplitude (µg cm⁻²)')
    handles = [Line2D([], [], ls='', marker=mk, ms=3 if pur == 'pure' else 2, mfc='white' if src == 'reference' else '#555555', mec='#555555', label=('References' if src == 'reference' else 'Reconstruction') + ', ' + pur) for src in ['reference', 'reconstruction'] for pur, mk in [('pure', 'o'), ('mixed', 'o')]]
    f.legend(handles=handles, loc='upper left', bbox_to_anchor=(0.14, 0.55), ncol=1, frameon=False)
    letter(f, 2, 109, 'b', True, size=8)
    a = axes(f, 18, 119, 67, 46)
    for si, src in enumerate(['reference', 'reconstruction']):
        for pi, pur in enumerate(['pure', 'mixed']):
            q = ratios[ratios.source.eq(src) & ratios.scope.eq(pur)].set_index('trait').loc[['LAI', 'Chl']]
            x = np.arange(2) + (si * 2 + pi - 1.5) * 0.1
            a.errorbar(x, q.estimate, yerr=[q.estimate - q.ci_low, q.ci_high - q.estimate], fmt='o', ms=3 if pur == 'pure' else 2, mfc='white' if src == 'reference' else '#555555', mec='#555555', color='#555555', lw=0.6)
    a.axhline(1, color='#888888', ls='--', lw=0.5)
    a.set(xticks=[0, 1], xticklabels=['LAI', 'Chlorophyll'], xlim=(-0.45, 1.45), ylim=(0.25, 1.05), yticks=[0.4, 0.6, 0.8, 1], ylabel='Needleleaf / broadleaf amplitude ratio')
    save_figure(f, 'FigS12', 600)
s13()
