"""Main validator orchestrator.

Runs two layers of validation:
1. Guide scripts (imported from agentic-docs-guide) — structure, files,
   line limits, placeholders, navigation depth, context budget.
2. Local checks (unique to this project) — content rules, deep frontmatter
   field validation, file/directory naming conventions.
"""

import logging
import subprocess
from pathlib import Path

from result import ValidationResult
from content import validate_content
from freshness import validate_freshness
from frontmatter import validate_frontmatter
from naming import validate_naming

logger = logging.getLogger(__name__)

SCRIPTS_DIR = Path(__file__).resolve().parent


class AgenticDocsValidator:
    """Validates agentic documentation structure and content."""

    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.root = self._find_root()
        self.result = ValidationResult()

    def _find_root(self) -> Path:
        """Find the root directory containing the agentic/ structure."""
        if (self.base_path / 'agentic').is_dir():
            return self.base_path

        if self.base_path.is_dir():
            for child in self.base_path.iterdir():
                if child.is_dir() and (child / 'agentic').is_dir():
                    return child

        return self.base_path

    def validate(self, checks: str = 'all'):
        """Run validation checks based on the requested mode.

        Modes:
            all       — guide scripts + local checks + metrics
            structure — guide structure script + local checks (no metrics)
            metrics   — metrics scripts only (navigation depth, context budget)
        """
        self.result = ValidationResult()

        if not self.base_path.is_dir():
            self.result.add_error('structure', f'Base path does not exist: {self.base_path}')
            return

        if checks in ('all', 'structure'):
            self._run_guide_structure_validation()
            validate_content(self.root, self.result)
            validate_freshness(self.root, self.result)
            validate_frontmatter(self.root, self.result)
            validate_naming(self.root, self.result)

        if checks in ('all', 'metrics'):
            self._run_navigation_depth()
            self._run_context_budget()

    def _run_guide_structure_validation(self):
        """Run the guide's validate-structure.sh for directory/file checks."""
        script = SCRIPTS_DIR / 'validate-structure.sh'
        if not script.exists():
            self.result.add_error('structure',
                f'Guide validation script not found: {script}')
            return

        try:
            proc = subprocess.run(
                ['bash', str(script)],
                capture_output=True, text=True,
                cwd=str(self.root)
            )
            for line in proc.stdout.splitlines():
                if '\u274c' in line:  # ❌
                    msg = line.split('\u274c', 1)[1].strip()
                    self.result.add_error('structure', msg)
                elif '\u26a0' in line:  # ⚠
                    msg = line.split('\u26a0', 1)[1].strip()
                    if msg.startswith('\ufe0f'):
                        msg = msg[1:].strip()
                    self.result.add_warning('structure', msg)
        except Exception as e:
            self.result.add_error('structure',
                f'Failed to run validation script: {e}')

    def _run_navigation_depth(self):
        """Run the guide's measure-navigation-depth.py."""
        script = SCRIPTS_DIR / 'measure-navigation-depth.py'
        if not script.exists():
            self.result.add_warning('metrics',
                'Navigation depth script not found — skipping')
            return

        try:
            proc = subprocess.run(
                ['python3', str(script), '--max-depth', '3'],
                capture_output=True, text=True,
                cwd=str(self.root)
            )
            output = proc.stdout
            if '\u274c FAILED' in output:
                for line in output.splitlines():
                    line = line.strip()
                    if 'unreachable' in line.lower() and line.startswith('\u274c'):
                        self.result.add_error('metrics', line.strip())
                    elif 'exceeding' in line.lower() or 'OVER' in line:
                        self.result.add_error('metrics', line.strip())
                if not any(c == 'metrics' for c, _ in self.result.errors):
                    self.result.add_error('metrics',
                        'Navigation depth check failed')
            elif '\u2705 PASSED' in output:
                logger.info('Navigation depth check passed')
        except Exception as e:
            self.result.add_error('metrics',
                f'Failed to run navigation depth script: {e}')

    def _run_context_budget(self):
        """Run the guide's measure-context-budget.py."""
        script = SCRIPTS_DIR / 'measure-context-budget.py'
        if not script.exists():
            self.result.add_warning('metrics',
                'Context budget script not found — skipping')
            return

        try:
            proc = subprocess.run(
                ['python3', str(script), '--max-budget', '700'],
                capture_output=True, text=True,
                cwd=str(self.root)
            )
            output = proc.stdout
            if '\u274c FAILED' in output:
                for line in output.splitlines():
                    if '\u274c OVER' in line:
                        self.result.add_error('metrics', line.strip())
                if not any(c == 'metrics' for c, _ in self.result.errors):
                    self.result.add_error('metrics',
                        'Context budget check failed')
            elif '\u2705 PASSED' in output:
                logger.info('Context budget check passed')
        except Exception as e:
            self.result.add_error('metrics',
                f'Failed to run context budget script: {e}')

    def print_results(self):
        """Print a categorized summary of validation results."""
        total_errors = len(self.result.errors)
        total_warnings = len(self.result.warnings)

        if self.result.passed and total_warnings == 0:
            print("\nAll validation checks passed!")
            return

        if total_errors:
            print(f"\nValidation FAILED with {total_errors} error(s)")
            print("\nErrors:")
            by_cat = {}
            for cat, msg in self.result.errors:
                by_cat.setdefault(cat, []).append(msg)
            for cat in sorted(by_cat):
                print(f"\n  [{cat.upper()}]")
                for msg in by_cat[cat]:
                    print(f"    - {msg}")

        if total_warnings:
            print(f"\n{total_warnings} warning(s)")
            print("\nWarnings:")
            by_cat = {}
            for cat, msg in self.result.warnings:
                by_cat.setdefault(cat, []).append(msg)
            for cat in sorted(by_cat):
                print(f"\n  [{cat.upper()}]")
                for msg in by_cat[cat]:
                    print(f"    ~ {msg}")

        if self.result.passed:
            print("\nValidation passed (with warnings)")
        else:
            print(f"\nValidation FAILED ({total_errors} errors, {total_warnings} warnings)")
