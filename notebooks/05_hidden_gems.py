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
# # 05 · Hidden Gems — the weird, surprising stuff
#
# Going past countplots. Each chart below is built for one genuinely surprising
# finding in the cleaned data, with a chart type chosen to *show* it (no two
# alike). Static charts → `reports/figures/*.png`; the Sankey → `*.html`.

# %%
# %matplotlib inline
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.io as pio
pio.renderers.default = "notebook_connected"  # render plotly inline in VS Code
from capes import io, viz

viz.apply_theme()
PAL = viz.UNIVERSE_PALETTE
df = pd.read_parquet(io.PROCESSED_PARQUET)
print(df.shape)

# %% [markdown]
# ## A · Comics are a power law
# **26.6%** of characters appear *exactly once*; 48% appear ≤3 times. The median
# character has 4 appearances — Spider-Man has **4,043**. On a log-log rank plot a
# power law is a straight line: a few immortals, a vast disposable crowd.

# %%
ap = df["appearances"].dropna().sort_values(ascending=False).reset_index(drop=True)
rank = np.arange(1, len(ap) + 1)
once_pct = (df["appearances"] == 1).mean() * 100

fig, ax = plt.subplots(figsize=(10, 6))
ax.scatter(rank, ap, s=8, alpha=0.25, color="#333", edgecolor="none")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("rank  (most → least appearances)"); ax.set_ylabel("appearances")
ax.set_title("Comic characters follow a power law")

top = (df.dropna(subset=["appearances"])
         .sort_values("appearances", ascending=False).head(5).reset_index(drop=True))
for i, row in top.iterrows():
    ax.annotate(row["name"].split(" (")[0], (i + 1, row["appearances"]),
                xytext=(40, 22 - i * 17), textcoords="offset points", fontsize=10,
                va="center", color=PAL[row["universe"]],
                arrowprops=dict(arrowstyle="-", color="grey", lw=0.5))
ax.annotate(f"{once_pct:.0f}% of all characters\nappear exactly once",
            xy=(len(ap) * 0.45, 1), xytext=(len(ap) * 0.02, 1.6),
            fontsize=11, color="#b00", ha="left")
viz.save_fig(fig, "A_power_law"); plt.show()

# %% [markdown]
# ## B · The 1990s comic-book bubble
# Conventional wisdom credits the 1960s "Silver Age." But the data says the **1990s**
# minted **5,465** characters — more than any decade — peaking at 763 in 1993, right
# before the speculation bubble burst. A streamgraph makes the bulge unmistakable.

# %%
yr = df.dropna(subset=["year"]).assign(year=lambda d: d["year"].astype(int))
pivot = (yr.pivot_table(index="year", columns="universe", values="name",
                        aggfunc="count", observed=True).fillna(0).sort_index())

fig, ax = plt.subplots(figsize=(12, 6))
ax.stackplot(pivot.index, pivot["Marvel"], pivot["DC"],
             labels=["Marvel", "DC"], colors=[PAL["Marvel"], PAL["DC"]],
             baseline="sym", alpha=0.9)
ax.set_title("Characters introduced per year — the '90s bubble")
ax.set_xlabel("debut year"); ax.set_yticks([])
ax.legend(loc="upper left", frameon=False)
ax.axvline(1993, color="black", lw=0.8, ls="--")
ax.annotate("1993 peak\n(763 debuts)", xy=(1993, 0), xytext=(1965, pivot.sum(axis=1).max()*0.45),
            fontsize=11, arrowprops=dict(arrowstyle="->", color="black", lw=0.8))
viz.save_fig(fig, "B_debut_streamgraph"); plt.show()

# %% [markdown]
# ## C · Being a villain is statistically fatal
# Bad characters are the most likely to be dead (Marvel **28.7%**, DC 27.7%) — well
# above the good guys (Marvel just 18.2%). A Cleveland dot plot per alignment, with
# the Marvel/DC gap drawn as a connecting line.

# %%
death = (df.assign(dead=df["alive"].eq("Deceased"))
           .groupby(["universe", "align"], observed=True)["dead"].mean().mul(100)
           .reset_index(name="rate"))
order = ["Good", "Neutral", "Bad"]
piv = death.pivot(index="align", columns="universe", values="rate").loc[order]

fig, ax = plt.subplots(figsize=(9, 5))
y = np.arange(len(order))
ax.hlines(y, piv["Marvel"], piv["DC"], color="lightgrey", lw=3, zorder=1)
ax.scatter(piv["Marvel"], y, s=160, color=PAL["Marvel"], label="Marvel", zorder=2)
ax.scatter(piv["DC"], y, s=160, color=PAL["DC"], label="DC", zorder=2)
for yi, a in enumerate(order):
    for u in ["Marvel", "DC"]:
        ax.annotate(f"{piv.loc[a, u]:.0f}%", (piv.loc[a, u], yi),
                    xytext=(0, 12), textcoords="offset points", ha="center", fontsize=10)
ax.set_yticks(y); ax.set_yticklabels(order); ax.set_xlabel("% deceased")
ax.set_title("Death rate by alignment — villains die most")
ax.legend(frameon=False, loc="lower right"); ax.margins(y=0.2)
viz.save_fig(fig, "C_villain_mortality"); plt.show()

# %% [markdown]
# ## D · The 30% ceiling for women
# Female debut share climbed from ~11% in the 1940s to **~31% in the 2000s** — then
# stalled and never broke through. A population pyramid by decade: men left, women
# right, with the female share labelled.

# %%
g = yr.assign(dec=(yr["year"] // 10 * 10))
pp = (g.pivot_table(index="dec", columns="sex", values="name",
                    aggfunc="count", observed=True).fillna(0).sort_index())
fem_pct = (pp["Female"] / pp[["Male", "Female"]].sum(axis=1) * 100)

fig, ax = plt.subplots(figsize=(10, 7))
ax.barh(pp.index, -pp["Male"], height=8, color="#4C72B0", label="Male")
ax.barh(pp.index, pp["Female"], height=8, color="#DD8452", label="Female")
for dec in pp.index:
    ax.annotate(f"{fem_pct[dec]:.0f}% ♀", (pp.loc[dec, "Female"], dec),
                xytext=(6, 0), textcoords="offset points", va="center", fontsize=10, color="#8a4b00")
ax.axvline(0, color="white", lw=1)
ax.set_yticks(pp.index)
ax.set_xlabel("← Male        characters        Female →")
ax.set_title("Gender by debut decade — the ~30% ceiling")
ax.legend(frameon=False, loc="lower right")
xt = ax.get_xticks(); ax.set_xticklabels([f"{abs(int(t))}" for t in xt])
viz.save_fig(fig, "D_gender_pyramid"); plt.show()

# %% [markdown]
# ## E · LGBTQ+ representation, 1940 → today
# Only **154 characters (0.66%)** are coded as gender/sexual minorities — but the
# first appeared all the way back in **1940**, and the 2000s brought a surge (+54).
# A cumulative step-area traces the slow start and recent acceleration.

# %%
gsm = (df.dropna(subset=["gsm", "year"]).assign(year=lambda d: d["year"].astype(int))
         .sort_values("year"))
years = np.arange(int(df["year"].min()), int(df["year"].max()) + 1)
cum = gsm.groupby("year").size().reindex(years).fillna(0).cumsum()
first = gsm.iloc[0]

fig, ax = plt.subplots(figsize=(11, 6))
ax.fill_between(cum.index, cum.values, step="post", alpha=0.35, color="#8E44AD")
ax.plot(cum.index, cum.values, drawstyle="steps-post", color="#8E44AD", lw=2)
ax.set_title("Cumulative LGBTQ+ (GSM) characters over time")
ax.set_xlabel("year"); ax.set_ylabel("cumulative characters")
ax.annotate(f"first: {first['name'].split(' (')[0]} ({int(first['year'])})",
            xy=(int(first["year"]), 1), xytext=(1948, cum.max() * 0.55),
            fontsize=11, arrowprops=dict(arrowstyle="->", color="#8E44AD", lw=0.9))
ax.annotate(f"{int(cum.max())} total", xy=(years[-1], cum.max()),
            xytext=(-70, -4), textcoords="offset points", fontsize=11, color="#8E44AD")
viz.save_fig(fig, "E_lgbtq_timeline"); plt.show()

# %% [markdown]
# ## J · From universe to fate (Sankey)
# Watch all 23k characters flow: **publisher → alignment → alive/deceased**. The
# thickness of each ribbon is the population. Marvel's villain stream is the widest
# single flow in the dataset.

# %%
sk = df.dropna(subset=["align", "alive"])
nodes = ["Marvel", "DC", "Good", "Neutral", "Bad", "Living", "Deceased"]
idx = {n: i for i, n in enumerate(nodes)}
node_colors = [PAL["Marvel"], PAL["DC"], "#2ca02c", "#7f7f7f", "#d62728", "#1f77b4", "#111111"]

src, tgt, val = [], [], []
for (u, a), n in sk.groupby(["universe", "align"], observed=True).size().items():
    src.append(idx[u]); tgt.append(idx[a]); val.append(int(n))
for (a, f), n in sk.groupby(["align", "alive"], observed=True).size().items():
    src.append(idx[a]); tgt.append(idx[f]); val.append(int(n))

figj = go.Figure(go.Sankey(
    node=dict(label=nodes, color=node_colors, pad=18, thickness=18,
              line=dict(color="white", width=0.5)),
    link=dict(source=src, target=tgt, value=val,
              color="rgba(150,150,150,0.35)"),
))
figj.update_layout(title_text="Universe → alignment → fate", font_size=13)
viz.save_plotly(figj, "J_universe_fate_sankey"); figj.show()

# %% [markdown]
# ## Saved figures

# %%
for p in sorted(viz.FIG_DIR.iterdir()):
    if p.name[0] in "ABCDEJ":
        print(" -", p.name)
