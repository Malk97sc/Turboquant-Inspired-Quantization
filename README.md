# TurboQuant

A research-oriented PyTorch implementation of **TurboQuant: Online Vector Quantization with Near-Optimal Distortion Rate**.

The goal of this repository is not only to reproduce the algorithm presented in the paper, but also to understand and evaluate each component independently through controlled experiments.

The project contains two implementations:

* turboquant_minimal:  a minimal educational implementation focused on the core ideas.
* turboquant_paper:  a faithful implementation of the paper, including TQ+ calibration and norm correction.

## Motivation

Modern vector databases and Retrieval-Augmented Generation (RAG) systems rely heavily on high-dimensional embeddings.

While floating-point embeddings provide excellent retrieval quality, they are expensive to store and search at scale.

For example:

| Embedding Dimension | FP32 Storage |
| ------------------- | ------------ |
| 768                 | 3 KB         |
| 1536                | 6 KB         |
| 3072                | 12 KB        |

At tens or hundreds of millions of vectors, memory consumption quickly becomes a limiting factor.

Traditional approaches such as Product Quantization (PQ) require:

* A training phase
* Learned codebooks
* Rebuilding when distributions change
* Additional operational complexity

TurboQuant proposes a radically different approach:

1. Normalize vectors.
2. Apply a random orthogonal rotation.
3. Exploit the resulting coordinate distribution.
4. Apply theoretically-derived scalar quantization.
5. Search directly in the compressed representation.

No training phase is required.

## Project Goals

### Educational

Provide a clean implementation that makes the paper understandable.

### Research

Evaluate:

* Quantization distortion
* Cosine similarity preservation
* Recall degradation
* Compression ratio
* Search speed

### Reproducibility

Measure the contribution of each individual component:

* Random rotation
* Scalar quantization
* Lloyd-Max quantization
* TQ+ calibration
* Length renormalization

## Repository Structure

```text
turboquant/
│
├── src/
│   ├── turboquant_minimal/
│   │   ├── rotation.py
│   │   ├── quantizer.py
│   │   ├── codec.py
│   │   └── index.py
│   │
│   ├── turboquant_paper/
│   │   ├── beta_distribution.py
│   │   ├── calibration.py
│   │   ├── codec.py
│   │   ├── faiss_index.py
│   │   ├── index.py
│   │   ├── lloyd_max.py
│   │   ├── quantizer.py
│   │   ├── renorm.py
│   │   └── rotation.py
│   │
│   └── common/
│       ├── bit_packing.py
│       ├── datasets.py
│       ├── distances.py
│       ├── faiss_evaluation.py
│       ├── io.py
│       ├── metrics.py
│       ├── statistics.py
│       └── utils.py
│
├── experiments/
├── benchmarks/
├── tests/
├── docs/
└── data/
```

# Implementations

## 1. Minimal Implementation

The minimal implementation focuses on the core intuition behind TurboQuant.

Pipeline:

```text
Embedding
    ↓
Normalize
    ↓
Random Rotation
    ↓
Uniform Quantization
    ↓
Decode
```

Features:

* Random orthogonal rotations
* Uniform scalar quantization
* Reconstruction
* Distortion analysis

Excluded:

* Lloyd-Max optimization
* Beta distribution modeling
* TQ+ calibration
* Norm correction

This implementation is intended for learning and experimentation.

## 2. Paper Implementation

The second implementation aims to reproduce the methodology described in the paper.

Pipeline:

```text
Embedding
    ↓
Normalize
    ↓
Random Rotation
    ↓
TQ+ Calibration
    ↓
Lloyd-Max Quantization
    ↓
Bit Packing
    ↓
Length Renormalization
    ↓
Compressed Search
```

Features:

* Beta-distribution analysis
* Lloyd-Max scalar quantization
* TQ+ calibration
* Norm correction
* Compressed vector search

## Configure Repository

Install `uv` from the official documentation [uv](https://uv.run/docs/install)

Then synchronize the local configuration with:

```bash
uv sync --frozen
```

## Docker

Docker Engine with Compose v2 can provide an isolated Python 3.13 environment for development,
tests, experiments, and FAISS benchmarks. All images install dependencies from `uv.lock`, which
resolves the official CPU build of PyTorch for the current CPU-based evaluation workflow.

Build the images:

```bash
docker compose build
```

Run the test suite in its immutable image:

```bash
docker compose run --rm tests
```

Open a development shell with the source tree mounted from the host:

```bash
docker compose run --rm shell
```

Run the default experiment or select a different experiment by overriding the command:

```bash
docker compose run --rm experiment
docker compose run --rm experiment python experiments/09_turboquant_reproduction.py
```

Run the FAISS evaluation with the benchmark dependencies:

```bash
docker compose run --rm benchmark
```

The experiment and benchmark services mount `data/` and `results/`, so generated artifacts remain
available on the host. The production library image can be built independently with:

```bash
docker build --target runtime -t turboquant:runtime .
```

## Experiments

The repository includes reproducible experiments organized by roadmap phase.

### Phase 1. Minimal TurboQuant

Verify the rotation-based baseline and the end-to-end reconstruction pipeline.

```bash
uv run experiments/01_rotation_analysis.py
```

[Conclusion](results/turboquant_minimal/phase_01_rotation_analysis/conclusion.md)

### Phase 2. Rate-Distortion Analysis

Measure how reconstruction quality, distortion, and utilization change with bitwidth.

```bash
uv run experiments/02_bitwidth_study.py
```

[Conclusion](results/turboquant_minimal/phase_02_bitwidth_study/conclusion.md)

### Phase 3. Dimension Scaling

Study how the observed rate-distortion behavior changes with vector dimension.

Status: completed.

```bash
uv run experiments/03_dimension_scaling.py
```

[Conclusion](results/turboquant_minimal/phase_03_dimension_scaling/conclusion.md)

### Phase 4. Quantizer Research

Compare uniform quantization with Lloyd-Max quantization.

Status: completed.

```bash
uv run experiments/04_quantizer_comparison.py
```

[Conclusion](results/turboquant_minimal/phase_04_quantizer_comparison/conclusion.md)

### Phase 5. Theory Validation

Validate the Gaussianity and ablation assumptions behind the TurboQuant pipeline.

Status: completed.

```bash
uv run experiments/05_gaussianity_analysis.py
uv run experiments/06_rotation_ablation.py
uv run experiments/07_codebook_utilization.py
```

[Conclusion Gaussianity](results/turboquant_minimal/phase_05_gaussianity_analysis/conclusion.md)
[Conclusion Rotation Ablation](results/turboquant_minimal/phase_05_rotation_ablation/conclusion.md)
[Conclusion Codebook Utilization](results/turboquant_minimal/phase_05_codebook_utilization/conclusion.md)

### Phase 6. Physical Compression

Move from logical quantization to bit-packed storage.

Status: completed.

```bash
uv run experiments/08_bit_packing.py
```

[Conclusion Bit Packing](results/turboquant_minimal/phase_06_bit_packing/conclusion.md)

### Phase 7. TurboQuant Reproduction

Reproduce the full TurboQuant pipeline from the paper.

Status: completed.

```bash
uv run experiments/09_turboquant_reproduction.py
```

[Conclusion TurboQuant Reproduction](results/turboquant_minimal/phase_07_turboquant_reproduction/conclusion.md)

### Phase 8. FAISS Evaluation

Measure retrieval quality and speed on a FAISS-backed ANN workflow.

Status: completed.

```bash
uv run --group benchmarks experiments/10_faiss_evaluation.py
```

[Conclusion FAISS Evaluation](results/turboquant_minimal/phase_08_faiss_evaluation/conclusion.md)

### Phase 9. Paper Reproduction

Recreate the main experimental claims from the TurboQuant paper under controlled conditions.

```bash
uv run experiments/11_paper_reproduction.py
```

## References

* TurboQuant: Online Vector Quantization with Near-Optimal Distortion Rate (ICLR 2026) [Arxiv](https://arxiv.org/abs/2504.19874)
* RaBitQ: Quantizing High-Dimensional Vectors with a Theoretical Error Bound for Approximate Nearest Neighbor Search [Arxiv](https://arxiv.org/abs/2405.12497)
* FAISS: Fast Similarity Search and Clustering of Dense Vectors [Github](https://github.com/facebookresearch/faiss)
* Factorización de Matrices con Python [Blog](https://relopezbriega.github.io/blog/2016/09/13/factorizacion-de-matrices-con-python/)
