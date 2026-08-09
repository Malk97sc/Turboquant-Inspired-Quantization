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

## Retrieval Intuition

![Conceptual sketch of query-to-key similarity aggregation](../assets/figures/concept-query-key-similarity.png)

![Conceptual sketch of a key-value cache layout](../assets/figures/concept-kv-cache.png)

These two diagrams are general memory-lookup intuitions, not repository result
figures and not claims that the project implements transformer KV-cache
compression. They are useful because compact retrieval in this repository also
depends on precomputed stored representations, query-time similarity evaluation,
and lookup-friendly memory layouts.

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

## Quality-Storage Tradeoff

![Phase 8 quality-storage tradeoff at 1M scale](../assets/figures/phase-08-1m-quality-storage-tradeoff.png)

The x-axis is resident index size and the y-axis is Recall@10. This archived
1M-scale result shows the systems tradeoff that matters in practice: at matched
resident footprint, the current TurboQuant reference implementation trails PQ
and OPQ on recall at 256 and 512 bits/vector.

## Experimental Validation

See [Phase 8 - Retrieval Evaluation](../experiments/phase-08-retrieval.md) for the
rate-matched benchmark results.
