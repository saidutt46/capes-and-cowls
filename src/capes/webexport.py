"""Export the cleaned dataset as a web-ready bundle for the 3D star field.

Outputs (to ``data/web/``):
- ``stars.bin``     compact structure-of-arrays typed buffer, one row per character
- ``meta.json``     field byte-layout + category lookup tables + realities table
- ``names.json``    index-aligned names + first_appearance (hover/detail/search)
- ``aggregates.json`` precomputed series for HUD/labels

The front-end streams ``stars.bin``, slices each field as a typed array per
``meta.json`` offsets, and computes star positions client-side (so layout toggles
can animate). Run with ``python -m capes.webexport``.
"""
from __future__ import annotations
import json
import re
from collections import Counter

import numpy as np
import pandas as pd

from capes import io

DATA_WEB = io.ROOT / "data" / "web"

# categorical orderings → integer codes (NA below)
UNIVERSE = ["Marvel", "DC"]
ALIGN = ["Good", "Neutral", "Bad"]
SEX = ["Male", "Female", "Other"]
ALIVE = ["Living", "Deceased"]
IDENTITY = ["Secret", "Public", "No Dual", "Known to Authorities", "Unknown"]

NA = 255  # uint8 sentinel for missing categoricals
YEAR_NA = 0  # uint16 sentinel (no character debuts in year 0)
APP_NA = 65535  # uint16 sentinel for missing appearances

_PAREN = re.compile(r"\(([^()]*)\)\s*$")
_REALITY = re.compile(r"earth|new 52|prime|crisis|ultimate|multiverse", re.I)
MAIN_REALITY = {"Marvel": "Earth-616", "DC": "New Earth"}
REALITY_MIN_COUNT = 5  # realities rarer than this collapse into "Alternate"


def parse_reality(name: str, universe: str) -> str:
    """Extract a fictional-continuity ('which galaxy') token from a name.

    Names like ``Benjamin Grimm (Earth-616)`` carry the reality in the trailing
    parenthetical; personal-name parentheticals (``Spider-Man (Peter Parker)``)
    and missing names fall back to the universe's main continuity.
    """
    if isinstance(name, str):
        m = _PAREN.search(name)
        if m and _REALITY.search(m.group(1)):
            return m.group(1).strip()
    return MAIN_REALITY.get(universe, "Unknown")


def encode_category(series: pd.Series, order: list[str]) -> np.ndarray:
    """Map labels to their index in ``order``; anything else → NA (255)."""
    lut = {v: i for i, v in enumerate(order)}
    return series.map(lambda v: lut.get(v, NA)).to_numpy(dtype="uint8")


def _reality_ids(names, universes) -> tuple[np.ndarray, list[str]]:
    """Return per-row reality_id and the realities table (named + 'Alternate')."""
    raw = [parse_reality(n, u) for n, u in zip(names, universes)]
    counts = Counter(raw)
    kept = [r for r, c in counts.most_common() if c >= REALITY_MIN_COUNT]
    table = kept + ["Alternate"]
    alt = len(kept)
    ridx = {r: i for i, r in enumerate(kept)}
    ids = np.array([ridx.get(r, alt) for r in raw], dtype="uint8")
    realities = [{"name": r, "count": int(counts[r])} for r in kept]
    realities.append({"name": "Alternate",
                      "count": int(sum(c for r, c in counts.items() if r not in ridx))})
    return ids, table, realities


def _aggregates(df: pd.DataFrame, realities: list[dict]) -> dict:
    yr = df.dropna(subset=["year"]).assign(y=lambda d: d["year"].astype(int))
    by_year = (yr.groupby(["y", "universe"], observed=True).size()
                 .unstack(fill_value=0))
    debuts = [{"year": int(y), "Marvel": int(r.get("Marvel", 0)), "DC": int(r.get("DC", 0))}
              for y, r in by_year.iterrows()]

    g = yr.assign(dec=(yr["y"] // 10 * 10))
    gp = (g.pivot_table(index="dec", columns="sex", values="name",
                        aggfunc="count", observed=True).fillna(0))
    female = [{"decade": int(d),
               "female_pct": round(gp.loc[d, "Female"] / gp.loc[d, ["Male", "Female"]].sum() * 100, 1)}
              for d in gp.index]

    gsm = df.dropna(subset=["gsm", "year"]).assign(y=lambda d: d["year"].astype(int))
    cum = gsm.groupby("y").size().sort_index().cumsum()
    gsm_cumulative = [{"year": int(y), "total": int(v)} for y, v in cum.items()]

    ap = df["appearances"].dropna()
    bins = [0, 1, 3, 9, 49, 99, 499, 999, 10**9]
    labels = ["1", "2-3", "4-9", "10-49", "50-99", "100-499", "500-999", "1000+"]
    hist = pd.cut(ap, bins=bins, labels=labels).value_counts().reindex(labels)
    appearances_hist = [{"bucket": b, "count": int(hist[b])} for b in labels]

    return {
        "totals": {
            "characters": int(len(df)),
            "marvel": int((df["universe"] == "Marvel").sum()),
            "dc": int((df["universe"] == "DC").sum()),
            "with_year": int(df["year"].notna().sum()),
            "deceased_pct": round((df["alive"] == "Deceased").mean() * 100, 1),
            "year_min": int(df["year"].min()),
            "year_max": int(df["year"].max()),
            "appearances_max": int(df["appearances"].max()),
        },
        "debuts_per_year": debuts,
        "female_pct_by_decade": female,
        "gsm_cumulative": gsm_cumulative,
        "appearances_hist": appearances_hist,
        "realities": realities,
    }


def build_bundle(df: pd.DataFrame | None = None, out_dir=DATA_WEB) -> dict:
    """Build the full web bundle. Returns the meta dict."""
    if df is None:
        df = pd.read_parquet(io.PROCESSED_PARQUET)
    df = df.reset_index(drop=True)
    n = len(df)

    reality_id, realities_table, realities_counts = _reality_ids(df["name"], df["universe"])

    u8_fields = [
        ("universe", encode_category(df["universe"], UNIVERSE)),
        ("align", encode_category(df["align"], ALIGN)),
        ("sex", encode_category(df["sex"], SEX)),
        ("alive", encode_category(df["alive"], ALIVE)),
        ("identity", encode_category(df["identity"], IDENTITY)),
        ("reality_id", reality_id),
    ]
    year = pd.to_numeric(df["year"], errors="coerce").fillna(YEAR_NA).clip(0, 65535).to_numpy("uint16")
    app = pd.to_numeric(df["appearances"], errors="coerce").fillna(APP_NA).clip(0, 65535).to_numpy("uint16")
    u16_fields = [("year", year), ("appearances", app)]

    # pack structure-of-arrays: all u8 fields, pad to 2-byte boundary, then u16
    parts, fields_meta, offset = [], [], 0
    for name, arr in u8_fields:
        b = arr.astype("uint8").tobytes()
        fields_meta.append({"name": name, "type": "u8", "offset": offset, "length": n})
        parts.append(b); offset += len(b)
    if offset % 2:
        parts.append(b"\x00"); offset += 1
    for name, arr in u16_fields:
        b = arr.astype("<u2").tobytes()
        fields_meta.append({"name": name, "type": "u16", "offset": offset, "length": n})
        parts.append(b); offset += len(b)
    buf = b"".join(parts)

    meta = {
        "count": n,
        "endianness": "little",
        "byteLength": len(buf),
        "fields": fields_meta,
        "na": {"u8": NA, "year": YEAR_NA, "appearances": APP_NA},
        "categories": {
            "universe": UNIVERSE, "align": ALIGN, "sex": SEX,
            "alive": ALIVE, "identity": IDENTITY, "reality": realities_table,
        },
        "realities": realities_counts,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    def _str_list(s):
        return [None if pd.isna(v) else str(v) for v in s]

    (out_dir / "stars.bin").write_bytes(buf)
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2))
    names = {
        "name": _str_list(df["name"]),
        "first_appearance": _str_list(df["first_appearance"]),
    }
    (out_dir / "names.json").write_text(json.dumps(names, ensure_ascii=False))
    (out_dir / "aggregates.json").write_text(
        json.dumps(_aggregates(df, realities_counts), indent=2))
    return meta


def main() -> None:
    meta = build_bundle()
    print(f"Wrote bundle to {DATA_WEB} — {meta['count']} stars, "
          f"{meta['byteLength'] / 1024:.0f} KB stars.bin")
    print("Realities (galaxies):")
    for r in meta["realities"]:
        print(f"  {r['count']:6d}  {r['name']}")


if __name__ == "__main__":
    main()
