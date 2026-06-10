# Capes & Cowls

Exploration and visualization of the Kaggle Marvel + DC Comic Characters Database.

## Setup (one time)
```bash
cd ~/Code/ml/capes-and-cowls
pyenv local 3.11.9
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .                 # makes `from capes import ...` work anywhere
# Kaggle token (CLI >=2.2): https://www.kaggle.com/settings/api
printf '%s' '<KGAT_token>' > ~/.kaggle/access_token && chmod 600 ~/.kaggle/access_token
# Optional: register the venv so VS Code lists it as a kernel
python -m ipykernel install --user --name capes-and-cowls --display-name "Python (capes-and-cowls)"
```

## Notebooks (run in order)
1. `notebooks/01_acquire` — download dataset + reference notebooks
2. `notebooks/02_explore` — profile raw data
3. `notebooks/03_clean` — produce `data/processed/marvel_dc_clean.parquet`
4. `notebooks/04_visualize` — basic chart gallery → `reports/figures/`
5. `notebooks/05_hidden_gems` — the surprising stuff: power-law Zipf, '90s-bubble
   streamgraph, villain-mortality lollipop, gender pyramid, LGBTQ+ timeline,
   universe→fate Sankey → `reports/figures/`

Notebooks are jupytext-paired: edit the `.py`, the `.ipynb` regenerates.

### Run end-to-end
**Terminal (headless, reproducible):**
```bash
source .venv/bin/activate
cd notebooks
for nb in 01_acquire 02_explore 03_clean 04_visualize; do
  jupyter nbconvert --to notebook --execute --inplace $nb.ipynb
done
```
**VS Code:** open a notebook → pick the **Python (capes-and-cowls)** kernel
(top-right) → Run All. Run 01→04 in order. The plotting notebooks force
`%matplotlib inline`, so charts render in-cell (no GUI window that would otherwise
hang the kernel).

## Reproduce
`pytest` runs the cleaning unit tests (8 passing). Re-run notebooks 01→04 to rebuild artifacts.

## Results
- **Cleaned dataset:** `data/processed/marvel_dc_clean.parquet` (+ `.csv`) —
  23,272 characters × 13 tidy columns. Marvel 16,376 / DC 6,896. See
  [`docs/data_dictionary.md`](docs/data_dictionary.md) for the full schema and
  cleaning decisions.
- **Figure gallery:** `reports/figures/` — alignment / gender / identity / alive
  status by universe (PNG), plus interactive "characters per year" and
  "alignment share" (HTML).
- **What we did that the two community notebooks didn't:** coalesced the
  mutually-exclusive `Year` (Marvel) / `YEAR` (DC) columns into one `year`
  (missing dropped from ~33–71% to 3.8%), stripped the `" Characters"/" Eyes"/
  " Hair"` suffixes, and kept missing values missing (no fake median imputation
  of debut year).

## Cleaning module
Reusable, tested logic lives in `src/capes/` (`io.py`, `clean.py`, `viz.py`) so a
future web app can import the exact same pipeline and clean artifact.

> **Auth note:** the Kaggle CLI ≥2.2 reads a token file at `~/.kaggle/access_token`
> (`chmod 600`). Generate one at <https://www.kaggle.com/settings/api>. Never commit it.
