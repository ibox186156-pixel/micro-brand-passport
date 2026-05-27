# Contributing

Thank you for helping improve Micro-Brand Passport.

## Development Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Quality Gates

Run these before opening a pull request:

```bash
ruff check .
mypy app
pytest
```

## Engineering Principles

- Keep business logic deterministic and testable.
- Do not commit API keys, generated secrets, or private market data.
- Prefer typed models over unstructured dictionaries.
- Add tests for scoring changes, API contracts, and provider behavior.
- Keep public responses concise, explainable, and safe for commercial users.
- Do not add copyrighted datasets, copied articles, proprietary reports, customer records, or private company materials.
- Do not add third-party images, fonts, or UI kits unless their licenses are documented and compatible with this repository.

## Pull Request Standard

Every pull request should include:

- A clear problem statement.
- A short explanation of the implementation.
- Test evidence.
- Any known limitations or follow-up work.
