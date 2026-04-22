# Contributing to RAMbo

Thank you for your interest in contributing! Here's how to get started.

## Development Setup

1. Fork and clone the repository.
2. Create a virtual environment and install in editable mode:

```bash
python -m venv venv
venv\Scripts\activate
pip install -e ".[dev]"
```

3. Run the app locally:

```bash
rambo --verbose
```

## Code Standards

- **Formatter / linter:** [Ruff](https://docs.astral.sh/ruff/) — run `ruff check .` and `ruff format .`
- **Type checking:** [mypy](https://mypy-lang.org/) — run `mypy rambo/`
- **Tests:** [pytest](https://docs.pytest.org/) — run `pytest`
- Keep all lines under 100 characters.
- Use type hints on all public functions.

## Pull Request Process

1. Create a feature branch from `main`.
2. Make your changes with clear, atomic commits.
3. Ensure `ruff check .`, `mypy rambo/`, and `pytest` all pass.
4. Open a PR with a clear description of the change and any screenshots if UI-related.

## Reporting Issues

Open an issue on GitHub with:

- Your OS version and Python version.
- Steps to reproduce the problem.
- Expected vs. actual behaviour.
- Any relevant logs (`rambo --verbose`).
