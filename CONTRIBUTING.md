# Contributing

Use Python 3.13 and synchronize the frozen development environment with `uv sync --frozen --group
dev --group benchmarks`.

Before submitting a change, run:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

Do not edit generated JSON or figures to change a result. Add a new experiment run, preserve its
parameters and seeds, and document dataset provenance. Retrieval comparisons must be rate-matched
unless prominently labeled exploratory. Never add benchmark numbers that were not produced by a
checked-in, reproducible protocol.
