# Contributing

## Development setup

Make sure `cmake`, a C++17 compiler, and `uv` are installed, plus Tesseract language data (`tesseract-ocr-eng` on Debian/Ubuntu, `tesseract-langpack-eng` on Fedora, or `brew install tesseract` on macOS).

```bash
git submodule update --init --recursive
uv sync --group dev
```

## Running checks

```bash
uv run ruff check .
uv run mypy src tests
uv run pytest -m "not slow"
```

## Building distributions

```bash
uv build --sdist
uv build --wheel
```

## Releases

Releases are automated via `python-semantic-release` in `.github/workflows/cd.yaml` whenever CI succeeds on `master`. Use [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `chore:`, etc.) in commit messages.
