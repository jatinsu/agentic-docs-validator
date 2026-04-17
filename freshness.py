"""Freshness validation — git-based age checking and TODO scanning.

Flags markdown files in agentic/ that contain TODO markers and have not
been modified (per git history) in over 30 days.

Thresholds (from agentic-docs-guide):
    - 1-5 stale TODOs  → warnings
    - 6+  stale TODOs  → error (must update or move to tech-debt-tracker.md)
"""

import logging
import subprocess
import time
from pathlib import Path

from result import ValidationResult

logger = logging.getLogger(__name__)

STALE_THRESHOLD_DAYS = 30
MAX_STALE_TODOS = 5


def validate_freshness(root: Path, result: ValidationResult):
    """Check for stale TODOs in agentic/ markdown files."""
    agentic_dir = root / 'agentic'
    if not agentic_dir.is_dir():
        return

    if not _is_git_repo(root):
        result.add_warning('freshness',
            'Not a git repository — cannot check file freshness')
        return

    md_files = sorted(agentic_dir.rglob('*.md'))
    if not md_files:
        return

    stale_files = []
    now = int(time.time())

    for md_file in md_files:
        if not _file_contains_todo(md_file):
            continue

        last_modified = _git_last_modified(root, md_file)
        if last_modified == 0:
            continue

        days_old = (now - last_modified) // 86400
        if days_old > STALE_THRESHOLD_DAYS:
            rel = md_file.relative_to(root)
            stale_files.append((rel, days_old))

    for rel_path, days in stale_files:
        result.add_warning('freshness',
            f'{rel_path} has TODO and hasn\'t been updated in {days} days')

    if len(stale_files) > MAX_STALE_TODOS:
        result.add_error('freshness',
            f'Too many stale TODOs ({len(stale_files)}). '
            f'Update or move to tech-debt-tracker.md')


def _is_git_repo(root: Path) -> bool:
    """Check whether root is inside a git working tree."""
    try:
        proc = subprocess.run(
            ['git', 'rev-parse', '--is-inside-work-tree'],
            capture_output=True, text=True, cwd=str(root)
        )
        return proc.returncode == 0
    except FileNotFoundError:
        return False


def _git_last_modified(root: Path, filepath: Path) -> int:
    """Return the Unix timestamp of the last commit that touched filepath."""
    try:
        rel_path = filepath.relative_to(root)
        proc = subprocess.run(
            ['git', 'log', '-1', '--format=%ct', str(rel_path)],
            capture_output=True, text=True, cwd=str(root)
        )
        output = proc.stdout.strip()
        return int(output) if output else 0
    except (subprocess.SubprocessError, ValueError):
        return 0


def _file_contains_todo(filepath: Path) -> bool:
    """Return True if the file contains the literal text 'TODO'."""
    try:
        return 'TODO' in filepath.read_text(encoding='utf-8', errors='replace')
    except OSError:
        return False
