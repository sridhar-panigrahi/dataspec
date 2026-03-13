"""Tests for dataset card generation."""

import os
import pytest

from dataspec.schema import DatasetSchema
from dataspec.docgen import generate_datacard

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


class TestDocGen:

    def test_generates_markdown(self):
        schema = DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))
        content = generate_datacard(schema)
        assert "# Dataset Card:" in content
        assert "Test Dataset" in content

    def test_contains_columns_table(self):
        schema = DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))
        content = generate_datacard(schema)
        assert "## Columns" in content
        assert "`x`" in content
        assert "`y`" in content

    def test_contains_constraints(self):
        schema = DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))
        content = generate_datacard(schema)
        assert "## Constraints" in content

    def test_contains_custom_checks(self):
        schema = DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))
        content = generate_datacard(schema)
        assert "x_positive_sum" in content

    def test_write_to_file(self, tmp_path):
        schema = DatasetSchema.from_yaml(os.path.join(FIXTURES, "valid_schema.yaml"))
        output = str(tmp_path / "card.md")
        generate_datacard(schema, output_path=output)
        assert os.path.exists(output)
        with open(output) as f:
            assert "Dataset Card" in f.read()
