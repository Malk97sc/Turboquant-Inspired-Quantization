# Troubleshooting

## SIFT1M is missing

```bash
uv run scripts/fetch_sift1m.py
uv run scripts/fetch_sift1m.py --verify-only
```

Phase 8 expects `data/sift/sift_base.fvecs` and `data/sift/sift_query.fvecs`.
It fails rather than silently selecting synthetic data. For a deliberate
synthetic run, add `--dataset synthetic`.

## FAISS is unavailable

```bash
uv sync --frozen --group dev --group benchmarks
```

## Quality checks fail

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run pytest -x -v
uv run mkdocs build --strict
```

## Results differ

Confirm the SIFT file checksums, `--run-name`, seeds, vector counts, rate
configuration, and environment metadata in the generated summary JSON. Search
latency is hardware and implementation dependent; it is not a portable method
comparison.
