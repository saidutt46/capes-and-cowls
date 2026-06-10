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
# # 03 · Clean — produce the tidy reusable dataset
#
# Runs `capes.clean.clean_dataset` on the raw combined CSV and writes
# `data/processed/marvel_dc_clean.{parquet,csv}` — the deliverable the future web
# app consumes. The cleaning logic is unit-tested in `tests/test_clean.py`.

# %%
import sys; sys.path.insert(0, "../src")
import pandas as pd
from capes import io, clean

raw = pd.read_csv(sorted(io.DATA_RAW.glob("*.csv"))[0])
print("raw:", raw.shape)

df = clean.clean_dataset(raw)
print("clean:", df.shape)
print(df.dtypes)
df.head()

# %% [markdown]
# ## Before/after sanity checks

# %%
print("universe counts:\n", df["universe"].value_counts().to_string())
print("\nalign labels:", sorted(df["align"].dropna().unique().tolist()))
print("sex labels:", sorted(df["sex"].dropna().unique().tolist()))
print("identity labels:", sorted(df["identity"].dropna().unique().tolist()))
print("eye sample:", sorted(df["eye"].dropna().unique().tolist())[:8])
print("year range:", int(df["year"].min()), "-", int(df["year"].max()))
print("rows with a year:", int(df["year"].notna().sum()), "/", len(df))

# %% [markdown]
# ## NaN audit
# We deliberately do **not** impute year or appearances (the mistake the Hossein
# reference notebook made). Missing stays missing.

# %%
print((df.isna().mean() * 100).round(1).sort_values(ascending=False).to_string())

# %% [markdown]
# ## Save deliverable

# %%
io.save_processed(df)
print("wrote:")
print(" -", io.PROCESSED_PARQUET)
print(" -", io.PROCESSED_CSV)
