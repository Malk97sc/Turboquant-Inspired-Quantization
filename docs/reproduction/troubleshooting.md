# Troubleshooting

## Common Issues

### FAISS not found

```bash
uv sync --frozen --group dev --group benchmarks
```

FAISS is an optional dependency. Only experiments 10 and 11 require it.

### SIFT data not found

This repository does not distribute SIFT data. Download `sift_base.fvecs` and
`sift_query.fvecs` separately and place them in `data/`. See `data/README.md`
for supported formats.

### Import errors

Ensure the virtual environment is active or use `uv run`:

```bash
uv run pytest
uv run experiments/01_rotation_analysis.py
```

### Test failures

```bash
uv run pytest -x -v
```

The `-x` flag stops at the first failure. `-v` shows detailed output.

### Type checking

```bash
uv run mypy
```

Project uses strict mypy mode. All source, experiment, and test files are checked.

### Linting

```bash
uv run ruff check .
uv run ruff format --check .
```

### Results differ from published numbers

Results may vary slightly with different random seeds unless the exact documented
seeds are used. The published authoritative results use fixed seeds documented
in each experiment's default parameters.
