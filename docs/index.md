# TurboQuant-Inspired Quantization

This project is a reproducible empirical study of rotation-assisted scalar
quantization inspired by TurboQuant. It focuses on component analysis,
distortion, ablation, physical compression, and matched-rate retrieval.

## Implemented and absent

Implemented: Haar rotation, Beta-density and Lloyd-Max scalar quantization,
reconstruction, packed codes, a stage-1 retrieval path, and Norm-Calibrated
TurboQuant, a repository-defined global-scaling extension.

Absent: the paper's 1-bit QJL residual stage, unbiased inner-product estimator,
and complete paper inner-product pipeline. Retrieval results therefore evaluate
a **stage-1-only, TurboQuant-inspired codec**, not a full reproduction.

## Reproduce the real retrieval benchmark

```bash
git clone git@github.com:Malk97sc/Turboquant-Inspired-Quantization.git
cd turboquant-inspired-quantization
```

And after clone the repo:

```bash
uv sync --frozen --group dev --group benchmarks --group docs

uv run scripts/fetch_sift1m.py
uv run scripts/fetch_sift1m.py --verify-only

uv run --group benchmarks experiments/10_faiss_evaluation.py --threads 8 \
  --query-batch-size 256 \
  --run-name phase08_sift_1m_reproduction

uv run scripts/validate_phase08_results.py \
  results/turboquant_inspired/phase_08_faiss_rate_matched/phase08_sift_1m_reproduction
```

Phase 8 uses normalized SIFT1M cosine/IP, not canonical SIFT1M L2. PQ/OPQ
training scales with `M * 2**bits * 39`; the default largest configuration
uses 638,976 vectors. A missing real dataset fails clearly; synthetic retrieval
requires the explicit `--dataset synthetic` flag.

## Navigate

- [Research objective](research/objective.md)
- [Scope and fidelity boundary](research/scope.md)
- [Experimental design](methodology/experimental-design.md)
- [Phase 8 protocol](experiments/phase-08-retrieval.md)
- [Results](results/overview.md)
- [Reproduction guide](reproduction/getting-started.md)
