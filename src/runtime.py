"""Confine writes, caches and CPU resources before importing numerical libraries."""
import os, sys, json
from pathlib import Path
from config import *
sys.dont_write_bytecode = True
os.nice(max(0, 19-os.nice(0)))
os.sched_setaffinity(0, sorted(os.sched_getaffinity(0))[:8])
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','NUMBA_NUM_THREADS','BLOSC_NTHREADS','GDAL_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:
    os.environ[key]='1'
os.environ.update(CUDA_VISIBLE_DEVICES='',MPLCONFIGDIR=str(WORK/'mpl'),XDG_CACHE_HOME=str(WORK/'cache'),TMPDIR=str(WORK/'tmp'),PYTHONDONTWRITEBYTECODE='1')
def confined(p):
    if isinstance(p, (str, bytes, os.PathLike)):
        target = Path(os.fsdecode(p)).resolve()
        if not target.is_relative_to(OUTPUT_ROOT):
            raise PermissionError('Write outside output root: ' + str(target))

def audit(event, args):
    if event == 'open':
        path, mode, flags = args
        if (mode and any(c in mode for c in 'wax+')) or (flags and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)):
            confined(path)
        elif isinstance(path, (str, bytes, os.PathLike)) and Path(os.fsdecode(path)).resolve().is_relative_to(DATA / 'models'):
            raise PermissionError('Model files are outside this pipeline')
    elif event in ['os.mkdir', 'os.remove', 'os.rmdir', 'os.chmod', 'os.utime']:
        confined(args[0])
    elif event in ['os.rename', 'os.link', 'os.symlink']:
        confined(args[0]); confined(args[1])

sys.addaudithook(audit)
for path in [WORK / 'mpl', WORK / 'cache', WORK / 'tmp', WORK / 'QA', CURRENT, OUTPUT_ROOT / 'intermediate/level_pca', FIGURES, TABLES]:
    path.mkdir(parents=True, exist_ok=True)
