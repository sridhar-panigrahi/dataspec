# dataspec

A lightweight Python framework for defining, validating, and documenting scientific datasets using YAML schemas.

**Author:** Shridhar Panigrahi

---

## Problem

Scientists produce datasets in many formats (CSV, HDF5, Parquet) but rarely include machine-readable descriptions of what the data contains, how it was produced, or whether it's internally consistent. This leads to:

- Silent data corruption going unnoticed
- Misinterpretation of column meanings and units
- Irreproducible analysis due to undocumented assumptions

## Solution

`dataspec` provides:

- **Schema definition** in YAML — describe columns, types, units, ranges, and relationships
- **Automated validation** — check that a dataset conforms to its schema
- **Documentation generation** — produce human-readable dataset cards from schemas
- **Multi-format support** — validate CSV, HDF5, Parquet, and NumPy files
- **CLI interface** — validate datasets from the command line

## Architecture

```
YAML Schema  ──►  Schema Parser  ──►  DatasetSchema
                                            │
Dataset File  ──►  Data Loader   ──►   DataFrame
                                            │
                              ┌─────────────┼─────────────┐
                              ▼             ▼             ▼
                        Validator      Doc Generator    CLI
                              │             │
                              ▼             ▼
                       ValidationReport  Dataset Card
```

## Installation

```bash
git clone https://github.com/sridhar-panigrahi/dataspec.git
cd dataspec
pip install -e .
```

## Quick Start

### Define a schema

```yaml
# schema.yaml
schema_version: "1.0"
dataset:
  name: "Particle Measurements"
  description: "Cross-section data with uncertainties"

columns:
  - name: "pT"
    type: "float"
    unit: "GeV"
    constraints:
      min: 0.0
      finite: true

  - name: "cross_section"
    type: "float"
    constraints:
      nullable: false

custom_checks:
  - name: "positive_xsec"
    column: "cross_section"
    check: "sum > 0"
```

### Validate in Python

```python
from dataspec.schema import DatasetSchema
from dataspec.loader import load_data
from dataspec.validator import SchemaValidator
from dataspec.reporter import ValidationReport

schema = DatasetSchema.from_yaml("schema.yaml")
df = load_data("data.csv")

validator = SchemaValidator()
results = validator.validate(df, schema)

report = ValidationReport(results)
print(report.to_text())
# Validation Report: 8 passed, 0 failed, 0 warnings
```

### Validate from CLI

```bash
dataspec validate data.csv --schema schema.yaml
dataspec inspect data.csv
dataspec docgen schema.yaml --output datacard.md
```

### Generate documentation

```python
from dataspec.docgen import generate_datacard

schema = DatasetSchema.from_yaml("schema.yaml")
generate_datacard(schema, output_path="datacard.md")
```

## Repository Structure

```
dataspec/
├── dataspec/
│   ├── schema.py        # Schema parsing and representation
│   ├── loader.py        # Multi-format data loading (CSV, HDF5, Parquet, NumPy)
│   ├── validator.py     # Schema validation engine
│   ├── reporter.py      # Validation report formatting
│   ├── docgen.py        # Dataset card generation
│   └── cli.py           # Command-line interface
├── tests/               # 35 pytest tests
├── examples/
│   ├── particle_physics/  # HEP cross-section schema + data
│   └── climate/           # Weather station schema + data
├── setup.py
└── requirements.txt
```

## Examples

Two domain examples are included:

1. **Particle physics** — Z+jets differential cross-section with statistical and systematic uncertainties
2. **Climate science** — Weather station readings with temperature, humidity, and pressure

Both demonstrate that `dataspec` is domain-agnostic while being directly useful for scientific data workflows.

## Tests

```bash
python -m pytest tests/ -v   # 35 tests
```

## Design Decisions

- **YAML schemas** — human-readable, diff-friendly, natively supported across languages
- **Multi-format loading** — scientists shouldn't have to convert data just to validate it
- **Validation results, not exceptions** — see all issues at once rather than stopping at the first
- **Custom checks** — simple expression language for domain-specific rules without writing code
- **Dataset cards** — auto-generated documentation ensures schemas stay in sync with docs

## Future Improvements

- JSON Schema output for interoperability with web-based validation tools
- Schema registry for sharing and versioning schemas across teams
- CI/CD integration (GitHub Actions) for automated dataset validation on push
- Covariance matrix support for correlated uncertainties
- Schema inference from existing datasets
