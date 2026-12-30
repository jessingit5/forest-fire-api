import pandas as pd
import pytest

from src.clean import COLUMNS, load_clean


@pytest.fixture(scope="module")
def df():
    return load_clean()


def test_shape_and_columns(df):
    assert list(df.columns) == COLUMNS
    assert len(df) == 244


def test_no_missing_and_numeric(df):
    assert df.isna().sum().sum() == 0
    for col in COLUMNS:
        if col != "region":
            assert pd.api.types.is_numeric_dtype(df[col]), col


def test_labels(df):
    assert df["fire"].value_counts().to_dict() == {1: 138, 0: 106}


def test_regions(df):
    assert df["region"].value_counts().to_dict() == {"bejaia": 122, "sidi": 122}


def test_broken_row_was_repaired_not_dropped(df):
    row = df[(df.region == "sidi") & (df.day == 14) & (df.month == 7)].iloc[0]
    assert (row.dc, row.isi, row.bui, row.fwi) == (14.6, 9, 12.5, 10.4)
    assert row.fire == 1
