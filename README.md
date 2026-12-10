# Trait mapping method: analysis and figure code

This repository accompanies a method study comparing four approaches to map 20 vegetation traits from satellite observations. It contains the analysis and figure code that turns supplied model outputs and accepted analysis inputs into every quantitative figure, table, and reported number in the method manuscript (Figures 1–9, Figures S1–S13, Tables 1–2 and S1–S13, plus the Table S8 split companion). Journal: [JOURNAL]. DOI: [DOI].

The repository does not contain training or inference code, model weights, or data. These are not released here. The modelling workflow is described in the paper's Methods.

## Inputs and outputs

Set `ECOSPECTRA_DATA_ROOT` to a directory containing the input paths below. The package expects the same file names and column schemas as the supplied method analysis tree. Paths in this table are relative to that data root. The statistics step writes calculated CSVs to `intermediate/current` under the output root; figure and table steps write `results/figures` and `results/tables` there. The default output root is this repository; set `ECOSPECTRA_OUTPUT_ROOT` to write elsewhere.

| Figure or table | Script | Expected input files and schema |
|---|---|---|
| Fig. 1 | `pipeline/04_figures/fig01.py` | `intermediate/installed/Fig1_source.csv` (site, scene, cover and month records); calculated `Fig1_split.csv` |
| Fig. 2 | `pipeline/04_figures/fig02.py` | `intermediate/workflow/display_source.json` (diagram labels and display arrays), two historical PNG image chips, `intermediate/workflow/fonts/*.TTF` and `FreeSans.ttf` |
| Fig. 3 | `pipeline/04_figures/fig03.py` | `intermediate/panels/Fig5/Fig5_b.csv` (model-input ladder estimates, seed bounds and arm labels) |
| Fig. 4 | `pipeline/04_figures/fig04.py` | calculated `accuracy20.csv`; `intermediate/installed/Fig3_source.csv` (stored model accuracy) |
| Fig. 5 | `pipeline/04_figures/fig05.py` | `intermediate/panels/Fig4/Fig4_a.csv` (component accuracy); `intermediate/date_cover/steps.csv` (cover comparison) |
| Fig. 6 | `pipeline/04_figures/fig06.py` | calculated `amplitude_split.csv`; accepted series, fit and support CSVs under `intermediate/panels`, `intermediate/seasonal`, `intermediate/installed`, `intermediate/support` |
| Fig. 7 | `pipeline/04_figures/fig07.py` | calculated `pca_loadings.csv`, `pca_metrics.csv`; `intermediate/panels/Fig3/Fig3_b.csv` and `intermediate/si/TableS6.csv` (PCA reference estimates) |
| Fig. 8 | `pipeline/04_figures/fig08.py` | calculated `stability_split.csv`; accepted seasonal and level-PCA CSVs under `intermediate/seasonal`, `intermediate/panels`, `intermediate/level_pca` |
| Fig. 9 | `pipeline/04_figures/fig09.py` | accepted seasonal and display-lag CSVs under `intermediate/panels` and `intermediate/seasonal` |
| Figs. S1–S3 | `pipeline/04_figures/figS01.py`–`figS03.py` | `intermediate/si/FigS1.csv`, `intermediate/si_original/FigS4_plotting_data.csv`, `FigS5_plotting_data.csv` (PCA/diagnostic rows) |
| Figs. S4–S6 | `pipeline/04_figures/figS04.py`–`figS06.py` | `intermediate/si_original/FigS10_plotting_data.csv`, `FigS11_plotting_data.csv`, `FigS18_plotting_data.csv` (band accuracy, attribution, gap rows) |
| Figs. S7–S8 | `pipeline/04_figures/figS07.py`–`figS08.py` | accepted panel CSVs under `intermediate/panels` (paired accuracy, learning, reference variation, model accuracy) |
| Fig. S9 | `pipeline/04_figures/figS09.py` | `intermediate/si/FigS10.csv` (cover-specific accuracy estimates and support) |
| Fig. S10 | `pipeline/04_figures/figS10.py` | calculated `solar_scatter_split.csv`; accepted PCA and seasonal CSVs under `intermediate/panels` and `intermediate/level_pca` |
| Fig. S11 | `pipeline/04_figures/figS11.py` | calculated `pc2_pairs_split.csv`, `pc2_agreement_split.csv` (matched PC2 deviations and intervals) |
| Fig. S12 | `pipeline/04_figures/figS12.py` | `intermediate/si/FigS13.csv` (trait amplitudes and ratios) |
| Fig. S13 | `pipeline/04_figures/figS13.py` | `intermediate/si/FigS14.csv` (spring-lag thinning estimates) |
| Tables 1–2 | `pipeline/05_tables/table1.py`, `table2.py` | `intermediate/accepted_tables/Table1.csv`, `Table2.csv` (accepted table cells); `layouts/Table1.xml`, `Table2.xml` (presentation) |
| Tables S1, S7, S8 split, S12–S13 | corresponding scripts in `pipeline/05_tables/` | calculated `intermediate/current/tables/TableS*.csv` (table cells); matching `layouts/TableS*.xml` |
| Tables S2–S6, S8–S11 | corresponding scripts in `pipeline/05_tables/` | `intermediate/accepted_tables/TableS*.csv` (accepted table cells); matching `layouts/TableS*.xml` |

The nine scripts in `pipeline/03_statistics/` consume `predictions/predictions_{temporal,spatial}.parquet` (seed, site, trait, reference, prediction), `predictions/{pixel_classes,matrices}/*.npz` and metadata Parquet (reference/prediction matrices and event/site/cover keys), `product/expanded` (stored trait products and frame arrays), and `intermediate` CSV/Parquet/NPZ files (accepted panel observations, reference PCA arrays, cover labels and support). `training/development_events.csv` supplies the development-event guard. All data files are inputs; no training or inference is run. `pipeline/03_statistics/09_table_data.py` produces the five calculated table CSVs. The other table CSVs and XML layouts are accepted inputs, so supplying them is necessary to regenerate those tables.

## Run

Install `requirements.txt` in a Python 3.11 environment, supply the data directory, then run:

```sh
export ECOSPECTRA_DATA_ROOT=/path/to/input-data
export ECOSPECTRA_OUTPUT_ROOT=/path/to/output
python -B run_all.py
```

To restart at a step, use `python -B run_all.py --from 04_figures/fig01.py`. Figures export as PDF and PNG. The usual panels use 190 mm width with 400 dpi PNGs; selected supplementary panels and Fig. 2 use 600 or 400 dpi as set in their scripts. Fig. 2 is a schematic drawn in code from supplied display assets. Arial and the figure-specific fonts are expected in the data root.
