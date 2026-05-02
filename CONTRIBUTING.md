# Contributing

Thanks for improving AI Code Reviewer.

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m unittest discover -s tests
```

## Review philosophy

The reviewer should prioritize issues that can break production, expose data, hide failures, or leave meaningful behavior untested. Keep findings specific and actionable.

## Adding rules

Add deterministic checks in `src/aicodereviewer/rules.py` and cover them with focused tests. Prefer low false-positive rates over broad matching.

