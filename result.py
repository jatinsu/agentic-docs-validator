"""Validation result model."""

from dataclasses import dataclass, field
from typing import List, Tuple


@dataclass
class ValidationResult:
    """Holds validation results with errors and warnings."""
    passed: bool = True
    errors: List[Tuple[str, str]] = field(default_factory=list)
    warnings: List[Tuple[str, str]] = field(default_factory=list)

    def add_error(self, category: str, message: str):
        self.errors.append((category, message))
        self.passed = False

    def add_warning(self, category: str, message: str):
        self.warnings.append((category, message))
