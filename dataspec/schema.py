"""Schema definition and parsing for scientific datasets.

Parses YAML schema files into typed Python objects that describe
the expected structure, types, and constraints of a dataset.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import yaml


@dataclass
class ColumnConstraints:
    """Constraints on a single column's values."""
    min: Optional[float] = None
    max: Optional[float] = None
    nullable: bool = True
    finite: bool = False
    allowed_values: Optional[List[Any]] = None

    @classmethod
    def from_dict(cls, data: Dict) -> "ColumnConstraints":
        return cls(
            min=data.get("min"),
            max=data.get("max"),
            nullable=data.get("nullable", True),
            finite=data.get("finite", False),
            allowed_values=data.get("allowed_values"),
        )


@dataclass
class ColumnSpec:
    """Specification for a single column in the dataset."""
    name: str
    dtype: str  # "float", "int", "string", "bool", "datetime"
    unit: str = ""
    description: str = ""
    required: bool = True
    constraints: ColumnConstraints = field(default_factory=ColumnConstraints)

    @classmethod
    def from_dict(cls, data: Dict) -> "ColumnSpec":
        constraints = ColumnConstraints.from_dict(data.get("constraints", {}))
        return cls(
            name=data["name"],
            dtype=data.get("type", "float"),
            unit=data.get("unit", ""),
            description=data.get("description", ""),
            required=data.get("required", True),
            constraints=constraints,
        )


@dataclass
class RowConstraints:
    """Constraints on the number of rows."""
    min_rows: Optional[int] = None
    max_rows: Optional[int] = None

    @classmethod
    def from_dict(cls, data: Dict) -> "RowConstraints":
        return cls(
            min_rows=data.get("min_rows"),
            max_rows=data.get("max_rows"),
        )


@dataclass
class CustomCheck:
    """A user-defined validation check expressed as a simple rule."""
    name: str
    description: str = ""
    column: str = ""
    check: str = ""  # e.g., "sum > 0", "mean < 100"

    @classmethod
    def from_dict(cls, data: Dict) -> "CustomCheck":
        return cls(
            name=data.get("name", ""),
            description=data.get("description", ""),
            column=data.get("column", ""),
            check=data.get("check", ""),
        )


@dataclass
class DatasetInfo:
    """Metadata about the dataset itself."""
    name: str = ""
    description: str = ""
    author: str = ""
    version: str = ""
    tags: List[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict) -> "DatasetInfo":
        return cls(
            name=data.get("name", ""),
            description=data.get("description", ""),
            author=data.get("author", ""),
            version=data.get("version", ""),
            tags=data.get("tags", []),
        )


@dataclass
class DatasetSchema:
    """Complete schema specification for a dataset.

    Parsed from a YAML file, this object describes the expected
    columns, types, constraints, and custom validation checks.
    """
    schema_version: str = "1.0"
    dataset: DatasetInfo = field(default_factory=DatasetInfo)
    columns: List[ColumnSpec] = field(default_factory=list)
    row_constraints: RowConstraints = field(default_factory=RowConstraints)
    custom_checks: List[CustomCheck] = field(default_factory=list)

    @classmethod
    def from_yaml(cls, path: str) -> "DatasetSchema":
        """Load a schema from a YAML file.

        Parameters
        ----------
        path : str
            Path to the YAML schema file.

        Returns
        -------
        DatasetSchema
        """
        with open(path, "r") as f:
            raw = yaml.safe_load(f)

        dataset = DatasetInfo.from_dict(raw.get("dataset", {}))
        columns = [ColumnSpec.from_dict(c) for c in raw.get("columns", [])]
        row_constraints = RowConstraints.from_dict(raw.get("row_constraints", {}))
        custom_checks = [CustomCheck.from_dict(c) for c in raw.get("custom_checks", [])]

        return cls(
            schema_version=raw.get("schema_version", "1.0"),
            dataset=dataset,
            columns=columns,
            row_constraints=row_constraints,
            custom_checks=custom_checks,
        )

    def to_yaml(self, path: str) -> None:
        """Serialize the schema back to YAML."""
        data = {
            "schema_version": self.schema_version,
            "dataset": {
                "name": self.dataset.name,
                "description": self.dataset.description,
                "author": self.dataset.author,
            },
            "columns": [
                {
                    "name": c.name,
                    "type": c.dtype,
                    "unit": c.unit,
                    "description": c.description,
                    "required": c.required,
                    "constraints": {
                        "min": c.constraints.min,
                        "max": c.constraints.max,
                        "nullable": c.constraints.nullable,
                        "finite": c.constraints.finite,
                    },
                }
                for c in self.columns
            ],
        }
        with open(path, "w") as f:
            yaml.dump(data, f, default_flow_style=False, sort_keys=False)

    @property
    def column_names(self) -> List[str]:
        return [c.name for c in self.columns]

    @property
    def required_columns(self) -> List[str]:
        return [c.name for c in self.columns if c.required]

    def get_column(self, name: str) -> Optional[ColumnSpec]:
        for c in self.columns:
            if c.name == name:
                return c
        return None
