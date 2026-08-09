# Compact Retrieval

## Asymmetric Inner-Product Search

After quantization, each database vector is represented by $d$ integer codes (one per
coordinate). Retrieval uses **asymmetric** distance computation:

- **Database side:** Pre-computed reconstruction levels for each code value.
- **Query side:** The original (unquantized) query vector.

For inner-product retrieval on normalized vectors:

$$\text{score}(q, \hat{v}) = q^T \hat{v} = q^T (R^T \cdot \text{decode}(\text{codes}))$$

By pre-multiplying the query by the rotation matrix, the search reduces to:

$$\text{score}(q, \hat{v}) = (Rq)^T \cdot \text{decode}(\text{codes})$$

The decode operation is a simple table lookup: each integer code maps to its
corresponding reconstruction level. No FP32 database needs to be materialized.

## Storage

Packed codes use $b$ bits per coordinate, so a $d$-dimensional vector at $b$ bits/coord
requires $d \times b / 8$ bytes. For example:

- 128 dimensions, 4 bits/coord: $128 \times 4 / 8 = 64$ bytes
- FP32 baseline: $128 \times 4 = 512$ bytes
- **Compression ratio: 8x**

## Performance Characteristics

The current compact-code search is a PyTorch reference implementation. It is
correctness-oriented rather than performance-optimized. It is 4--8x slower than
FAISS-native PQ/OPQ scans after optimization.

A native-kernel implementation would be required for competitive production throughput.

## Experimental Validation

See [Phase 8 - Retrieval Evaluation](../experiments/phase-08-retrieval.md) for the
rate-matched benchmark results.
