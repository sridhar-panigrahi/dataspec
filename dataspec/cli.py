"""Command-line interface for dataspec.

Usage:
    dataspec validate data.csv --schema schema.yaml
    dataspec inspect data.csv
    dataspec docgen schema.yaml --output datacard.md
"""

import argparse
import sys

from .loader import load_data
from .schema import DatasetSchema
from .validator import SchemaValidator
from .reporter import ValidationReport
from .docgen import generate_datacard


def cmd_validate(args):
    """Validate a data file against a schema."""
    schema = DatasetSchema.from_yaml(args.schema)
    df = load_data(args.data)
    validator = SchemaValidator()
    results = validator.validate(df, schema)
    report = ValidationReport(results)

    print(report.to_text())

    if not report.passed:
        sys.exit(1)


def cmd_inspect(args):
    """Show basic statistics of a data file."""
    df = load_data(args.data)
    print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"\nColumns:")
    for col in df.columns:
        dtype = df[col].dtype
        nulls = df[col].isnull().sum()
        print(f"  {col}: {dtype}, {nulls} nulls")
    print(f"\nSummary:")
    print(df.describe().to_string())


def cmd_docgen(args):
    """Generate a dataset card from a schema."""
    schema = DatasetSchema.from_yaml(args.schema)
    output = args.output or "datacard.md"
    content = generate_datacard(schema, output_path=output)
    print(f"Dataset card written to {output}")


def main():
    """Entry point for the dataspec CLI."""
    parser = argparse.ArgumentParser(
        prog="dataspec",
        description="Scientific dataset specification and validation",
    )
    subparsers = parser.add_subparsers(dest="command")

    # validate
    p_validate = subparsers.add_parser("validate", help="Validate a dataset")
    p_validate.add_argument("data", help="Path to the data file")
    p_validate.add_argument("--schema", required=True, help="Path to YAML schema")

    # inspect
    p_inspect = subparsers.add_parser("inspect", help="Inspect a dataset")
    p_inspect.add_argument("data", help="Path to the data file")

    # docgen
    p_docgen = subparsers.add_parser("docgen", help="Generate dataset card")
    p_docgen.add_argument("schema", help="Path to YAML schema")
    p_docgen.add_argument("--output", help="Output file path")

    args = parser.parse_args()

    if args.command == "validate":
        cmd_validate(args)
    elif args.command == "inspect":
        cmd_inspect(args)
    elif args.command == "docgen":
        cmd_docgen(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
