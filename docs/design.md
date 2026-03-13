# Design Document: dataspec

**Author:** Shridhar Panigrahi

## Motivation

Scientific datasets are often shared as raw files (CSV, HDF5) without machine-readable specifications of their contents. This creates friction when datasets are reused by different teams or in different contexts. `dataspec` addresses this by making dataset documentation executable — a YAML schema that both describes and validates data.

## Key Design Choices

### YAML over JSON Schema
JSON Schema is more expressive but harder to read and write by hand. Scientists are the primary audience, and they need to author schemas quickly without learning a complex spec language. YAML provides the right balance of readability and structure.

### Expression-based custom checks
Rather than requiring users to write Python functions for custom validation, `dataspec` uses a simple expression language (`"sum > 0"`, `"mean < 100"`). This keeps schemas self-contained and portable while covering the most common domain-specific checks.

### Multi-format loading
Scientists use whatever format their tools produce. Requiring format conversion before validation adds friction and errors. The auto-detection loader removes this barrier entirely.

### Validation report as a first-class object
The `ValidationReport` class supports text, JSON, and programmatic access. This enables integration into CI/CD pipelines, Jupyter notebooks, and command-line workflows with a single validation run.

## Limitations
- Custom checks are limited to simple aggregation expressions
- No support for cross-column or cross-row constraints yet
- Schema versioning is present but migration tooling is not implemented
