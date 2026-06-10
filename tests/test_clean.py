import sys; sys.path.insert(0, "src")
import pandas as pd
import pytest
from capes import clean

CANONICAL = {
    "page_id", "name", "universe", "identity", "align", "eye", "hair",
    "sex", "gsm", "alive", "appearances", "first_appearance", "year",
}


def test_canonical_columns_and_universe(raw_combined):
    out = clean.clean_dataset(raw_combined)
    assert set(out.columns) == CANONICAL
    assert set(out["universe"]) == {"Marvel", "DC"}
    assert "urlslug" not in out.columns


def test_year_coalesced_from_both_columns(raw_combined):
    out = clean.clean_dataset(raw_combined)
    by_name = out.set_index("name")["year"]
    assert by_name["Spider-Man (Peter Parker)"] == 1962   # from Year (Marvel)
    assert by_name["Batman (Bruce Wayne)"] == 1939         # from YEAR (DC)
    assert pd.api.types.is_integer_dtype(out["year"].dropna())


def test_suffixes_stripped(raw_combined):
    out = clean.clean_dataset(raw_combined)
    eyes = out["eye"].dropna().astype(str)
    hair = out["hair"].dropna().astype(str)
    assert not eyes.str.contains(" Eyes").any()
    assert not hair.str.contains(" Hair").any()
    assert "Hazel" in set(eyes)


def test_categoricals_normalized(raw_combined):
    out = clean.clean_dataset(raw_combined)
    assert set(out["align"].dropna()) <= {"Good", "Bad", "Neutral"}
    assert set(out["sex"].dropna()) <= {"Male", "Female", "Other"}
    assert set(out["alive"].dropna()) <= {"Living", "Deceased"}
    assert set(out["identity"].dropna()) <= {
        "Secret", "Public", "No Dual", "Known to Authorities", "Unknown",
    }


def test_reformed_criminals_folded_to_neutral(raw_combined):
    out = clean.clean_dataset(raw_combined)
    villain = out.set_index("name").loc["Some Villain"]
    assert villain["align"] == "Neutral"


def test_blank_names_dropped(raw_combined):
    out = clean.clean_dataset(raw_combined)
    assert len(out) == 3
    assert out["name"].str.strip().ne("").all()
    assert out["name"].notna().all()


def test_appearances_is_nullable_integer(raw_combined):
    out = clean.clean_dataset(raw_combined)
    assert pd.api.types.is_integer_dtype(out["appearances"].dropna())


def test_schema_assertion_rejects_missing_columns():
    with pytest.raises(KeyError):
        clean.clean_dataset(pd.DataFrame({"wrong": [1]}))
