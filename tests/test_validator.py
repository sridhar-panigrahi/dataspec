"""Tests for the schema validation engine."""

import os
import numpy as np
import pandas as pd
import pytest

from dataspec.schema import DatasetSchema
from dataspec.validator import SchemaValidator, ValidationResult

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


@pytest.fixture
def schema():
    return DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))


@pytest.fixture
def validator():
    return SchemaValidator()


@pytest.fixture
def valid_df():
    return pd.DataFrame({
        "x": [1.0, 2.0, 3.0, 4.0, 5.0],
        "y": [10.5, 20.3, 30.1, 40.8, 50.2],
        "label": ["A", "B", "A", "C", "B"],
    })


class TestRequiredColumns:

    def test_all_present(self, validator, schema, valid_df):
        results = validator._check_required_columns(valid_df, schema)
        assert all(r.passed for r in results)

    def test_missing_column(self, validator, schema):
        df = pd.DataFrame({"x": [1.0], "label": ["A"]})  # missing 'y'
        results = validator._check_required_columns(df, schema)
        failed = [r for r in results if not r.passed]
        assert len(failed) == 1
        assert "y" in failed[0].message


class TestConstraints:

    def test_valid_data(self, validator, schema, valid_df):
        results = validator._check_constraints(valid_df, schema)
        assert all(r.passed for r in results)

    def test_below_min(self, validator, schema):
        df = pd.DataFrame({"x": [-5.0, 2.0], "y": [1.0, 2.0]})
        results = validator._check_constraints(df, schema)
        failed = [r for r in results if not r.passed]
        assert any("below min" in r.message for r in failed)

    def test_above_max(self, validator, schema):
        df = pd.DataFrame({"x": [50.0, 200.0], "y": [1.0, 2.0]})
        results = validator._check_constraints(df, schema)
        failed = [r for r in results if not r.passed]
        assert any("above max" in r.message for r in failed)

    def test_null_in_non_nullable(self, validator, schema):
        df = pd.DataFrame({"x": [1.0, np.nan], "y": [1.0, 2.0]})
        results = validator._check_constraints(df, schema)
        failed = [r for r in results if not r.passed]
        assert any("null" in r.message for r in failed)

    def test_non_finite(self, validator, schema):
        df = pd.DataFrame({"x": [1.0, np.inf], "y": [1.0, 2.0]})
        results = validator._check_constraints(df, schema)
        failed = [r for r in results if not r.passed]
        assert any("non-finite" in r.message or "above max" in r.message for r in failed)


class TestRowConstraints:

    def test_valid_count(self, validator, schema, valid_df):
        results = validator._check_row_constraints(valid_df, schema)
        assert all(r.passed for r in results)

    def test_too_few_rows(self, validator, schema):
        df = pd.DataFrame({"x": pd.Series(dtype=float)})
        results = validator._check_row_constraints(df, schema)
        failed = [r for r in results if not r.passed]
        assert len(failed) == 1


class TestCustomChecks:

    def test_passing_check(self, validator, schema, valid_df):
        results = validator._check_custom(valid_df, schema)
        assert all(r.passed for r in results)

    def test_failing_check(self, validator, schema):
        df = pd.DataFrame({"x": [0.0, 0.0, 0.0], "y": [1.0, 2.0, 3.0]})
        results = validator._check_custom(df, schema)
        failed = [r for r in results if not r.passed]
        assert len(failed) == 1


class TestFullValidation:

    def test_valid_data_passes(self, validator, schema, valid_df):
        results = validator.validate(valid_df, schema)
        errors = [r for r in results if not r.passed and r.severity == "error"]
        assert len(errors) == 0

    def test_invalid_data_fails(self, validator, schema):
        df = pd.DataFrame({
            "x": [-5.0, 200.0, 3.0],
            "y": [1.0, np.nan, 3.0],
        })
        results = validator.validate(df, schema)
        errors = [r for r in results if not r.passed]
        assert len(errors) > 0
