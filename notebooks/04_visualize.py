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
# # 04 · Visualize — chart gallery from the clean dataset
#
# Static charts (`seaborn` → PNG) plus interactive ones (`plotly` → HTML), all
# saved under `reports/figures/`. Marvel = red, DC = blue throughout.

# %%
# %matplotlib inline
import pandas as pd, seaborn as sns, matplotlib.pyplot as plt
import plotly.express as px
import plotly.io as pio
# VS Code throws "No renderer for application/vnd.plotly.v1+json" with the default
# mimetype renderer. "notebook_connected" emits HTML+CDN plotly.js that renders
# inline without any extension. (Headless nbconvert is unaffected.)
pio.renderers.default = "notebook_connected"
from capes import io, viz

viz.apply_theme()
PAL = viz.UNIVERSE_PALETTE
df = pd.read_parquet(io.PROCESSED_PARQUET)
print(df.shape)

# %% [markdown]
# ## 1 · Alignment by universe — is one publisher darker?

# %%
fig, ax = plt.subplots(figsize=(9, 5))
sns.countplot(data=df, x="align", hue="universe", palette=PAL,
              order=["Good", "Neutral", "Bad"], ax=ax)
ax.set_title("Character alignment by universe"); ax.set_xlabel(""); ax.set_ylabel("characters")
viz.save_fig(fig, "01_alignment_by_universe"); plt.show()

# %% [markdown]
# ## 2 · Gender split by universe

# %%
fig, ax = plt.subplots(figsize=(9, 5))
sns.countplot(data=df, x="sex", hue="universe", palette=PAL,
              order=["Male", "Female", "Other"], ax=ax)
ax.set_title("Gender split by universe"); ax.set_xlabel(""); ax.set_ylabel("characters")
viz.save_fig(fig, "02_gender_split"); plt.show()

# %% [markdown]
# ## 3 · Characters introduced per year (interactive)

# %%
by_year = (df.dropna(subset=["year"])
             .assign(year=lambda d: d["year"].astype(int))
             .groupby(["year", "universe"], observed=True).size().reset_index(name="n"))
figp = px.line(by_year, x="year", y="n", color="universe",
               color_discrete_map=PAL, title="Characters introduced per year")
figp.update_layout(legend_title_text="", hovermode="x unified")
viz.save_plotly(figp, "03_introduced_per_year"); figp.show()

# %% [markdown]
# ## 4 · Appearances distribution (log scale) — most characters appear rarely

# %%
fig, ax = plt.subplots(figsize=(9, 5))
sub = df.dropna(subset=["appearances"])
sns.histplot(data=sub, x="appearances", hue="universe", palette=PAL,
             log_scale=True, element="step", ax=ax)
ax.set_title("Appearances distribution (log scale)"); ax.set_xlabel("appearances")
viz.save_fig(fig, "04_appearances_log"); plt.show()

# %% [markdown]
# ## 5 · Alive vs deceased by universe

# %%
fig, ax = plt.subplots(figsize=(8, 5))
sns.countplot(data=df, x="alive", hue="universe", palette=PAL,
              order=["Living", "Deceased"], ax=ax)
ax.set_title("Alive vs deceased by universe"); ax.set_xlabel(""); ax.set_ylabel("characters")
viz.save_fig(fig, "05_alive_status"); plt.show()

# %% [markdown]
# ## 6 · Secret vs public identity by universe

# %%
fig, ax = plt.subplots(figsize=(10, 5))
order = ["Secret", "Public", "No Dual", "Known to Authorities", "Unknown"]
sns.countplot(data=df, x="identity", hue="universe", palette=PAL, order=order, ax=ax)
ax.set_title("Identity type by universe"); ax.set_xlabel(""); ax.set_ylabel("characters")
ax.tick_params(axis="x", rotation=20)
viz.save_fig(fig, "06_identity_type"); plt.show()

# %% [markdown]
# ## 7 · Marvel vs DC head-to-head — alignment share (normalized, interactive)

# %%
share = (df.dropna(subset=["align"])
           .groupby("universe", observed=True)["align"]
           .value_counts(normalize=True).rename("share").reset_index())
figp2 = px.bar(share, x="universe", y="share", color="align", barmode="group",
               title="Alignment share within each universe",
               category_orders={"align": ["Good", "Neutral", "Bad"]})
figp2.update_yaxes(tickformat=".0%")
viz.save_plotly(figp2, "07_alignment_share"); figp2.show()

# %% [markdown]
# ## Saved figures

# %%
for p in sorted(viz.FIG_DIR.iterdir()):
    if p.suffix in {".png", ".html"}:
        print(" -", p.name)
