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
│   │   ├── rotation.py
│   │   ├── calibration.py
│   │   ├── lloyd_max.py
│   │   ├── quantizer.py
│   │   ├── renorm.py
│   │   ├── codec.py
│   │   └── index.py
│   │
│   └── common/
│       ├── datasets.py
│       ├── distances.py
│       ├── metrics.py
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

## Experiments

The repository includes reproducible experiments for evaluating each stage of the pipeline.

### Rotation Analysis

Verify whether random rotations produce the expected coordinate distributions.

Example: 

```bash
uv run experiments/01_rotation_analysis.py
```

Experiment

```bash
uv run experiments/01_rotation_analysis.py --dims 1536 --bits 4 --n 50
```

[Conclusion](results/turboquant_minimal/conclusion.md)

### Quantization Error

Compare distortion across bit-widths.

```bash
uv run experiments/02_quantization_error.py
```

### Recall Evaluation

Measure retrieval quality against exact search.

```bash
uv run experiments/03_recall_small.py
```

### Minimal vs Paper

Evaluate the contribution of each TurboQuant component.

```bash
uv run experiments/04_paper_vs_minimal.py
```

## References

* TurboQuant: Online Vector Quantization with Near-Optimal Distortion Rate (ICLR 2026) [Arxiv](https://arxiv.org/abs/2504.19874)
* RaBitQ: Quantizing High-Dimensional Vectors with a Theoretical Error Bound for Approximate Nearest Neighbor Search [Arxiv](https://arxiv.org/abs/2405.12497)
* FAISS: Fast Similarity Search and Clustering of Dense Vectors [Github](https://github.com/facebookresearch/faiss)
* Factorización de Matrices con Python [Blog](https://relopezbriega.github.io/blog/2016/09/13/factorizacion-de-matrices-con-python/)