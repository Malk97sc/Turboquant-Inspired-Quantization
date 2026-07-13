# Phase 8: FAISS Evaluation

## Conclusion

Phase 8 evaluates FP32, FAISS Product Quantization (PQ), Optimized Product Quantization (OPQ), TurboQuant, and TurboQuant+ on the same clustered nearest-neighbor workload. FP32 exact search defines the reference neighborhoods.

### Retrieval, Latency, and Storage Summary

| Method | Recall@1 | Recall@10 | Recall@100 | Search ms/query | Compact MiB | Resident FAISS MiB | Compression vs FP32 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FP32 | 1.0000 | 1.0000 | 1.0000 | 0.9725 | 9.766 | 9.766 | 1.00x |
| PQ | 0.1250 | 0.1353 | 0.6693 | 0.2760 | 0.430 | 0.430 | 22.70x |
| OPQ | 0.1625 | 0.1447 | 0.6741 | 0.2067 | 0.493 | 0.493 | 19.82x |
| TurboQuant | 1.0000 | 0.4507 | 0.8118 | 0.7894 | 1.221 | 9.766 | 8.00x |
| TurboQuant+ | 1.0000 | 0.4507 | 0.8118 | 0.8066 | 1.221 | 9.766 | 8.00x |

TurboQuant retains its physically packed scalar codes as the compact source representation. The current FAISS adapter decodes those codes into an `IndexFlatIP`, so its resident search index is larger than its stored representation. This makes the distinction between storage compression and serving memory explicit. Serialized FAISS index size provides a stable proxy for the resident footprint.

At 4 bits, TurboQuant reaches Recall@10 = 0.4507 with 8.00x compact compression. TurboQuant+ reaches 0.4507. The two rankings are expected to match because the current norm correction is one global positive scale and therefore does not change inner-product ordering.

*Generated on 2026-07-13T10:20:51.070183. Reproducible via `uv run --group benchmarks experiments/10_faiss_evaluation.py`.*
