"""Naming validation (Rules 26-32) and directory naming (Rule 3)."""

import re
from pathlib import Path

from result import ValidationResult

# Files that are explicitly required with uppercase or underscores
NAMING_EXEMPT = {
    'AGENTS.md', 'ARCHITECTURE.md',
    'DESIGN.md', 'DEVELOPMENT.md', 'TESTING.md',
    'RELIABILITY.md', 'SECURITY.md', 'QUALITY_SCORE.md',
}


def validate_naming(root: Path, result: ValidationResult):
    """Validate file and directory naming conventions."""
    agentic_dir = root / 'agentic'
    if not agentic_dir.is_dir():
        return

    _check_directory_naming(root, result, agentic_dir)

    for md_file in agentic_dir.rglob('*.md'):
        name = md_file.name
        rel = md_file.relative_to(root)

        if name in NAMING_EXEMPT:
            continue

        # Rule 26: lowercase
        if name != name.lower():
            result.add_error('naming',
                f'Filename must be lowercase: {rel}')

        # Rule 27: hyphens not underscores
        stem = md_file.stem
        if '_' in stem:
            result.add_error('naming',
                f'Filename must use hyphens, not underscores: {rel}')
        if ' ' in name:
            result.add_error('naming',
                f'Filename must not contain spaces: {rel}')

    # Rule 29: ADR naming adr-NNNN-[title].md
    decisions_dir = agentic_dir / 'decisions'
    if decisions_dir.is_dir():
        skip = {'index.md', 'adr-template.md'}
        for md in decisions_dir.glob('*.md'):
            if md.name in skip:
                continue
            if not re.match(r'^adr-\d{4}-.+\.md$', md.name):
                result.add_error('naming',
                    f'ADR must follow adr-NNNN-[title].md pattern: '
                    f'{md.relative_to(root)}')

    # Rule 30: concept naming
    concepts_dir = agentic_dir / 'domain' / 'concepts'
    if concepts_dir.is_dir():
        for md in concepts_dir.glob('*.md'):
            if not re.match(r'^[a-z][a-z0-9-]*\.md$', md.name):
                result.add_error('naming',
                    f'Concept file must be lowercase-hyphenated: '
                    f'{md.relative_to(root)}')

    # Rule 31: workflow naming
    workflows_dir = agentic_dir / 'domain' / 'workflows'
    if workflows_dir.is_dir():
        for md in workflows_dir.glob('*.md'):
            if not re.match(r'^[a-z][a-z0-9-]*\.md$', md.name):
                result.add_error('naming',
                    f'Workflow file must be lowercase-hyphenated: '
                    f'{md.relative_to(root)}')

    # Rule 32: exec-plan naming
    active_dir = agentic_dir / 'exec-plans' / 'active'
    if active_dir.is_dir():
        for md in active_dir.glob('*.md'):
            if not re.match(r'^[a-z][a-z0-9-]*\.md$', md.name):
                result.add_error('naming',
                    f'Exec-plan file must be lowercase-hyphenated: '
                    f'{md.relative_to(root)}')


def _check_directory_naming(root: Path, result: ValidationResult, directory: Path):
    """Ensure all directories are lowercase with hyphens (Rule 3)."""
    for item in directory.rglob('*'):
        if not item.is_dir():
            continue
        name = item.name
        rel = item.relative_to(root)
        if name != name.lower():
            result.add_error('naming',
                f'Directory name must be lowercase: {rel}')
        if '_' in name or ' ' in name:
            result.add_error('naming',
                f'Directory name must use hyphens, not underscores/spaces: {rel}')
