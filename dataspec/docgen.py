"""Dataset card (documentation) generation from schemas.

Produces a human-readable Markdown document describing a dataset's
structure, column definitions, and validation constraints.
"""

from datetime import datetime
from typing import Optional

from .schema import DatasetSchema


def generate_datacard(schema: DatasetSchema, output_path: Optional[str] = None) -> str:
    """Generate a Markdown dataset card from a schema.

    Parameters
    ----------
    schema : DatasetSchema
        The dataset schema to document.
    output_path : str, optional
        If provided, write the card to this file.

    Returns
    -------
    str
        Markdown content of the dataset card.
    """
    lines = []

    # Header
    lines.append(f"# Dataset Card: {schema.dataset.name or 'Unnamed'}")
    lines.append("")

    if schema.dataset.description:
        lines.append(f"**Description:** {schema.dataset.description}")
        lines.append("")

    if schema.dataset.author:
        lines.append(f"**Author:** {schema.dataset.author}")

    lines.append(f"**Schema version:** {schema.schema_version}")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("")

    # Column table
    lines.append("## Columns")
    lines.append("")
    lines.append("| Name | Type | Unit | Required | Description |")
    lines.append("|------|------|------|----------|-------------|")

    for col in schema.columns:
        req = "Yes" if col.required else "No"
        lines.append(
            f"| `{col.name}` | {col.dtype} | {col.unit or '—'} | {req} | {col.description} |"
        )

    lines.append("")

    # Constraints
    has_constraints = any(
        c.constraints.min is not None
        or c.constraints.max is not None
        or c.constraints.finite
        or not c.constraints.nullable
        for c in schema.columns
    )

    if has_constraints:
        lines.append("## Constraints")
        lines.append("")
        lines.append("| Column | Min | Max | Nullable | Finite |")
        lines.append("|--------|-----|-----|----------|--------|")

        for col in schema.columns:
            c = col.constraints
            if c.min is not None or c.max is not None or c.finite or not c.nullable:
                lines.append(
                    f"| `{col.name}` | "
                    f"{c.min if c.min is not None else '—'} | "
                    f"{c.max if c.max is not None else '—'} | "
                    f"{'Yes' if c.nullable else 'No'} | "
                    f"{'Yes' if c.finite else '—'} |"
                )

        lines.append("")

    # Row constraints
    rc = schema.row_constraints
    if rc.min_rows is not None or rc.max_rows is not None:
        lines.append("## Row Constraints")
        lines.append("")
        if rc.min_rows is not None:
            lines.append(f"- Minimum rows: {rc.min_rows}")
        if rc.max_rows is not None:
            lines.append(f"- Maximum rows: {rc.max_rows}")
        lines.append("")

    # Custom checks
    if schema.custom_checks:
        lines.append("## Custom Validation Checks")
        lines.append("")
        for check in schema.custom_checks:
            lines.append(f"- **{check.name}**: {check.description or check.check}")
        lines.append("")

    content = "\n".join(lines)

    if output_path:
        with open(output_path, "w") as f:
            f.write(content)

    return content
