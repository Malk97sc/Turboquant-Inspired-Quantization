# TurboQuant

**From-scratch implementation and empirical study of rotation-assisted scalar vector quantization.**

TurboQuant is a vector quantization method that uses random orthogonal rotation plus
scalar quantization to compress high-dimensional embeddings with negligible training
cost. This project implements the TurboQuant pipeline from first principles and
experimentally investigates the assumptions, design choices, and operating conditions
that determine its behavior.

The project is **not** a claim of TurboQuant superiority or a full paper reproduction.
It is a systematic empirical study: implement, validate, ablate, benchmark, and explain.

---

## Research Objective

Build a from-scratch, reproducible implementation of TurboQuant and experimentally
investigate how rotation, scalar quantization, and calibration mechanisms affect
distortion, compression, and vector-search performance across different data
distributions, dimensionalities, and bitrates.

## Research Questions

**Primary:** How do TurboQuant's rotation, scalar quantization, and calibration
mechanisms affect distortion, compression, and vector-search performance?

**Secondary:** Under what conditions does the data-oblivious TurboQuant approach
provide advantages or disadvantages relative to established data-dependent baselines
(PQ, OPQ)?

---

## Project Status

| Area | Status |
|------|--------|
| Haar rotation + scalar quantization | Implemented |
| Uniform, Lloyd-Max, spherical-density quantizers | Implemented |
| Optimized-uniform baseline | Implemented |
| Global norm calibration | Implemented |
| Bit packing for compact storage | Implemented |
| Compact-code asymmetric inner-product search | Implemented |
| Rate-matched PQ/OPQ baselines (via FAISS) | Implemented |
| 11 controlled experiments | Complete |
| Multi-seed statistics with confidence intervals | Complete |
| Floor-assignment bug identified and corrected | Fixed |
| 99 tests, strict mypy, ruff | Passing |

---

## Quick Start

```bash
git clone https://github.com/Malk97sc/turboquant
cd turboquant
uv sync --frozen --group dev
uv run pytest
```

For retrieval benchmarks with FAISS:

```bash
uv sync --frozen --group dev --group benchmarks
uv run --group benchmarks experiments/10_faiss_evaluation.py
```

---

## Navigating the Documentation

- **[Research](research/objective.md)** -- objective, questions, scope, contributions
- **[Theory](theory/overview.md)** -- mathematical foundations
- **[Methodology](methodology/experimental-design.md)** -- experimental protocols
- **[Experiments](experiments/overview.md)** -- all 11 experiments with results
- **[Results](results/overview.md)** -- authoritative findings
- **[Reproduction Guide](reproduction/getting-started.md)** -- how to reproduce
- **[Architecture](architecture/overview.md)** -- implementation and API
- **[Development](development/contributing.md)** -- contributing and quality
- **[Future Work](future-work.md)** -- limitations and next steps
