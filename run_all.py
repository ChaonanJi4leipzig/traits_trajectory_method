#!/usr/bin/env python3
"""Run the stored-output statistics, figures and tables."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from config import OUTPUT_ROOT

os.environ.setdefault('PYTHONDONTWRITEBYTECODE', '1')
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'NUMBA_NUM_THREADS', 'BLOSC_NTHREADS', 'GDAL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ[name] = '1'
os.environ['CUDA_VISIBLE_DEVICES'] = ''
steps = [p for phase in ('03_statistics', '04_figures', '05_tables') for p in sorted((ROOT / 'pipeline' / phase).glob('*.py'))]
if len(sys.argv) == 3 and sys.argv[1] == '--from':
    selected = ROOT / 'pipeline' / sys.argv[2]
    steps = steps[steps.index(selected):]
elif len(sys.argv) != 1:
    raise SystemExit('Usage: python run_all.py [--from 03_statistics/01_accuracy.py]')
log_dir = OUTPUT_ROOT / '_build' / 'logs'
log_dir.mkdir(parents=True, exist_ok=True)
for step in steps:
    print('RUN', step.relative_to(ROOT), flush=True)
    with (log_dir / (step.parent.name + '_' + step.stem + '.log')).open('w') as stream:
        subprocess.run([sys.executable, '-B', str(step)], cwd=ROOT, env=os.environ.copy(), stdout=stream, stderr=subprocess.STDOUT, check=True)
print('Statistics, figures and tables completed.', flush=True)
