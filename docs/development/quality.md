# Quality Assurance

## Automated Checks

| Tool | Command | Scope |
|------|---------|-------|
| ruff (lint) | `uv run ruff check .` | All Python files |
| ruff (format) | `uv run ruff format --check .` | All Python files |
| mypy | `uv run mypy` | src/, tests/, experiments/ |
| pytest | `uv run pytest` | Run the installed test suite |

These checks run in CI on every push and pull request.

## Test Coverage

The installed suite covers:

- Quantizer encode/decode round-trips and boundary conditions
- Rotation orthogonality and norm preservation
- Codec pipeline correctness (encode, decode, reconstruction quality)
- Compact search correctness (inner product vs FP32 exact)
- Bit packing/unpacking round-trips
- Dataset loading (npy, fvecs, sampling)
- Statistics computation (distribution stats, confidence intervals)
- CLI argument parsing and validation
- FAISS index construction and search (when benchmarks group installed)

## Scientific Integrity

- No hardcoded empirical conclusions in experiment scripts.
- All numerical claims in auto-generated conclusions are derived from
  computed statistics.
- Multi-seed uncertainty quantification (mean, std, std error, 95% CI).
- Reproducible: fixed seeds, deterministic random number generation.
- Negative results preserved and honestly reported.
- Public-facing documentation points to current authoritative result artifacts only.
