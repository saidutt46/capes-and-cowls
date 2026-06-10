"""Reusable plot helpers: consistent theme + figure saving (PNG + interactive HTML)."""
from __future__ import annotations
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from capes import io

FIG_DIR = io.ROOT / "reports" / "figures"

# Publisher brand-ish palette: Marvel red, DC blue
UNIVERSE_PALETTE = {"Marvel": "#ED1D24", "DC": "#0476F2"}


def apply_theme() -> None:
    sns.set_theme(style="whitegrid", context="talk")


def save_fig(fig, name: str) -> Path:
    """Save a matplotlib figure to reports/figures/<name>.png."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    out = FIG_DIR / f"{name}.png"
    fig.savefig(out, dpi=120, bbox_inches="tight")
    return out


def save_plotly(fig, name: str) -> Path:
    """Save a plotly figure as a self-contained interactive HTML."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    out = FIG_DIR / f"{name}.html"
    fig.write_html(out, include_plotlyjs="cdn")
    return out
