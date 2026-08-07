# Metrics

## Reconstruction Metrics

| Metric | Definition | Range | Interpretation |
|--------|-----------|-------|----------------|
| MSE | $\frac{1}{d}\sum_i (x_i - \hat{x}_i)^2$ | $[0, \infty)$ | Lower is better |
| Cosine Similarity | $\frac{x^T\hat{x}}{\|x\|\|\hat{x}\|}$ | $[-1, 1]$ | Higher is better |
| Relative L2 Error | $\frac{\|x - \hat{x}\|_2}{\|x\|_2}$ | $[0, \infty)$ | Lower is better |

## Codebook Metrics

| Metric | Definition |
|--------|-----------|
| Unique Codes | Number of distinct code values used |
| Code Utilization | Unique codes / total available levels |
| Code Entropy | Shannon entropy of the code distribution |
| Effective Utilization | $2^{H}$ where $H$ is entropy (in bits) |

## Retrieval Metrics

| Metric | Definition |
|--------|-----------|
| Recall@K | Fraction of true top-K neighbors found in retrieved top-K |
| Latency | End-to-end wall time per query (ms) |
| Throughput | Queries per second |
| Memory | Resident index size (bytes) |

## Statistical Reporting

All metrics are reported with:

- Mean over independent seeds
- Sample standard deviation
- Standard error of the mean
- 95% Student-t confidence intervals

For retrieval benchmarks, training, construction, and search times are reported
separately.
