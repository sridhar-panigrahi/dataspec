"""Tests for schema parsing and representation."""

import os
import pytest

from dataspec.schema import DatasetSchema, ColumnSpec, ColumnConstraints

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


class TestSchemaLoading:

    def test_load_valid_schema(self):
        schema = DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))
        assert schema.dataset.name == "Test Dataset"
        assert schema.schema_version == "1.0"
        assert len(schema.columns) == 3

    def test_column_names(self):
        schema = DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))
        assert schema.column_names == ["x", "y", "label"]

    def test_required_columns(self):
        schema = DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))
        assert schema.required_columns == ["x", "y"]

    def test_column_constraints(self):
        schema = DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))
        x = schema.get_column("x")
        assert x is not None
        assert x.constraints.min == 0.0
        assert x.constraints.max == 100.0
        assert x.constraints.nullable is False
        assert x.constraints.finite is True

    def test_row_constraints(self):
        schema = DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))
        assert schema.row_constraints.min_rows == 1
        assert schema.row_constraints.max_rows == 1000

    def test_custom_checks(self):
        schema = DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))
        assert len(schema.custom_checks) == 1
        assert schema.custom_checks[0].name == "x_positive_sum"

    def test_get_nonexistent_column(self):
        schema = DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))
        assert schema.get_column("nonexistent") is None


class TestColumnSpec:

    def test_from_dict(self):
        data = {
            "name": "pT",
            "type": "float",
            "unit": "GeV",
            "description": "Transverse momentum",
            "required": True,
            "constraints": {"min": 0.0, "finite": True},
        }
        col = ColumnSpec.from_dict(data)
        assert col.name == "pT"
        assert col.dtype == "float"
        assert col.unit == "GeV"
        assert col.constraints.min == 0.0
        assert col.constraints.finite is True

    def test_defaults(self):
        col = ColumnSpec.from_dict({"name": "x"})
        assert col.dtype == "float"
        assert col.required is True
        assert col.constraints.nullable is True
