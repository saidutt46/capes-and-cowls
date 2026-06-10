# ---
# jupyter:
#   jupytext:
#     cell_metadata_filter: -all
#     formats: py:percent,ipynb
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.3
# ---

# %% [markdown]
# # 01 · Acquire — download dataset + reference notebooks
#
# **Dataset:** [`ibrahimqasimi/marvel-dc-comic-characters-database`](https://www.kaggle.com/datasets/ibrahimqasimi/marvel-dc-comic-characters-database)
# (CC0-1.0). A **single** combined CSV — `07_Marvel_DC_Comic_Characters.csv` —
# with a `publisher` column already distinguishing Marvel vs DC.
#
# **Auth (one-time, outside this notebook):** the Kaggle CLI ≥2.2 uses a token file.
# Generate a token at <https://www.kaggle.com/settings/api> and save it:
# ```bash
# printf '%s' '<KGAT_token>' > ~/.kaggle/access_token && chmod 600 ~/.kaggle/access_token
# ```
# (Never commit the token.)

# %%
import subprocess, sys
from pathlib import Path
sys.path.insert(0, "../src")
from capes import io

DATASET = "ibrahimqasimi/marvel-dc-comic-characters-database"

# %% [markdown]
# ## Download + extract into data/raw

# %%
io.DATA_RAW.mkdir(parents=True, exist_ok=True)
subprocess.run(
    ["kaggle", "datasets", "download", "-d", DATASET, "-p", str(io.DATA_RAW), "--unzip"],
    check=True,
)
csvs = sorted(io.DATA_RAW.glob("*.csv"))
print("CSV files in data/raw:")
for p in csvs:
    print(" -", p.name, f"({p.stat().st_size/1e6:.1f} MB)")

# %% [markdown]
# ## Reference notebooks
# Two community notebooks were found via `kaggle kernels list --dataset <ref>` and
# pulled into `reference/`. Both turned out to be **generic auto-generated pipelines**
# (no comic-specific cleaning) — useful as a baseline to beat, not to copy:
#
# - `devraai/marvel-vs-dc-comic-characters-analysis` — Brian Risk. Only useful step:
#   merges the two year columns via `Year.fillna(YEAR)`.
# - `hosseinbadrnezhad/marvel-dc-comic-characters-database-etl-eda-visual` — Hossein
#   Badrnezhad. Nice missingness barplot; but never merges Year/YEAR and has a
#   `astype(str)` bug that turns real NaNs into the string `"nan"`.

# %%
REFERENCE_KERNELS = [
    "devraai/marvel-vs-dc-comic-characters-analysis",
    "hosseinbadrnezhad/marvel-dc-comic-characters-database-etl-eda-visual",
]
ref_dir = io.ROOT / "reference"
ref_dir.mkdir(exist_ok=True)
for k in REFERENCE_KERNELS:
    dest = ref_dir / k.split("/")[-1]
    if not any(dest.glob("*.ipynb")):
        subprocess.run(["kaggle", "kernels", "pull", k, "-p", str(dest)], check=True)
print("Reference notebooks present:")
for p in sorted(ref_dir.rglob("*.ipynb")):
    print(" -", p.relative_to(io.ROOT))

# %% [markdown]
# ## Sanity check — load the CSV

# %%
import pandas as pd
raw = pd.read_csv(csvs[0])
print(csvs[0].name, raw.shape)
print("columns:", list(raw.columns))
raw.head(3)
