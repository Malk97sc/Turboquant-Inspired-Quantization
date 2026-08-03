# API Reference

## `turboquant_minimal`

### `MinTurboQuant`

`MinTurboQuant(dim, n_bits, seed=None, show_stats=False, quantizer=None)` normalizes vectors along
their final dimension, applies a reproducible Haar-uniform orthogonal transform, and quantizes each
coordinate. `encode` accepts one vector or a batch; `decode` preserves the same shape.

### `MinTurboQuantIndex`

`add(vectors)` encodes a two-dimensional database. `search(queries, k=...)` returns exact top-k
asymmetric inner-product scores and row indices over the quantized database without materializing a
decoded database matrix. `reconstruct()` is available for validation.

### `UniformQuantizer`

`UniformQuantizer(bits, min_val, max_val)` supports one through eight bits, clips finite inputs to an
explicit interval, assigns values to the nearest evenly spaced reconstruction level, and rejects
invalid configuration or out-of-range decode codes.

## `turboquant_paper`

### `TurboQuantCodec`

Factory constructors `uniform`, `lloyd_max`, and `turboquant` build codecs using uniform,
Gaussian-fitted Lloyd–Max, or spherical-coordinate-density quantizers. `reconstruct` returns both
codes and the reconstructed tensor.

### `TurboQuantPlusCodec`

Applies one fitted positive global scale during decode. Such a common scale can improve norm or MSE
alignment but cannot change inner-product ranking.

### `LloydMaxQuantizer`

Supports Gaussian-grid and weighted-sample fitting. `fit_state` records convergence, iteration
count, centroids, boundaries, and the distortion trace.

### `TurboQuantPackedIndex`

Available from `turboquant_paper.faiss_index` when the benchmark dependency group is installed.
Stores packed codes, the shared rotation, and scalar reconstruction levels, and performs reference
asymmetric inner-product search without a decoded FP32 database.

## Shared utilities

`common.datasets` provides deterministic clustered workloads and `.npy`/`.fvecs` loading.
`common.bit_packing` validates and packs one-to-eight-bit codes. `common.statistics` reports sample
standard deviations, standard errors, and 95% confidence intervals. Public numerical functions
raise `ValueError` for invalid sizes, shapes, ranges, or empty samples.
