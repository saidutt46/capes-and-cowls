import sys; sys.path.insert(0, "src")
import json
import numpy as np
import pandas as pd
import pytest
from capes import webexport as wx


def test_parse_reality_extracts_earth_token():
    assert wx.parse_reality("Benjamin Grimm (Earth-616)", "Marvel") == "Earth-616"
    assert wx.parse_reality("Nadine West (New Earth)", "DC") == "New Earth"


def test_parse_reality_falls_back_to_main_for_personal_names():
    assert wx.parse_reality("Spider-Man (Peter Parker)", "Marvel") == "Earth-616"
    assert wx.parse_reality("Batman", "DC") == "New Earth"
    assert wx.parse_reality(None, "Marvel") == "Earth-616"


def test_encode_category_maps_and_na():
    s = pd.Series(["Good", "Bad", "Neutral", "???", None])
    codes = wx.encode_category(s, wx.ALIGN)
    assert codes.tolist() == [0, 2, 1, wx.NA, wx.NA]
    assert codes.dtype == np.uint8


def _frame():
    return pd.DataFrame({
        "name": ["Spider-Man (Peter Parker)", "Grunt (Earth-616)", "Hero (New Earth)"],
        "universe": ["Marvel", "Marvel", "DC"],
        "align": ["Good", "Bad", None],
        "sex": ["Male", "Male", "Female"],
        "alive": ["Living", "Deceased", "Living"],
        "identity": ["Secret", None, "Public"],
        "appearances": [4043, None, 12],
        "first_appearance": ["Aug-62", None, "1939, May"],
        "year": [1962, None, 1939],
        "gsm": [None, None, None],
        "eye": ["Hazel", None, "Blue"],
        "hair": ["Brown", None, "Black"],
        "page_id": [1, 2, 3],
    })


def test_build_bundle_writes_four_files(tmp_path):
    meta = wx.build_bundle(_frame(), out_dir=tmp_path)
    for fn in ["stars.bin", "meta.json", "names.json", "aggregates.json"]:
        assert (tmp_path / fn).exists()
    assert meta["count"] == 3


def test_bundle_binary_roundtrip(tmp_path):
    df = _frame()
    meta = wx.build_bundle(df, out_dir=tmp_path)
    buf = (tmp_path / "stars.bin").read_bytes()
    fields = {f["name"]: f for f in meta["fields"]}

    uni = np.frombuffer(buf, dtype="uint8", count=meta["count"], offset=fields["universe"]["offset"])
    assert uni.tolist() == [0, 0, 1]  # Marvel, Marvel, DC
    year = np.frombuffer(buf, dtype="<u2", count=meta["count"], offset=fields["year"]["offset"])
    assert year.tolist() == [1962, wx.YEAR_NA, 1939]
    app = np.frombuffer(buf, dtype="<u2", count=meta["count"], offset=fields["appearances"]["offset"])
    assert app.tolist() == [4043, wx.APP_NA, 12]


def test_reality_table_and_names(tmp_path):
    meta = wx.build_bundle(_frame(), out_dir=tmp_path)
    # with REALITY_MIN_COUNT=5 and a 3-row frame, everything collapses to Alternate
    assert meta["categories"]["reality"][-1] == "Alternate"
    names = json.loads((tmp_path / "names.json").read_text())
    assert names["name"][0] == "Spider-Man (Peter Parker)"
    assert len(names["name"]) == 3
