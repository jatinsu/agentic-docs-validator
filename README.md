# Validation

This folder is to validate the docs that are generated. It follows the rules that are outlined in <https://github.com/Prashanth684/agentic-docs-guide>

## Claude Code Skills Setup

To use the `/validate` slash command in Claude Code, copy the skills into your `.claude/skills/` directory:

```bash
cp -r skills/* ~/.claude/skills/
```

Then restart your Claude Code session. The following commands will be available:

| Command                            | Description                                                                                                            |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `/validate all <path>`             | Run all checks (structure + content + ADR + knowledge-graph) in parallel                                               |
| `/validate content <path>`         | Run 22 LLM semantic checks on documentation content                                                                    |
| `/validate adr <path>`             | Run 13 LLM semantic checks on ADRs                                                                                     |
| `/validate knowledge-graph <path>` | Run 14 LLM semantic checks on the knowledge graph                                                                      |
| `/validate structure <path>`       | Run deterministic coded checks (Python + shell scripts). Taken from <https://github.com/Prashanth684/agentic-docs-guide> |

Example:

```bash
/validate all /machine-config-operator/
```
