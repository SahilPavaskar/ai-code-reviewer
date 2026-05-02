# AI Code Reviewer

AI Code Reviewer is a small, practical pull request reviewer for local repos and CI. It inspects a git diff, flags high-signal engineering and security risks with deterministic checks, and can ask an OpenAI-compatible model for deeper reasoning when `OPENAI_API_KEY` is configured.

It is built as a portfolio-ready project: no framework bloat, no required cloud account for basic use, and a GitHub Actions workflow you can drop into a repo.

## Features

- Reviews staged, unstaged, or branch-to-branch git diffs.
- Detects risky patterns such as committed secrets, shell injection, unsafe deserialization, broad exception swallowing, and missing tests.
- Optionally calls an OpenAI-compatible Chat Completions endpoint for contextual review.
- Emits Markdown for PR comments, JSON for automation, or concise terminal output.
- Supports CI thresholds with `--fail-on high|medium|low|never`.

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
ai-reviewer --help
```

Review unstaged changes:

```bash
ai-reviewer --mode unstaged
```

Review staged changes:

```bash
ai-reviewer --mode staged --format markdown
```

Review a branch diff:

```bash
ai-reviewer --base main --head HEAD --fail-on high
```

Review the included sample diff:

```bash
ai-reviewer --diff-file examples/insecure_sample.diff --format markdown
```

Enable model-backed review:

```bash
export OPENAI_API_KEY="..."
export AI_REVIEWER_MODEL="gpt-4o-mini"
ai-reviewer --mode staged --ai
```

## GitHub Actions

This repo includes `.github/workflows/ai-code-review.yml`. Copy it into another project and add an `OPENAI_API_KEY` repository secret to enable model-backed review. Without the secret, the workflow still runs the deterministic checks.

## Example Output

```markdown
## AI Code Review

Found 2 finding(s).

### High
- `app/auth.py:42` Possible hardcoded secret
  A line added in this diff looks like a credential. Move secrets to environment variables or a managed secret store.

### Medium
- `scripts/deploy.py:17` Shell command built with shell=True
  Prefer argument arrays with shell=False. If shell=True is necessary, validate or quote all user-controlled input.
```

## Design

The reviewer is intentionally split into simple layers:

- `gitdiff.py` collects diff text from git.
- `parser.py` turns unified diff text into changed files and added lines.
- `rules.py` produces deterministic findings.
- `ai.py` optionally asks a model for contextual review.
- `report.py` renders terminal, Markdown, or JSON output.

That keeps the project easy to audit, test, and extend.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
python -m aicodereviewer.cli --mode unstaged
```

## License

MIT
