import pandas as pd
import pytest


@pytest.fixture
def raw_combined():
    """A small synthetic slice of the real combined raw schema.

    Mixes Marvel rows (year in `Year`) and DC rows (year in `YEAR`), a blank-name
    row to be dropped, the `Reformed Criminals` align edge case, and a rare
    non-binary SEX value.
    """
    return pd.DataFrame({
        "page_id": [1678, 7139, 1422, 1455],
        "name": ["Spider-Man (Peter Parker)", "Batman (Bruce Wayne)", "  ", "Some Villain"],
        "urlslug": ["/Spider-Man", "/Batman", "/blank", "/villain"],
        "ID": ["Secret Identity", "Secret Identity", None, "Public Identity"],
        "ALIGN": ["Good Characters", "Good Characters", "Bad Characters", "Reformed Criminals"],
        "EYE": ["Hazel Eyes", "Blue Eyes", None, "Red Eyes"],
        "HAIR": ["Brown Hair", "Black Hair", None, "No Hair"],
        "SEX": ["Male Characters", "Male Characters", "Female Characters", "Agender Characters"],
        "GSM": [None, None, "Bisexual Characters", None],
        "ALIVE": ["Living Characters", "Living Characters", "Deceased Characters", "Living Characters"],
        "APPEARANCES": [4043.0, 3093.0, None, 5.0],
        "FIRST APPEARANCE": ["Aug-62", "1939, May", "Mar-41", "1987, February"],
        "Year": [1962.0, None, 1941.0, None],     # Marvel rows only
        "publisher": ["Marvel", "DC", "Marvel", "DC"],
        "YEAR": [None, 1939.0, None, 1987.0],      # DC rows only
    })
