"""All paths and frozen constants for the INTERIM method results."""
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get('ECOSPECTRA_DATA_ROOT', ROOT / 'data')).expanduser().resolve()
OUTPUT_ROOT = Path(os.environ.get('ECOSPECTRA_OUTPUT_ROOT', ROOT)).expanduser().resolve()
STATUS = 'INTERIM'
PAPER_CANDIDATE = False
SEED = 20261204
BOOTSTRAP_DRAWS = 1000
CURRENT = OUTPUT_ROOT / 'intermediate/current'
V10 = DATA / 'intermediate/installed'
V11 = DATA / 'intermediate/seasonal'
FROZEN = DATA / 'intermediate/panels'
NEW_SI = DATA / 'intermediate/si'
OLD_SI = DATA / 'intermediate/si_original'
PREP = DATA / 'predictions/pixel_classes'
CACHE = DATA / 'predictions/matrices'
ES = DATA / 'product/expanded'
EP = DATA / 'intermediate/product/site_parts'
REFERENCE_PCA = DATA / 'intermediate/reference_pca.npz'
BUILD = OUTPUT_ROOT / '_build'
WORK = BUILD / 'runtime'
FIGURES = OUTPUT_ROOT / 'results/figures'
TABLES = OUTPUT_ROOT / 'results/tables'
SI = OUTPUT_ROOT / 'results/SI'
FONTS = DATA / 'fonts'
DEVELOPMENT_EVENTS = DATA / 'training/development_events.csv'
