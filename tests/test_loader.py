"""Tests for the multi-format data loader."""

import os
import pytest
import pandas as pd

from dataspec.loader import load_data, detect_format

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


class TestDetectFormat:

    def test_csv(self):
        assert detect_format("data.csv") == "csv"

    def test_hdf5(self):
        assert detect_format("data.h5") == "hdf5"
        assert detect_format("data.hdf5") == "hdf5"

    def test_parquet(self):
        assert detect_format("data.parquet") == "parquet"

    def test_numpy(self):
        assert detect_format("data.npy") == "numpy"
        assert detect_format("data.npz") == "numpy"

    def test_unknown_raises(self):
        with pytest.raises(ValueError, match="Unsupported"):
            detect_format("data.xlsx")


class TestLoadData:

    def test_load_csv(self):
        df = load_data(os.path.join(FIXTURES, "valid_data.csv"))
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 5
        assert "x" in df.columns

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_data("/nonexistent/path.csv")

    def test_explicit_format(self):
        df = load_data(os.path.join(FIXTURES, "valid_data.csv"), fmt="csv")
        assert len(df) == 5
