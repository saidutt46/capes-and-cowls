# Capes & Cowls

Exploration and visualization of the Kaggle Marvel + DC Comic Characters Database.

## Setup
```bash
pyenv local 3.11.9
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Notebooks (run in order)
1. `notebooks/01_acquire` — download dataset + reference notebooks
2. `notebooks/02_explore` — profile raw data
3. `notebooks/03_clean` — produce `data/processed/marvel_dc_clean.parquet`
4. `notebooks/04_visualize` — chart gallery → `reports/figures/`

Notebooks are jupytext-paired: edit the `.py`, the `.ipynb` regenerates.

## Reproduce
`pytest` runs the cleaning unit tests. Re-run notebooks 01→04 to rebuild artifacts.
