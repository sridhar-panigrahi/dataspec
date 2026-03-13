"""Schema validation engine for scientific datasets.

Validates a Pandas DataFrame against a DatasetSchema, checking
column presence, types, constraints, row counts, and custom rules.
"""

from typing import List, Optional

import numpy as np
import pandas as pd

from .schema import DatasetSchema, ColumnSpec, CustomCheck


class ValidationResult:
    """Result of a single validation check."""

    def __init__(self, name: str, passed: bool, message: str, severity: str = "error"):
        self.name = name
        self.passed = passed
        self.message = message
        self.severity = severity  # "error", "warning", "info"

    def __repr__(self) -> str:
        status = "PASS" if self.passed else self.severity.upper()
        return f"[{status}] {self.name}: {self.message}"


class SchemaValidator:
    """Validates a DataFrame against a DatasetSchema."""

    def validate(self, df: pd.DataFrame, schema: DatasetSchema) -> List[ValidationResult]:
        """Run all validation checks.

        Parameters
        ----------
        df : pd.DataFrame
            Dataset to validate.
        schema : DatasetSchema
            Schema to validate against.

        Returns
        -------
        list of ValidationResult
        """
        results = []
        results.extend(self._check_required_columns(df, schema))
        results.extend(self._check_column_types(df, schema))
        results.extend(self._check_constraints(df, schema))
        results.extend(self._check_row_constraints(df, schema))
        results.extend(self._check_custom(df, schema))
        return results

    def _check_required_columns(
        self, df: pd.DataFrame, schema: DatasetSchema
    ) -> List[ValidationResult]:
        """Check that all required columns are present."""
        results = []
        for col_spec in schema.columns:
            if col_spec.required:
                if col_spec.name in df.columns:
                    results.append(ValidationResult(
                        "required_column", True,
                        f"Column '{col_spec.name}' present",
                    ))
                else:
                    results.append(ValidationResult(
                        "required_column", False,
                        f"Required column '{col_spec.name}' missing",
                    ))
        return results

    def _check_column_types(
        self, df: pd.DataFrame, schema: DatasetSchema
    ) -> List[ValidationResult]:
        """Check that column dtypes are compatible with the schema."""
        type_map = {
            "float": ["float16", "float32", "float64"],
            "int": ["int8", "int16", "int32", "int64", "uint8", "uint16", "uint32", "uint64"],
            "string": ["object", "string", "str"],
            "bool": ["bool"],
            "datetime": ["datetime64"],
        }
        results = []
        for col_spec in schema.columns:
            if col_spec.name not in df.columns:
                continue
            expected_types = type_map.get(col_spec.dtype, [])
            actual = str(df[col_spec.name].dtype)
            compatible = any(t in actual for t in expected_types)
            if compatible:
                results.append(ValidationResult(
                    "column_type", True,
                    f"Column '{col_spec.name}': {actual} matches {col_spec.dtype}",
                ))
            else:
                results.append(ValidationResult(
                    "column_type", False,
                    f"Column '{col_spec.name}': expected {col_spec.dtype}, got {actual}",
                    severity="warning",
                ))
        return results

    def _check_constraints(
        self, df: pd.DataFrame, schema: DatasetSchema
    ) -> List[ValidationResult]:
        """Check column-level constraints (min, max, nullable, finite)."""
        results = []
        for col_spec in schema.columns:
            if col_spec.name not in df.columns:
                continue
            col = df[col_spec.name]
            c = col_spec.constraints

            # Nullable check
            if not c.nullable and col.isnull().any():
                n_null = col.isnull().sum()
                results.append(ValidationResult(
                    "not_nullable", False,
                    f"Column '{col_spec.name}': {n_null} null values (nullable=False)",
                ))
            else:
                results.append(ValidationResult(
                    "not_nullable", True,
                    f"Column '{col_spec.name}': no unexpected nulls",
                ))

            # Finite check (for numeric columns)
            if c.finite and pd.api.types.is_numeric_dtype(col):
                non_finite = (~np.isfinite(col.dropna())).sum()
                if non_finite > 0:
                    results.append(ValidationResult(
                        "finite", False,
                        f"Column '{col_spec.name}': {non_finite} non-finite values",
                    ))
                else:
                    results.append(ValidationResult(
                        "finite", True,
                        f"Column '{col_spec.name}': all values finite",
                    ))

            # Min check
            if c.min is not None and pd.api.types.is_numeric_dtype(col):
                below = (col.dropna() < c.min).sum()
                if below > 0:
                    results.append(ValidationResult(
                        "min_constraint", False,
                        f"Column '{col_spec.name}': {below} values below min={c.min}",
                    ))
                else:
                    results.append(ValidationResult(
                        "min_constraint", True,
                        f"Column '{col_spec.name}': all values >= {c.min}",
                    ))

            # Max check
            if c.max is not None and pd.api.types.is_numeric_dtype(col):
                above = (col.dropna() > c.max).sum()
                if above > 0:
                    results.append(ValidationResult(
                        "max_constraint", False,
                        f"Column '{col_spec.name}': {above} values above max={c.max}",
                    ))
                else:
                    results.append(ValidationResult(
                        "max_constraint", True,
                        f"Column '{col_spec.name}': all values <= {c.max}",
                    ))

            # Allowed values
            if c.allowed_values is not None:
                invalid = ~col.isin(c.allowed_values)
                n_invalid = invalid.sum()
                if n_invalid > 0:
                    results.append(ValidationResult(
                        "allowed_values", False,
                        f"Column '{col_spec.name}': {n_invalid} values not in allowed set",
                    ))

        return results

    def _check_row_constraints(
        self, df: pd.DataFrame, schema: DatasetSchema
    ) -> List[ValidationResult]:
        """Check row count constraints."""
        results = []
        rc = schema.row_constraints

        if rc.min_rows is not None and len(df) < rc.min_rows:
            results.append(ValidationResult(
                "min_rows", False,
                f"Dataset has {len(df)} rows, minimum is {rc.min_rows}",
            ))
        elif rc.min_rows is not None:
            results.append(ValidationResult(
                "min_rows", True,
                f"Dataset has {len(df)} rows (>= {rc.min_rows})",
            ))

        if rc.max_rows is not None and len(df) > rc.max_rows:
            results.append(ValidationResult(
                "max_rows", False,
                f"Dataset has {len(df)} rows, maximum is {rc.max_rows}",
            ))

        return results

    def _check_custom(
        self, df: pd.DataFrame, schema: DatasetSchema
    ) -> List[ValidationResult]:
        """Evaluate custom check expressions.

        Supports simple expressions like "sum > 0", "mean < 100".
        """
        results = []
        for check in schema.custom_checks:
            if not check.column or check.column not in df.columns:
                results.append(ValidationResult(
                    f"custom:{check.name}", False,
                    f"Column '{check.column}' not found for custom check",
                    severity="warning",
                ))
                continue

            col = df[check.column]
            try:
                passed = self._evaluate_check(col, check.check)
                results.append(ValidationResult(
                    f"custom:{check.name}",
                    passed,
                    f"{check.description or check.check}: {'passed' if passed else 'failed'}",
                ))
            except Exception as e:
                results.append(ValidationResult(
                    f"custom:{check.name}", False,
                    f"Error evaluating '{check.check}': {e}",
                    severity="error",
                ))

        return results

    @staticmethod
    def _evaluate_check(col: pd.Series, expression: str) -> bool:
        """Evaluate a simple check expression against a column.

        Supported forms: "sum > 0", "mean < 100", "std < 50", "min >= 0".
        """
        parts = expression.split()
        if len(parts) != 3:
            raise ValueError(f"Cannot parse expression: '{expression}'")

        func_name, op, value = parts
        value = float(value)

        func_map = {
            "sum": col.sum,
            "mean": col.mean,
            "std": col.std,
            "min": col.min,
            "max": col.max,
            "count": lambda: len(col),
        }

        if func_name not in func_map:
            raise ValueError(f"Unknown function: '{func_name}'")

        result = func_map[func_name]()

        ops = {
            ">": lambda a, b: a > b,
            "<": lambda a, b: a < b,
            ">=": lambda a, b: a >= b,
            "<=": lambda a, b: a <= b,
            "==": lambda a, b: a == b,
            "!=": lambda a, b: a != b,
        }

        if op not in ops:
            raise ValueError(f"Unknown operator: '{op}'")

        return bool(ops[op](result, value))


def validate_file(
    filepath: str,
    schema_path: str,
    fmt: Optional[str] = None,
) -> List[ValidationResult]:
    """Convenience function to validate a file against a schema.

    Parameters
    ----------
    filepath : str
        Path to the data file.
    schema_path : str
        Path to the YAML schema.
    fmt : str, optional
        Data format override.

    Returns
    -------
    list of ValidationResult
    """
    from .loader import load_data

    schema = DatasetSchema.from_yaml(schema_path)
    df = load_data(filepath, fmt=fmt)
    validator = SchemaValidator()
    return validator.validate(df, schema)
