# Datasets

## Synthetic Datasets

The project uses controlled synthetic datasets to isolate specific effects:

| Dataset | Description | Used In |
|---------|-------------|---------|
| Normalized Gaussian | Random unit-norm vectors from $\mathcal{N}(0, I_d)$ | Most experiments |
| Sparse | Vectors with controlled sparsity patterns | Ablation studies |
| Clustered | Multi-cluster synthetic vectors | Retrieval evaluation |

Synthetic datasets are generated deterministically with fixed seeds for
reproducibility.

## Real Datasets

The project supports loading real vector data for retrieval benchmarks:

| Format | Description |
|--------|-------------|
| `.npy` | NumPy array with shape $(n, d)$ |
| `.fvecs` | FAISS binary format (int32 dimension prefix + float32 vectors) |

**Important:** This repository does not commit or redistribute third-party
datasets. The documented `uv run scripts/fetch_sift1m.py` command downloads the
public source into the canonical `data/sift/` layout and validates it locally.

### SIFT Normalization

For the retrieval benchmark using SIFT vectors:

- Vectors are row-normalized to unit length.
- Retrieval uses inner product (equivalent to cosine similarity on unit vectors).
- These are **normalized-SIFT cosine/IP** results, NOT canonical SIFT1M L2 results.

See `data/README.md` for dataset loading documentation.
