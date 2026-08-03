# Phase 8 FAISS Evaluation -- Conclusion

> **Archived exploratory result:** this run is not rate matched. PQ/OPQ use 128 nominal code bits
> per vector while TurboQuant uses 512. It also uses one seed and five timing repetitions. The
> values below are preserved for provenance and must not be interpreted as evidence that one
> algorithm is superior. Run `experiments/10_faiss_evaluation.py` for the corrected multi-seed,
> rate-matched protocol; new outputs are written to a separate directory.

- **Dimension:** 128
- **Database vectors:** 20000
- **Training vectors:** 12000
- **Queries:** 400
- **Clusters:** 128
- **PQ/OPQ:** 16 subquantizers at 8 bits
- **TurboQuant:** 4 bits per coordinate
- **Timing:** 5 repetitions, 1 FAISS thread

## 1. Main Result

The retrieval benchmark exposes a three-way tradeoff among neighborhood quality, compact storage, and serving memory. TurboQuant preserves the exact top-1 neighbor for every query and retains more of the top-10 and top-100 neighborhoods than the tested PQ and OPQ configurations. PQ and OPQ are substantially smaller and faster at query time, but their more aggressive compression setting produces lower recall.

TurboQuant reaches Recall@1/10/100 of 1.0000/0.4507/0.8118 with an 8.00x compact-storage reduction from FP32. However, the current adapter decodes those codes into a flat FP32 index, so the compact representation does not yet reduce resident FAISS memory.

## 2. Retrieval, Latency, and Storage Summary

| Method | Recall@1 | Recall@10 | Recall@100 | Search ms/query | Compact MiB | Resident FAISS MiB | Compression vs FP32 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FP32 | 1.0000 | 1.0000 | 1.0000 | 0.9725 | 9.766 | 9.766 | 1.00x |
| PQ | 0.1250 | 0.1353 | 0.6693 | 0.2760 | 0.430 | 0.430 | 22.70x |
| OPQ | 0.1625 | 0.1447 | 0.6741 | 0.2067 | 0.493 | 0.493 | 19.82x |
| TurboQuant | 1.0000 | 0.4507 | 0.8118 | 0.7894 | 1.221 | 9.766 | 8.00x |
| TurboQuant+ | 1.0000 | 0.4507 | 0.8118 | 0.8066 | 1.221 | 9.766 | 8.00x |

### Build Cost

| Method | Build Time (ms) | Build Cost vs FP32 |
| --- | ---: | ---: |
| FP32 | 17.96 | 1.00x |
| PQ | 7546.87 | 420.23x |
| OPQ | 47007.15 | 2617.47x |
| TurboQuant | 70.67 | 3.94x |
| TurboQuant+ | 72.04 | 4.01x |

Build time includes training where required. PQ takes about 7.55 s and OPQ 47.01 s, compared with 70.67 ms for the TurboQuant adapter. This difference reflects the training-free quantizer construction, although the current TurboQuant build also materializes a decoded flat index.

## 3. Figure Analysis

### Retrieval recall

![Retrieval recall](figures/figure_01_recall.png)

PQ and OPQ preserve only 12.5% and 16.2% of exact top-1 neighbors, while TurboQuant preserves all selected anchors. At Recall@10, TurboQuant retains 45.1% of the exact neighborhood versus 13.5% for PQ and 14.5% for OPQ. At Recall@100 the gap narrows to 81.2% versus roughly 67%, showing that the more aggressive FAISS quantizers recover broad cluster membership better than fine local ordering.

### Search latency

![Search latency](figures/figure_02_search_latency.png)

PQ and OPQ search in 0.276 and 0.207 ms per query, corresponding to 3.52x and 4.70x the throughput of FP32 in this run. TurboQuant search remains close to flat FP32 because both use `IndexFlatIP` over float vectors. Its apparent latency advantage should not be attributed to packed-code search; no such kernel is used in this phase, and benchmark order or cache state may contribute to the difference.

### Compact storage and resident footprint

![Memory footprint](figures/figure_03_memory_footprint.png)

PQ and OPQ need only 0.430 and 0.493 MiB as serialized FAISS indices. TurboQuant's packed source codes occupy 1.221 MiB, but its decoded serving index occupies 9.766 MiB, the same payload scale as FP32. The phase therefore validates compact persistence, not resident-memory compression during search.

### Quality-storage tradeoff

![Quality-storage tradeoff](figures/figure_04_quality_storage_tradeoff.png)

TurboQuant occupies the middle of the measured frontier: considerably better Recall@10 than PQ/OPQ and considerably less compact storage than FP32. The comparison is intentionally operational rather than rate matched. PQ uses 16 eight-bit subcodes per vector, while TurboQuant uses four bits for every coordinate; the methods therefore spend different numbers of bits and should not be interpreted as a controlled proof of algorithmic superiority.

## 4. TurboQuant+ Ranking Invariance

TurboQuant and TurboQuant+ produce identical recall at every cutoff. The fitted scale changes the build representation but multiplies every database reconstruction by the same positive constant. Inner-product scores are scaled uniformly, so their ordering cannot change. The small latency difference between 0.789 and 0.807 ms is benchmark variation, not a retrieval-quality effect.

## 5. Limitations

- The workload is a deterministic synthetic clustered dataset, not a real embedding collection.
- Only one dimension, corpus size, seed, cluster geometry, and query-noise level are tested.
- PQ/OPQ and TurboQuant use different bit budgets, so the comparison is not a rate-matched Pareto sweep.
- TurboQuant is searched through a decoded `IndexFlatIP`; direct distance evaluation over packed codes is not implemented.
- Serialized index bytes are a stable footprint proxy but do not include all allocator and process overhead.
- Single-thread latency with five repetitions is useful for controlled comparison, not for production capacity planning.

## 6. Recommended Follow-up

1. Implement asymmetric distance computation or a native FAISS distance kernel over packed TurboQuant codes.
2. Compare PQ, OPQ, and TurboQuant at matched bytes per vector across several bit budgets.
3. Repeat the benchmark on real text and image embeddings with multiple corpus sizes and seeds.
4. Separate cold-cache, warm-cache, batch-size, and multithread throughput measurements.
5. Measure end-to-end index loading and serving memory rather than serialized payload alone.

## 7. Key Findings

1. TurboQuant preserves exact top-1 retrieval and more local neighborhood structure than the tested PQ/OPQ settings.
2. PQ and OPQ deliver the strongest compact and resident-memory savings and the lowest measured query latency.
3. TurboQuant achieves 8x compact persistence, but the decoded flat adapter does not realize that saving in resident search memory.
4. TurboQuant+ cannot alter ranking while it remains a single global positive scale.
5. A rate-matched benchmark and packed-code search kernel are required before making a definitive deployment comparison.

## 8. Conclusion

Phase 8 confirms that TurboQuant's reconstruction fidelity translates into meaningful nearest-neighbor preservation, but it also identifies the systems work still missing. The compact codes provide a real storage benefit; the current serving path does not yet exploit them directly. Consequently, TurboQuant is best viewed here as a high-recall compact representation with a provisional decoded search adapter, while native PQ/OPQ remain the stronger end-to-end memory and latency baselines.

*Generated on 2026-07-13T11:28:36.644463. Reproducible via `uv run --group benchmarks experiments/10_faiss_evaluation.py`.*
