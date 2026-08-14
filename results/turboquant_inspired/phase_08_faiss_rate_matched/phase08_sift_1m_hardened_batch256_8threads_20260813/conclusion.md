# Phase 8 Rate-Matched FAISS Evaluation

- **Dataset:** real:sift_base.fvecs/sift_query.fvecs
- **Seeds:** 40, 41, 42

This stage-1-only TurboQuant-inspired run compares PQ, OPQ, and TurboQuant at exactly equal nominal code rates. Each recall estimate is repeated across independent training/rotation seeds; the summary includes 95% confidence intervals and standard errors.

The paper's QJL residual stage and unbiased inner-product estimator are not implemented, so this is not a result for the complete paper pipeline.

PQ/OPQ use 638,976 training vectors. For each configuration, the repository heuristic is M * 2^max(8, 8) * 39 samples; the largest requirement is 638,976, so this run meets the stated threshold.

| Method | Dimension | Bits/vector | Recall@10 mean | 95% CI | Search ms/query |
| --- | ---: | ---: | ---: | ---: | ---: |
| OPQ | 128 | 128 | 0.1792 | [0.1777, 0.1806] | 5.5673 |
| PQ | 128 | 128 | 0.2262 | [0.2215, 0.2309] | 6.6794 |
| TurboQuant | 128 | 128 | 0.1997 | [0.1778, 0.2215] | 19.3353 |
| OPQ | 128 | 256 | 0.3528 | [0.3288, 0.3769] | 12.8177 |
| PQ | 128 | 256 | 0.4077 | [0.3971, 0.4182] | 12.4477 |
| TurboQuant | 128 | 256 | 0.1625 | [0.1476, 0.1774] | 19.3995 |
| OPQ | 128 | 512 | 0.6980 | [0.6824, 0.7136] | 24.7300 |
| PQ | 128 | 512 | 0.6863 | [0.6805, 0.6922] | 22.7464 |
| TurboQuant | 128 | 512 | 0.4858 | [0.4240, 0.5477] | 23.1008 |
| FP32 | 128 | 4096 | 1.0000 | [1.0000, 1.0000] | 41.0391 |

At 128 bits/vector: PQ has the highest Recall@10 (0.2262, 95% CI [0.2215, 0.2309]). The next-best method's CI shows separation (fraction 0.00).
At 256 bits/vector: PQ has the highest Recall@10 (0.4077, 95% CI [0.3971, 0.4182]). The next-best method's CI shows separation (fraction 0.00).
At 512 bits/vector: OPQ has the highest Recall@10 (0.6980, 95% CI [0.6824, 0.7136]). The next-best method's CI shows partial_separation (fraction 0.31).
At 4096 bits/vector: FP32 Recall@10 = 1.0000 [1.0000, 1.0000].

Mean TurboQuant search latency is 1.5x that of PQ (20.61 vs 13.96 ms/query). TurboQuant latency includes query rotation and direct asymmetric scoring over compact codes; it does not use a decoded FP32 FAISS serving index.


*Generated on 2026-08-13T12:30:48.104333. Reproducible via `uv run --group benchmarks experiments/10_faiss_evaluation.py --dataset sift --n-database 1000000 --n-training 638976 --n-queries 200 --pq-bits 8 --tq-bits 1 2 4 --seeds 40 41 42 --threads 8 --run-name phase08_sift_1m_hardened_batch256_8threads_20260813`.*
