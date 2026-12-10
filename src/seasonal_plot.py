from src.plotting import *
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch,FancyArrowPatch
from matplotlib.colors import to_rgb,to_hex,ListedColormap
CLASSES=['Needleleaf forest','Broadleaf forest','Grassland','Cropland']
COLORS.update(Grassland='#EE7733',Cropland='#332288');SHAPES.update(Grassland='s',Cropland='X')
PC_MARKERS=['o','s','^'];LEVELS=['site','year','date','pixel']
est=read(DATA/'intermediate/level_pca/panel_a_estimates.csv')
loops=read(DATA/'intermediate/level_pca/panel_c_stored_monthly_medians.csv')
def pc_handles():
    return [Line2D([], [], color=c, marker=m, ms=3, label=f'PC{j + 1}') for j, (c, m) in enumerate(zip(PC_COLORS, PC_MARKERS))]

def class_handles():
    return [Line2D([], [], color=COLORS[c], marker=SHAPES[c], ls='', ms=3.4, label=c) for c in CLASSES]

def class_a(f):
    f.legend(handles=pc_handles(), loc='upper left', bbox_to_anchor=(18 / 190, 1 - 3 / 170), ncol=3, frameon=False, borderaxespad=0, handlelength=1, handletextpad=0.4, columnspacing=0.8)
    for i, cl in enumerate(CLASSES):
        a = axes(f, 18 + i % 2 * 43, 20 + i // 2 * 31, 34, 19)
        for j, (c, m) in enumerate(zip(PC_COLORS, PC_MARKERS)):
            q = est[est.cover.eq(cl) & est.PC.eq(j + 1)].set_index('component').loc[LEVELS]
            y = q.estimate.to_numpy() * 100
            y[q.omitted.to_numpy()] = np.nan
            x = np.arange(4) + (j - 1) * 0.07
            a.plot(x, y, color=c, lw=0.7, solid_capstyle='round')
            for k, lev in enumerate(LEVELS):
                r = q.loc[lev]
                if r.omitted:
                    continue
                a.vlines(x[k], r.ci_low * 100, r.ci_high * 100, color=c, lw=0.5)
                a.plot(x[k], r.estimate * 100, marker=m, ms=3.0, mfc='white' if r.open_symbol else c, mec=c, mew=0.6)
        a.set(xlim=(-0.4, 3.4), ylim=(0, 100), yticks=[0, 40, 80], xticks=range(4), xticklabels=['Sites', 'Years', 'Dates', 'Scenes'])
        a.tick_params(axis='x', labelsize=7.5, pad=2)
        if i % 2:
            a.tick_params(labelleft=False)
        a.set_title(cl, loc='left', fontsize=8, color=COLORS[cl], pad=3)
    f.text(4 / 190, 1 - 43 / 170, 'Share of variance (%)', fontsize=9, rotation=90, ha='center', va='center')
    label(f, 18, 76, 'Open: congruence < 0.95\nwith all-pixel overall axis', fontsize=8)

def rgb_lab(rgb):
    a = np.asarray(rgb)
    a = np.where(a > 0.04045, ((a + 0.055) / 1.055) ** 2.4, a / 12.92)
    xyz = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.072175], [0.0193339, 0.119192, 0.9503041]]) @ a
    x = xyz / np.array([0.95047, 1, 1.08883])
    d = 6 / 29
    v = np.where(x > d ** 3, np.cbrt(x), x / (3 * d * d) + 4 / 29)
    return np.array([116 * v[1] - 16, 500 * (v[0] - v[1]), 200 * (v[1] - v[2])])

def lab_rgb(lab):
    L, a, b = lab
    v = np.array([(L + 16) / 116 + a / 500, (L + 16) / 116, (L + 16) / 116 - b / 200])
    d = 6 / 29
    xyz = np.where(v > d, v ** 3, 3 * d * d * (v - 4 / 29)) * np.array([0.95047, 1, 1.08883])
    rgb = np.linalg.inv(np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.072175], [0.0193339, 0.119192, 0.9503041]])) @ xyz
    return np.where(rgb > 0.0031308, 1.055 * np.maximum(rgb, 0) ** (1 / 2.4) - 0.055, 12.92 * rgb)

def ramp(cl, t):
    base = rgb_lab(to_rgb(COLORS[cl]))
    L = (72 if cl == 'Broadleaf forest' else 76) * (1 - t) + (32 if cl == 'Broadleaf forest' else 34) * t
    lo, hi = (0.0, 1.0)
    for _ in range(24):
        scale = (lo + hi) / 2
        rgb = lab_rgb([L, base[1] * scale, base[2] * scale])
        if np.all((rgb >= 0) & (rgb <= 1)):
            lo = scale
        else:
            hi = scale
    return np.clip(lab_rgb([L, base[1] * lo, base[2] * lo]), 0, 1)

def controls(xy, i):
    p0 = xy[i]
    p1 = xy[(i + 1) % 12]
    t0 = 0.6 * (xy[(i + 1) % 12] - xy[(i - 1) % 12]) / 2
    t1 = 0.6 * (xy[(i + 2) % 12] - xy[i]) / 2
    return np.array([p0, p0 + t0 / 3, p1 - t1 / 3, p1])

def bezier(p, t):
    return (1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t * t * p[2] + t ** 3 * p[3]

def panel_c(f):
    a = axes(f, 18, 98, 76, 61)
    allxy = []
    for cl in CLASSES:
        q = loops[loops.land_cover.eq(cl)].pivot(index='month', columns='axis', values='median')[['PC1', 'PC2']].sort_index()
        assert q.index.tolist() == list(range(1, 13)) and q.notna().all().all()
        xy = q.to_numpy()
        allxy.append(xy)
        for i in range(12):
            p = controls(xy, i)
            for k in range(20):
                t0 = k / 20
                t1 = (k + 1) / 20
                tm = (t0 + t1) / 2
                v0 = bezier(p, t0)
                v1 = bezier(p, t1)

                def deriv(t):
                    return 3 * (1 - t) ** 2 * (p[1] - p[0]) + 6 * (1 - t) * t * (p[2] - p[1]) + 3 * t * t * (p[3] - p[2])
                sub = [v0, v0 + deriv(t0) * (t1 - t0) / 3, v1 - deriv(t1) * (t1 - t0) / 3, v1]
                col = ramp(cl, min((i + tm) / 11, 1))
                a.add_patch(PathPatch(MplPath(sub, [MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4]), fill=False, color=col, lw=1.8, capstyle='round', joinstyle='round', zorder=2))
        for i, p in enumerate(xy):
            a.plot(*p, marker=SHAPES[cl], ls='', ms=2.7, mfc=ramp(cl, i / 11), mec=ramp(cl, i / 11), mew=0.35, zorder=4)
        p = controls(xy, 5)
        path = [bezier(p, 0.28), bezier(p, 0.43), bezier(p, 0.58), bezier(p, 0.73)]
        a.add_patch(FancyArrowPatch(path=MplPath(path, [MplPath.MOVETO, MplPath.LINETO, MplPath.LINETO, MplPath.LINETO]), arrowstyle='-|>', mutation_scale=9, lw=1.8, color=ramp(cl, 5.5 / 11), capstyle='round', joinstyle='round', zorder=5))
    xy = np.concatenate(allxy)
    a.set(xlim=(min(-3, np.nanmin(xy[:, 0]) - 0.2), max(4.3, np.nanmax(xy[:, 0]) + 0.2)), ylim=(min(-2.3, np.nanmin(xy[:, 1]) - 0.2), max(2.1, np.nanmax(xy[:, 1]) + 0.2)), xticks=[-2, 0, 2, 4], yticks=[-2, -1, 0, 1, 2], xlabel='PC1', ylabel='PC2')
    legend(a, class_handles(), loc='lower left', bbox_to_anchor=(0, 1.025), borderaxespad=0, ncol=2)
    key = axes(f, 20, 100, 24, 1.4)
    key.imshow(np.linspace(0.78, 0.28, 240)[None, :], cmap='gray', vmin=0, vmax=1, aspect='auto', extent=[1, 12, 0, 1])
    key.set_axis_off()
    label(f, 20, 102, 'Jan', fontsize=7.5)
    label(f, 44, 102, 'Dec', fontsize=7.5, ha='right')
    label(f, 46, 99.5, 'Month', fontsize=8)
    return a