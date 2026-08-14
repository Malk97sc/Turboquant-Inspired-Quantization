# Reproducibility

## Environment

- Python 3.13+
- Dependencies managed via `uv` with `uv.lock`
- PyTorch (CPU), NumPy, SciPy, Matplotlib
- Optional: FAISS for retrieval benchmarks

## Quick Setup

```bash
git clone https://github.com/Malk97sc/turboquant-inspired-quantization.git
cd turboquant-inspired-quantization
uv sync --frozen --group dev
```

For benchmarks:

```bash
uv sync --frozen --group dev --group benchmarks
```

## Running Experiments

All experiments can be run with default parameters:

```bash
uv run experiments/01_rotation_analysis.py
uv run experiments/02_bitwidth_study.py
# ... through experiment 11
```

Each runner accepts `--output-dir` for custom output paths. Use `--help` for
available parameters.

See [Running Experiments](../reproduction/experiments.md) for the complete guide.

## Result Provenance

- Results include timestamps, git revision, and environment metadata.
- External datasets are checksummed with SHA-256.
- Seeds are documented and fixed.
- Published documentation refers only to the current authoritative result
  directories under `results/turboquant_inspired/`.

## Quality Assurance

```bash
uv run ruff check .        # Linting
uv run ruff format --check . # Formatting
uv run mypy                # Type checking
uv run pytest
```

CI runs the same checks on every push and pull request.
