# TurboQuant

**From scratch implementation and empirical study of rotation scalar vector quantization.**

TurboQuant is a vector quantization method that uses random orthogonal rotation plus
scalar quantization to compress high-dimensional embeddings with negligible training
cost. This project implements the TurboQuant pipeline from first principles and
experimentally investigates the assumptions, design choices, and operating conditions
that determine its behavior.

The project is **not** a claim of TurboQuant superiority or a full paper reproduction.
It is a systematic empirical study: implement, validate, ablate, benchmark, and explain.

![TurboQuant pipeline diagram](assets/diagrams/turboquant-pipeline.svg)

## Research Objective

Build a from scratch, reproducible implementation of TurboQuant and experimentally
investigate how rotation, scalar quantization, and calibration mechanisms affect
distortion, compression, and vector-search performance across different data
distributions, dimensionalities, and bitrates.

## Research Questions

**Primary:** How do TurboQuant's rotation, scalar quantization, and calibration
mechanisms affect distortion, compression, and vector-search performance?

**Secondary:** Under what conditions does the data-oblivious TurboQuant approach
provide advantages or disadvantages relative to established data-dependent baselines
(PQ, OPQ)?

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
| 99 tests, strict mypy, ruff | Passing |

---

## Representative Evidence

### Rotation matters when it changes the coordinate distribution

![Phase 5 rotation ablation rate-distortion comparison](assets/figures/phase-05-rotation-rate-distortion.png)

For the tested sparse source, random rotation converts a poorly matched
fixed-range scalar quantizer into a well-behaved rate-distortion pipeline.

### Most of the low-rate gain is quantizer choice, not TurboQuant-specific weighting

![Phase 4 quantizer rate-distortion comparison](assets/figures/phase-04-rate-distortion.png)

Optimized uniform and Lloyd-Max quantizers close most of the gap to the fixed
uniform baseline at 2 to 4 bits, while the Gaussian and learned Lloyd-Max
variants remain numerically close.

### Retrieval evidence remains benchmark-specific

![Phase 8 recall versus resident footprint at 1M scale](assets/figures/phase-08-1m-quality-storage-tradeoff.png)

These results are archived normalized-SIFT cosine/IP measurements, not
canonical SIFT1M L2 benchmarks, and they show PQ or OPQ ahead at the matched
256 and 512 bit operating points.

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
