from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.style import *
CLASSES = ['Needleleaf forest', 'Broadleaf forest', 'Grassland', 'Cropland', 'Other cover']
d = source(1)
s = d[d.record_type.eq('site')].copy()
s.loc[s.igbp.eq('GRA'), 'land_cover'] = 'Grassland'
s.loc[s.igbp.eq('CRO'), 'land_cover'] = 'Cropland'
e = d[d.record_type.eq('scene')].copy()
e.land_cover = e.site_id.map(s.set_index('site_id').land_cover)
months = []
for cl in CLASSES:
    z = e[e.land_cover.eq(cl)]
    for mo in range(1, 13):
        months.append(dict(record_type='class_month', land_cover=cl, month=mo, n_scenes=int(z.month.eq(mo).sum()), n_sites=z.loc[z.month.eq(mo), 'site_id'].nunique()))
d = pd.concat([s, e, pd.DataFrame(months)], ignore_index=True)
d.to_csv(CURRENT / 'Fig1_split.csv', index=False)
d = read(FROZEN / 'Fig5/Fig5_b.csv')
q = d[d.table.eq('ladder') & d.family.eq('MLP') & d.component.eq('total')].set_index('arm').loc[['A1', 'A2', 'A3']]
v = np.r_[1, q.estimate]
lo = np.r_[1, q.seed_min]
hi = np.r_[1, q.seed_max]
pd.DataFrame(dict(step=['EnMAP spectrum', 'EnMAP resampled to Sentinel-2 bands', 'Observed single-date Sentinel-2', 'Sentinel-2 with temporal, spatial and soil inputs'], mean=v, seed_min=lo, seed_max=hi)).to_csv(CURRENT / 'ladder.csv', index=False)
