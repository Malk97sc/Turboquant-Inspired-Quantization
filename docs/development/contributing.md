# Contributing

## Development Setup

```bash
git clone https://github.com/Malk97sc/turboquant-inspired-quantization.git
cd turboquant-inspired-quantization
uv sync --frozen --group dev
```

## Quality Standards

All contributions must pass:

```bash
uv run ruff check .         # Linting
uv run ruff format --check . # Formatting (line length: 100)
uv run mypy                 # Strict type checking (Python 3.13)
uv run pytest
```

## Code Style

- Python 3.13 with `from __future__ import annotations`
- Strict mypy mode for all source, experiment, and test files
- 100-character line limit
- No emojis in code or comments
- Concise docstrings (1--2 lines preferred)

## Test Structure

`tests/` contains:

- `test_core_algorithms.py` -- Quantizer, rotation, codec correctness
- `test_bit_packing.py` -- Pack/unpack round-trips
- `test_datasets_and_statistics.py` -- Data loading, sampling, statistics
- `test_io.py` -- Result serialization
- `test_cli.py` -- Argument parsing
- `test_faiss_evaluation.py` -- Retrieval benchmark (requires FAISS)

## Project Structure

See [Architecture Overview](../architecture/overview.md) for the package layout.
