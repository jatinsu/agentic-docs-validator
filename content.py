"""Content validation (Rules 9-19)."""

import re
from pathlib import Path

from result import ValidationResult

PLACEHOLDER_PATTERNS = [
    r'\[REPO-NAME\]',
    r'\[Component\d*\]',
    r'\[Concept\d*\]',
    r'\[YOUR[_-].*?\]',
    r'\[TODO.*?\]',
    r'\[INSERT.*?\]',
    r'\[PLACEHOLDER.*?\]',
]

AGENTS_SECTION_PATTERNS = {
    'repo description': r'(description|about|overview)',
    'navigation': r'(navigation|navigate|quick start|getting started)',
    'structure': r'(structure|layout|organization)',
    'component boundaries': r'(component|boundar|architecture)',
    'core concepts': r'(concept|domain|glossary)',
    'key invariants': r'(invariant|constraint|rule)',
    'critical code locations': r'(code location|critical.*(file|path|code)|key.*(file|path))',
    'build/test commands': r'(build|test|command|run)',
}

CODE_EXTENSIONS = (
    'py', 'go', 'js', 'ts', 'tsx', 'jsx', 'java', 'rs', 'rb',
    'c', 'cpp', 'h', 'hpp', 'sh', 'yaml', 'yml', 'json', 'toml',
)


def validate_content(root: Path, result: ValidationResult):
    """Validate file content rules."""
    agents_path = root / 'AGENTS.md'
    arch_path = root / 'ARCHITECTURE.md'

    if agents_path.is_file():
        _validate_agents_md(result, agents_path)
    if arch_path.is_file():
        _validate_architecture_md(result, arch_path)

    md_files = list((root / 'agentic').rglob('*.md')) if (root / 'agentic').is_dir() else []
    md_files.extend(root.glob('*.md'))
    for md_file in md_files:
        _validate_md_content(root, result, md_file)


def _validate_agents_md(result: ValidationResult, path: Path):
    """Validate AGENTS.md (Rules 9-12, 19).

    Note: line count check (<=150) is handled by scripts/validate-structure.sh.
    """
    content = path.read_text(encoding='utf-8')

    content_lower = content.lower()
    for section, pattern in AGENTS_SECTION_PATTERNS.items():
        if not re.search(pattern, content_lower):
            result.add_warning('content',
                f'AGENTS.md may be missing required section: {section}')

    if re.search(r'!\[.*?\]\(.*?\.(png|jpg|jpeg|gif|svg|webp)', content, re.IGNORECASE):
        result.add_error('content',
            'AGENTS.md must use ASCII diagrams only, no external images')


def _validate_architecture_md(result: ValidationResult, path: Path):
    """Validate ARCHITECTURE.md (Rules 13-14)."""
    content = path.read_text(encoding='utf-8')
    lines = content.splitlines()

    table_lines = sum(1 for l in lines if l.strip().startswith('|'))
    list_lines = sum(1 for l in lines if re.match(r'\s*[-*]|\s*\d+\.', l))
    heading_lines = sum(1 for l in lines if l.strip().startswith('#'))
    empty_lines = sum(1 for l in lines if not l.strip())

    structured = table_lines + list_lines + heading_lines + empty_lines
    total = len(lines)
    if total > 0:
        prose_ratio = (total - structured) / total
        if prose_ratio > 0.5:
            result.add_warning('content',
                f'ARCHITECTURE.md has high prose ratio ({prose_ratio:.0%}), '
                'should use tables/structured lists with minimal prose')

    content_lower = content.lower()
    if not re.search(r'(critical|key|important).*(code|file|path)', content_lower):
        result.add_warning('content',
            'ARCHITECTURE.md may be missing: critical code locations')
    if not re.search(r'(data.?flow|flow.?diagram)', content_lower):
        result.add_warning('content',
            'ARCHITECTURE.md may be missing: data flow diagram')


def _validate_md_content(root: Path, result: ValidationResult, path: Path):
    """Validate generic markdown content rules (Rules 15-18)."""
    try:
        content = path.read_text(encoding='utf-8')
    except (UnicodeDecodeError, OSError):
        return

    rel_path = path.relative_to(root)

    for pattern in PLACEHOLDER_PATTERNS:
        matches = re.findall(pattern, content, re.IGNORECASE)
        if matches:
            result.add_error('content',
                f'Unreplaced placeholder in {rel_path}: {matches[0]}')

    ext_group = '|'.join(CODE_EXTENSIONS)
    line_ref = re.findall(
        rf'[a-zA-Z0-9_/.+-]+\.(?:{ext_group})(?::\d+|#L\d+)', content)
    for ref in line_ref:
        result.add_warning('content',
            f'Possible line number in code reference in {rel_path}: {ref}')

    for match in re.finditer(r'\[.*?\]\((/[^)]+)\)', content):
        link = match.group(1)
        if link.startswith('//'):
            continue
        result.add_error('content',
            f'Absolute path in link in {rel_path}: {link} (use relative paths)')

    for match in re.finditer(r'\[.*?\]\(([^)]+)\)', content):
        link = match.group(1)
        if link.startswith(('http://', 'https://', '#', 'mailto:')):
            continue
        link_path = link.split('#')[0]
        if not link_path:
            continue
        resolved = (path.parent / link_path).resolve()
        if not resolved.exists():
            result.add_error('content',
                f'Broken link in {rel_path}: {link}')
