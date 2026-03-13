"""Validation report generation.

Formats validation results into human-readable text or structured JSON.
"""

import json
from typing import Dict, List

from .validator import ValidationResult


class ValidationReport:
    """Formatted report of validation results.

    Parameters
    ----------
    results : list of ValidationResult
        Results from a schema validation run.
    """

    def __init__(self, results: List[ValidationResult]):
        self.results = results

    @property
    def passed(self) -> bool:
        """True if no errors (warnings are acceptable)."""
        return all(
            r.passed or r.severity == "warning" for r in self.results
        )

    @property
    def n_passed(self) -> int:
        return sum(1 for r in self.results if r.passed)

    @property
    def n_failed(self) -> int:
        return sum(1 for r in self.results if not r.passed and r.severity == "error")

    @property
    def n_warnings(self) -> int:
        return sum(1 for r in self.results if not r.passed and r.severity == "warning")

    def summary(self) -> str:
        """One-line summary of results."""
        return (
            f"{self.n_passed} passed, {self.n_failed} failed, "
            f"{self.n_warnings} warnings"
        )

    def to_text(self) -> str:
        """Format results as human-readable text."""
        lines = [f"Validation Report: {self.summary()}", "=" * 50]
        for r in self.results:
            lines.append(str(r))
        return "\n".join(lines)

    def to_json(self) -> str:
        """Format results as structured JSON."""
        data = {
            "summary": {
                "passed": self.n_passed,
                "failed": self.n_failed,
                "warnings": self.n_warnings,
                "overall": "PASS" if self.passed else "FAIL",
            },
            "checks": [
                {
                    "name": r.name,
                    "passed": r.passed,
                    "message": r.message,
                    "severity": r.severity,
                }
                for r in self.results
            ],
        }
        return json.dumps(data, indent=2)

    def failed_checks(self) -> List[ValidationResult]:
        """Return only failed checks."""
        return [r for r in self.results if not r.passed]
