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
# # 02 · Explore — profile the raw combined dataset
#
# One CSV, 23,272 rows × 15 columns. Goal: confirm the schema, quantify
# missingness, and pin down the quirks that drive cleaning (the two year
# columns, the per-publisher date formats, the categorical suffixes).

# %%
import sys; sys.path.insert(0, "../src")
import pandas as pd, missingno as msno, matplotlib.pyplot as plt
from capes import io

csv = sorted(io.DATA_RAW.glob("*.csv"))[0]
df = pd.read_csv(csv)
print(csv.name, df.shape)
df.dtypes

# %% [markdown]
# ## Missingness (the borrowed-from-Hossein audit view)

# %%
null_pct = (df.isna().mean() * 100).round(1).sort_values(ascending=False)
print(null_pct.to_string())
ax = null_pct[null_pct > 0].plot.barh(figsize=(8, 5))
ax.set_xlabel("% missing"); ax.set_title("Missing values by column"); plt.tight_layout(); plt.show()

# %% [markdown]
# ## The two year columns — are they mutually exclusive?
# `Year` is populated for Marvel only, `YEAR` for DC only (never both). They must
# be coalesced into one `year`. 884 rows have neither.

# %%
print("Year present:", df["Year"].notna().sum(), "| YEAR present:", df["YEAR"].notna().sum())
print("both present:", (df["Year"].notna() & df["YEAR"].notna()).sum())
print("neither:", (df["Year"].isna() & df["YEAR"].isna()).sum())
print(df.groupby("publisher")[["Year", "YEAR"]].apply(lambda g: g.notna().sum()))

# %% [markdown]
# ## FIRST APPEARANCE differs by publisher
# Marvel: `Aug-62` (`%b-%y`, 2-digit year → century must be fixed from `Year`).
# DC: `1939, May` (full year). The reliable year source is the Year/YEAR columns,
# not this string, so `year` is derived from those.

# %%
for pub, g in df.groupby("publisher"):
    print(pub, "->", g["FIRST APPEARANCE"].dropna().head(4).tolist())

# %% [markdown]
# ## Categorical values + the suffixes to strip
# `" Characters"` (ID/ALIGN/SEX/ALIVE/GSM), `" Eyes"` (EYE), `" Hair"` (HAIR).

# %%
for c in ["publisher", "ID", "ALIGN", "SEX", "ALIVE", "EYE", "HAIR", "GSM"]:
    print(c, "->", df[c].value_counts(dropna=False).head(6).to_dict())

# %% [markdown]
# ## Identity / uniqueness
# Names are unique (no dedup needed); `page_id` has a few repeats but is just an ID.

# %%
print("rows:", len(df), "| unique name:", df["name"].nunique(),
      "| unique page_id:", df["page_id"].nunique())
print("APPEARANCES is heavily right-skewed:")
print(df["APPEARANCES"].describe().round(1).to_string())
