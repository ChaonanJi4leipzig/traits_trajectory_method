from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.plotting import *
CLASSES=['Needleleaf forest','Broadleaf forest','Grassland','Cropland','Other cover']
COLORS.update(Grassland='#EE7733',Cropland='#332288');SHAPES.update(Grassland='s',Cropland='X')
def fig1():
    d = read(CURRENT/'Fig1_split.csv')
    s = d[d.record_type.eq('site')]
    m = d[d.record_type.eq('class_month')]
    e = d[d.record_type.eq('scene')]
    f = figure(133)
    letter(f,3,18,'a')
    letter(f,94,18,'b')
    a = axes(f, 13, 19, 78, 107)
    a.set_label('sites map')
    import shapefile
    from shapely.geometry import shape, box
    geo = V10/'natural_earth'
    for sub, col, lw in [('physical/ne_50m_land', '#EEEEEB', 0.2), ('cultural/ne_50m_admin_0_boundary_lines_land', None, 0.25)]:
        p = geo / (sub + '.shp')
        for ext in ['.shp', '.shx', '.dbf']:
            assert p.with_suffix(ext).exists()
        reader = shapefile.Reader(str(p))
        clip = box(-12, 34, 32, 71)
        for g in reader.shapes():
            geom = shape(g.__geo_interface__)
            if not geom.intersects(clip):
                continue
            geom = geom.intersection(clip)
            geoms = list(geom.geoms) if hasattr(geom, 'geoms') else [geom]
            for z in geoms:
                if z.geom_type == 'Polygon':
                    patch = Polygon(np.array(z.exterior.coords), fc=col, ec='#B8B8B2', lw=lw, zorder=-3)
                    patch._container = True
                    a.add_patch(patch)
                elif z.geom_type == 'LineString':
                    line, = a.plot(*np.array(z.coords).T, c='#BBBBB5', lw=lw, zorder=-2)
                    line._container = True
    upper = np.array([2, 5, 10, 20, 43])
    sizes = np.array([10, 16, 24, 34, 46])
    for r in s.itertuples():
        a.plot([r.longitude, r.display_longitude], [r.latitude, r.display_latitude], c='#777777', lw=0.35, zorder=1)
        c = r.land_cover
        a.scatter(r.display_longitude, r.display_latitude, s=sizes[np.searchsorted(upper, r.n_scenes)], marker=SHAPES[c], c=COLORS[c], ec='#333333', lw=0.3, zorder=4)
    a.set(xlim=(-12, 32), ylim=(34, 71), xticks=[-10, 0, 10, 20, 30], yticks=[40, 50, 60, 70], xlabel='Longitude (°E)', ylabel='Latitude (°N)')
    a.set_aspect(1.25)
    f.legend(handles=class_handles(CLASSES), loc='upper left', bbox_to_anchor=(13/190,1-2/133), ncol=5, frameon=False, borderpad=0, borderaxespad=0, columnspacing=1.2, handletextpad=.45, handlelength=1)
    handles = [Line2D([], [], ls='', marker='o', ms=np.sqrt(v), mfc='#CCCCCC', mec='#555555', mew=0.3, label=l) for v, l in zip(sizes, ['1–2', '3–5', '6–10', '11–20', '21–43'])]
    f.canvas.draw()
    map_top=a.get_position().y1
    f.legend(handles=handles, loc='lower left', bbox_to_anchor=(39/190,map_top+1.5/133), ncol=5, frameon=False, borderpad=0, borderaxespad=0, columnspacing=.8, handlelength=1, handletextpad=.4)
    f.text(13/190,map_top+1.5/133,'EnMAP scenes',va='bottom')
    for i, c in enumerate(CLASSES):
        b = axes(f, 104, 19 + i * 22, 82, 17)
        b.set_label('monthly ' + c)
        q = m[m.land_cover.eq(c)].sort_values('month')
        b.bar(q.month, q.n_scenes, color=[COLORS[c] if 4 <= v <= 10 else mpl.colors.to_rgba(COLORS[c], 0.35) for v in q.month], width=0.8, lw=0)
        count = int(q.n_scenes.sum())
        sites = s[s.land_cover.eq(c)].shape[0]
        winter = int(q.loc[q.month.isin([11, 12, 1, 2, 3]), 'n_scenes'].sum())
        b.set(xlim=(0.35, 12.65), ylim=(0, max(34, float(q.n_scenes.max()) * 2.5)), xticks=[1, 4, 7, 10], xticklabels=['Jan', 'Apr', 'Jul', 'Oct'], yticks=[0, 20, 40] if q.n_scenes.max() < 35 else [0, 50, 100])
        b.text(0.015, 0.96, c, transform=b.transAxes, va='top')
        b.text(0.985, 0.96, f'Nov–Mar: {winter}', transform=b.transAxes, va='top', ha='right')
        b.text(0.985, 0.72, f'{count} scenes · {sites} sites', transform=b.transAxes, ha='right', va='top')
        b.plot(0.025, 0.73, marker=SHAPES[c], c=COLORS[c], ms=3, transform=b.transAxes, clip_on=False)
        if i == 4:
            b.set_xlabel('Month')
    label(f,95,68,'EnMAP scenes',rotation=90,fontsize=9)
    save_figure(f,'Fig1')

fig1()
