"""Frontmatter validation (Rules 20-25)."""

from pathlib import Path

import yaml

from result import ValidationResult


def validate_frontmatter(root: Path, result: ValidationResult):
    """Validate YAML frontmatter on typed documents."""
    agentic_dir = root / 'agentic'
    if not agentic_dir.is_dir():
        return

    # Rule 20: exec-plans (active + completed)
    for subdir in ('active', 'completed'):
        plans_dir = agentic_dir / 'exec-plans' / subdir
        if not plans_dir.is_dir():
            continue
        for md in plans_dir.glob('*.md'):
            _check_frontmatter(root, result, md, 'exec-plan',
                ['status', 'owner', 'created', 'target'])

    # Rule 21: ADRs
    decisions_dir = agentic_dir / 'decisions'
    if decisions_dir.is_dir():
        skip = {'index.md', 'adr-template.md'}
        for md in decisions_dir.glob('*.md'):
            if md.name in skip:
                continue
            _check_frontmatter(root, result, md, 'ADR',
                ['id', 'title', 'date', 'status', 'deciders'])

    # Rule 22: concept docs
    concepts_dir = agentic_dir / 'domain' / 'concepts'
    if concepts_dir.is_dir():
        for md in concepts_dir.glob('*.md'):
            _check_frontmatter(root, result, md, 'concept',
                ['concept', 'type', 'related'])

    # Rule 23: product specs
    specs_dir = agentic_dir / 'product-specs'
    if specs_dir.is_dir():
        for md in specs_dir.glob('*.md'):
            if md.name == 'index.md':
                continue
            _check_frontmatter(root, result, md, 'product-spec',
                ['feature', 'status', 'owner'])

    # Rule 24: workflow docs
    workflows_dir = agentic_dir / 'domain' / 'workflows'
    if workflows_dir.is_dir():
        for md in workflows_dir.glob('*.md'):
            _check_frontmatter(root, result, md, 'workflow',
                ['workflow', 'components', 'related_concepts'])

    # Rule 25: component docs
    components_dir = agentic_dir / 'design-docs' / 'components'
    if components_dir.is_dir():
        for md in components_dir.glob('*.md'):
            _check_frontmatter(root, result, md, 'component',
                ['component', 'type', 'related'])


def _check_frontmatter(root: Path, result: ValidationResult, path: Path,
                        doc_type: str, required_fields: list):
    """Parse YAML frontmatter and verify required fields are present."""
    try:
        content = path.read_text(encoding='utf-8')
    except (UnicodeDecodeError, OSError):
        return

    rel_path = path.relative_to(root)

    if not content.startswith('---'):
        result.add_error('frontmatter',
            f'{doc_type} file missing YAML frontmatter: {rel_path}')
        return

    parts = content.split('---', 2)
    if len(parts) < 3:
        result.add_error('frontmatter',
            f'{doc_type} file has malformed YAML frontmatter: {rel_path}')
        return

    try:
        fm = yaml.safe_load(parts[1])
    except yaml.YAMLError as e:
        result.add_error('frontmatter',
            f'{doc_type} file has invalid YAML in frontmatter: {rel_path}: {e}')
        return

    if not isinstance(fm, dict):
        result.add_error('frontmatter',
            f'{doc_type} file has empty or non-dict frontmatter: {rel_path}')
        return

    for f in required_fields:
        if f not in fm:
            result.add_error('frontmatter',
                f'{doc_type} file missing required field "{f}": {rel_path}')
