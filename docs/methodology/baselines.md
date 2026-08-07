# Baselines

## Quantizer Baselines

| Baselines | Description |
|-----------|-------------|
| Uniform (fixed-range) | Fixed $[-4\sigma, 4\sigma]$ range with evenly spaced levels |
| Uniform (optimized-range) | Range chosen analytically to minimize MSE under Gaussian assumption |
| Gaussian Lloyd-Max | Lloyd-Max quantizer fitted to $\mathcal{N}(0, 1/d)$ |
| Spherical-density | Quantizer derived from the spherical-coordinate density (TurboQuant paper) |

The optimized uniform baseline is a methodological strengthening: it provides a
stronger comparison point at low bitrates where a narrow range avoids wasting
levels on distribution tails.

## Retrieval Baselines

| Baseline | Description |
|----------|-------------|
| PQ (Product Quantization) | FAISS implementation, data-dependent, trained per dataset |
| OPQ (Optimized Product Quantization) | FAISS implementation, data-dependent with rotation optimization |
| TurboQuant | Data-oblivious, no per-dataset training required |

PQ and OPQ are **reference baselines**, not the central focus of the project. They
represent established data-dependent methods against which the data-oblivious
TurboQuant approach is compared.

## Rate Matching

All retrieval comparisons use exactly matched nominal bit budgets:

| TurboQuant bits/coord | Dimensions | Bits/vector | PQ/OPQ config |
|----------------------|------------|-------------|---------------|
| 1 | 128 | 128 | M=16, 8-bit subcodes |
| 2 | 128 | 256 | M=32, 8-bit subcodes |
| 4 | 128 | 512 | M=64, 8-bit subcodes |
