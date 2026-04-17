# All Rules from the Agentic Docs Guide

## I. Directory Structure Rules

1. **Use `agentic/` directory** (not `docs/`) to avoid conflicts with existing documentation
2. **Required directories** (all must exist):
   - `agentic/design-docs/`
   - `agentic/design-docs/components/`
   - `agentic/domain/`
   - `agentic/domain/concepts/`
   - `agentic/domain/workflows/`
   - `agentic/exec-plans/`
   - `agentic/exec-plans/active/`
   - `agentic/exec-plans/completed/`
   - `agentic/product-specs/`
   - `agentic/decisions/`
   - `agentic/references/`
   - `agentic/generated/`
3. **Directory naming**: lowercase, hyphens for spaces

## II. Required Files

4. **Root-level required files**:
   - `AGENTS.md`
   - `ARCHITECTURE.md`
5. **Required index files**:
   - `agentic/design-docs/index.md`
   - `agentic/domain/index.md`
   - `agentic/product-specs/index.md`
   - `agentic/decisions/index.md`
   - `agentic/references/index.md`
6. **Required top-level agentic files** (mandatory for ALL repos):
   - `agentic/DESIGN.md`
   - `agentic/DEVELOPMENT.md`
   - `agentic/TESTING.md`
   - `agentic/RELIABILITY.md`
   - `agentic/SECURITY.md`
   - `agentic/QUALITY_SCORE.md`
7. **Other required files**:
   - `agentic/design-docs/core-beliefs.md`
   - `agentic/domain/glossary.md`
   - `agentic/exec-plans/template.md`
   - `agentic/exec-plans/tech-debt-tracker.md`
   - `agentic/decisions/adr-template.md`
8. **CI workflow file**: `.github/workflows/validate-agentic-docs.yml`

## III. File Content Rules

9. **AGENTS.md must be <= 150 lines** (target ~100 lines)
10. **AGENTS.md is a map, not a manual** -- no detailed explanations, only links to deeper docs
11. **AGENTS.md must contain**: repo description (1-2 sentences), quick navigation by intent, repo structure overview, component boundaries (ASCII diagram), core concepts table, key invariants, critical code locations, build/test commands
12. **AGENTS.md must NOT contain**: detailed explanations, long code examples, design rationale
13. **ARCHITECTURE.md must be tables/structured lists, minimal prose** -- no narrative overviews
14. **ARCHITECTURE.md must contain**: critical code locations table, package layering with enforced dependency rules, component entry points, data flow diagram
15. **All placeholders must be replaced** -- no `[REPO-NAME]`, `[Component1]`, `[Concept1]`, etc. in final docs
16. **No line numbers in code references** -- use file paths only (line numbers change frequently)
17. **All links must use relative paths** (e.g., `./agentic/domain/glossary.md`)
18. **All links must be valid** -- no broken references
19. **ASCII diagrams only** in markdown -- no external images in AGENTS.md

## IV. YAML Frontmatter Rules

20. **Exec-plans** (active/completed) must have YAML frontmatter: `status`, `owner`, `created`, `target`
21. **ADRs** must have YAML frontmatter: `id`, `title`, `date`, `status`, `deciders`
22. **Concept docs** must have YAML frontmatter: `concept`, `type`, `related`
23. **Product specs** must have frontmatter: `feature`, `status`, `owner`
24. **Workflow docs** must have frontmatter: `workflow`, `components`, `related_concepts`
25. **Component docs** must have frontmatter: `component`, `type`, `related`

## V. File Naming Rules

26. **Use lowercase** for all filenames
27. **Use hyphens for spaces**: e.g., `custom-resource.md` not `custom_resource.md`
28. **Be descriptive**: `auth-controller.md` not `controller.md`
29. **ADR naming**: `adr-NNNN-[title].md` (zero-padded number + descriptive title)
30. **Concept naming**: `agentic/domain/concepts/[concept-name].md`
31. **Workflow naming**: `agentic/domain/workflows/[workflow-name].md`
32. **Exec-plan naming**: `agentic/exec-plans/active/[feature-name].md`

## VI. Navigation & Progressive Disclosure Rules

33. **Any concept must be reachable from AGENTS.md in <= 3 hops**
34. **Bidirectional links** must exist between related documents
35. **No orphaned documents** -- all docs must be linked from an index or parent
36. **Progressive disclosure** -- start with high-level navigation, drill down to details
37. **Do NOT load all docs at once** -- progressive navigation prevents lost-in-the-middle problems

## VII. Content Minimalism Rules

38. **Don't duplicate content** -- define in one place, link from others
39. **Don't add narrative overviews** -- they increase token cost without improving task success
40. **Don't add prescriptive "always use X" instructions** -- document patterns with rationale instead
41. **Don't duplicate README.md or existing docs/** -- link to them with `See: [existing doc](path)`
42. **Don't add exhaustive examples** -- 1-2 canonical examples with file paths
43. **Don't add step-by-step tutorials** -- link to `docs/` or wiki
44. **Only add docs that provide**: structure, rationale (ADRs), navigation (file paths), or constraints

## VIII. Initial Content Rules (for new implementations)

45. **At least 2-3 ADRs** must be created (documenting EXISTING decisions, not just template)
46. **At least 1 active exec-plan** must be created
47. **At least 5 concept docs** for core domain concepts
48. **Glossary must be alphabetical**
49. **All concepts linked from glossary**
50. **Do NOT leave directories with only templates** -- create actual initial content

## IX. Quality & Metrics Rules

51. **Quality score must be > 80%** (Good rating minimum)
52. **Context budget per workflow**: <= 700 lines (default limit)
53. **Max navigation depth**: 3 hops from AGENTS.md
54. **Link validity**: 100% (no broken links)
55. **Doc coverage**: > 80% of components/concepts documented
56. **Freshness**: docs updated within 90 days
57. **No stale TODOs**: > 30 days without update triggers warnings; > 5 stale TODOs = CI failure
58. **Metrics dashboard must be generated** (not estimated) -- Phase 7 is mandatory

## X. CI Validation Rules

59. **CI must validate on every PR** touching `agentic/**` or `*.md`
60. **CI checks**: AGENTS.md length, directory structure, index files, required top-level files, link validity, exec-plan/ADR frontmatter, stale TODOs
61. **Validation script** (`VALIDATION_SCRIPT.sh`) must exit with code 0

## XI. OpenShift-Specific Rules (when applicable)

62. **Required OpenShift reference files** (if OpenShift repo):
    - `agentic/references/enhancement-index.md`
    - `agentic/references/openshift-apis.yaml`
    - `agentic/references/openshift-ecosystem.md`
    - `agentic/references/openshift-operator-patterns-llms.txt`
    - `agentic/references/openshift-docs-standards.md`
63. **Enhancement references** in ADR frontmatter (`enhancement-refs:`)
64. **OpenShift markers in glossary**: `🔴` (OpenShift-specific), `⚫` (Kubernetes core), `🟡` (Extended)

## XII. Scoring Formula

65. **Overall Score** = Average of 4 metrics:
    - **Navigation Depth**: 100 if all <= 3 hops + 0 unreachable; 50 otherwise
    - **Context Budget**: 100 if all workflows <= limit; 75 if 1+ over
    - **Structure Compliance**: 100 if all files present + AGENTS.md <= 150 lines; 0 otherwise
    - **Documentation Coverage**: 100 if >= 3 ADRs + >= 3 concepts + >= 1 exec-plan; lower based on gaps

---

**Total: 65 distinct rules** across 12 categories covering directory structure, required files, content format, frontmatter, naming, navigation, content minimalism, initial content, quality metrics, CI validation, OpenShift-specific requirements, and scoring.
