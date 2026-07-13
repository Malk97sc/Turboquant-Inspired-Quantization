# Phase 8: FAISS Evaluation

## Introduction

Phase 8 moves the evaluation from vector reconstruction to nearest-neighbor
retrieval. The experiment compares exact FP32 search, native FAISS Product
Quantization (PQ), Optimized Product Quantization (OPQ), TurboQuant, and
TurboQuant+ on a common inner-product workload.

The reusable implementation is split into FAISS index and measurement
utilities in `common.faiss_evaluation` and a TurboQuant-specific adapter in
`turboquant_paper.faiss_index`. The adapter physically packs TurboQuant codes
and materializes a decoded FP32 `IndexFlatIP` for serving.

## Experimental Setup

### Parameters

- Dimension: 128
- Database vectors: 20,000
- PQ/OPQ training vectors: 12,000
- Queries: 400
- TurboQuant+ calibration vectors: 2,048
- Synthetic clusters: 128
- PQ/OPQ configuration: 16 subquantizers at 8 bits
- TurboQuant configuration: 4 bits per coordinate
- Search repetitions: 5
- FAISS threads: 1
- Random seed: 42

### Dataset

The benchmark uses normalized clustered vectors generated locally. Database
vectors are sampled around random unit-norm cluster centers, and each query is
a perturbed database vector. This creates non-trivial local neighborhoods while
keeping the experiment deterministic and independent of external downloads.

### Protocol

1. Build an exact FP32 `IndexFlatIP` and use its top-100 results as ground
   truth.
2. Train and populate native FAISS PQ and OPQ indices.
3. Encode the database with the 4-bit TurboQuant codec and physically pack the
   scalar codes.
4. Decode TurboQuant and TurboQuant+ into FAISS `IndexFlatIP` serving views.
5. Measure Recall@1, Recall@10, Recall@100, batched query latency, build
   latency, compact storage, and serialized FAISS index size as a stable proxy
   for the resident footprint.

## Results

| Method | Recall@1 | Recall@10 | Recall@100 | Search ms/query | Compact MiB | Resident FAISS MiB | Compression vs FP32 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FP32 | 1.0000 | 1.0000 | 1.0000 | 0.9725 | 9.766 | 9.766 | 1.00x |
| PQ | 0.1250 | 0.1353 | 0.6693 | 0.2760 | 0.430 | 0.430 | 22.70x |
| OPQ | 0.1625 | 0.1447 | 0.6741 | 0.2067 | 0.493 | 0.493 | 19.82x |
| TurboQuant | 1.0000 | 0.4507 | 0.8118 | 0.7894 | 1.221 | 9.766 | 8.00x |
| TurboQuant+ | 1.0000 | 0.4507 | 0.8118 | 0.8066 | 1.221 | 9.766 | 8.00x |

TurboQuant encoded the full database in 43.61 ms and decoded it in 24.57 ms.
TurboQuant+ used a fitted global scale of 0.9985. PQ and OPQ required 7.55 s
and 47.01 s to train and build, respectively, while the TurboQuant serving view
was built in about 71 ms without data-dependent quantizer training.

## Key Observations

- TurboQuant preserves the selected nearest neighbor for every query and
  retains substantially more of the top-10 and top-100 neighborhoods than the
  tested PQ and OPQ configurations.
- PQ and OPQ provide the smallest resident indices and the lowest query
  latency, but their more aggressive compression produces lower recall.
- The 4-bit TurboQuant representation occupies 1.221 MiB, an 8.00x reduction
  from FP32 storage.
- The current TurboQuant FAISS adapter uses a decoded flat serving index. Its
  compact stored representation is 1.221 MiB, but its resident FAISS index is
  9.766 MiB. Direct search over packed TurboQuant codes remains an optimization
  opportunity.
- TurboQuant and TurboQuant+ have identical recall because TurboQuant+ applies
  one positive global scale. That scale improves reconstruction norm alignment
  but cannot change inner-product ranking.

## Conclusion

Phase 8 confirms that TurboQuant's reconstruction quality translates into
useful nearest-neighbor preservation. It occupies a middle point in this
benchmark: higher recall than the more compact PQ and OPQ indices, with lower
stored size than FP32. The decoded FAISS serving view also exposes the main
remaining systems limitation: realizing the compact storage savings in
resident search memory requires a distance kernel that consumes packed
TurboQuant codes directly.
