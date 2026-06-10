"""Pure cleaning functions: turn the raw combined CSV into one tidy frame.

The raw file already combines Marvel + DC (via a ``publisher`` column), so there
is no two-file harmonize. The real work is: rename to canonical snake_case,
coalesce the two mutually-exclusive year columns, strip the ``" Characters" /
" Eyes" / " Hair" / " Identity"`` suffixes, and normalize categoricals — none of
which the community reference notebooks did correctly.
"""
from __future__ import annotations
import pandas as pd

# raw column -> canonical snake_case (urlslug, Year, YEAR handled separately)
RAW_COLUMN_MAP = {
    "page_id": "page_id",
    "name": "name",
    "ID": "identity",
    "ALIGN": "align",
    "EYE": "eye",
    "HAIR": "hair",
    "SEX": "sex",
    "GSM": "gsm",
    "ALIVE": "alive",
    "APPEARANCES": "appearances",
    "FIRST APPEARANCE": "first_appearance",
    "publisher": "universe",
}

# columns we must see or the input isn't this dataset
REQUIRED_RAW = {"name", "publisher", "ALIGN", "Year", "YEAR"}

# value remaps after suffix stripping
CATEGORY_MAPS = {
    "identity": {
        "Secret": "Secret",
        "Public": "Public",
        "No Dual": "No Dual",
        "Known to Authorities": "Known to Authorities",
        "Identity Unknown": "Unknown",
    },
    "align": {
        "Good": "Good",
        "Bad": "Bad",
        "Neutral": "Neutral",
        "Reformed Criminals": "Neutral",  # 3 stray rows -> closest bucket
    },
    "sex": {
        "Male": "Male",
        "Female": "Female",
        "Agender": "Other",
        "Genderless": "Other",
        "Genderfluid": "Other",
        "Transgender": "Other",
    },
    "alive": {"Living": "Living", "Deceased": "Deceased"},
}

CATEGORICAL_COLS = ["universe", "identity", "align", "eye", "hair", "sex", "gsm", "alive"]


def _strip_suffix(s: pd.Series, *suffixes: str) -> pd.Series:
    """Strip a trailing suffix (e.g. ' Characters') without touching real NaN."""
    out = s.astype("string")  # keeps <NA> as <NA>, never the literal "nan"
    for suf in suffixes:
        out = out.str.replace(rf"{suf}$", "", regex=True)
    return out.str.strip()


def coalesce_year(df: pd.DataFrame) -> pd.Series:
    """Combine the Marvel-only `Year` and DC-only `YEAR` into one nullable int."""
    year = df["Year"].combine_first(df["YEAR"])
    return pd.to_numeric(year, errors="coerce").astype("Int64")


def clean_dataset(raw: pd.DataFrame) -> pd.DataFrame:
    """Full pipeline: validate -> rename -> coalesce year -> strip -> normalize."""
    missing = REQUIRED_RAW - set(raw.columns)
    if missing:
        raise KeyError(f"Raw frame missing required columns: {missing}")

    df = raw.rename(columns=RAW_COLUMN_MAP)[list(RAW_COLUMN_MAP.values())].copy()
    df["year"] = coalesce_year(raw)

    # strip the dataset's trailing noise tokens
    df["identity"] = _strip_suffix(df["identity"], " Identity")
    df["align"] = _strip_suffix(df["align"], " Characters")
    df["sex"] = _strip_suffix(df["sex"], " Characters")
    df["alive"] = _strip_suffix(df["alive"], " Characters")
    df["gsm"] = _strip_suffix(df["gsm"], " Characters")
    df["eye"] = _strip_suffix(df["eye"], " Eyes")
    df["hair"] = _strip_suffix(df["hair"], " Hair")

    # remap to tidy category labels (unmapped -> <NA>)
    for col, mapping in CATEGORY_MAPS.items():
        df[col] = df[col].map(mapping).astype("string")

    # drop blank / missing names
    df["name"] = df["name"].astype("string").str.strip()
    df = df[df["name"].notna() & df["name"].ne("")].copy()

    # numeric casts (nullable ints; no fake imputation)
    df["appearances"] = pd.to_numeric(df["appearances"], errors="coerce").astype("Int64")
    df["page_id"] = pd.to_numeric(df["page_id"], errors="coerce").astype("Int64")

    # category dtypes for clean groupby/counts
    for col in CATEGORICAL_COLS:
        df[col] = df[col].astype("category")

    return df.reset_index(drop=True)
