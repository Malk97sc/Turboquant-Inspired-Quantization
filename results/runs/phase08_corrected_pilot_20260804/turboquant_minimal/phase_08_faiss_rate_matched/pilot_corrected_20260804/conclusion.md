# Phase 8 Rate-Matched FAISS Evaluation

This run compares PQ, OPQ, and TurboQuant at exactly equal nominal code rates. 
Each recall estimate is repeated across independent training/rotation seeds, and 
the saved summary includes 95% confidence intervals and standard errors.

Dataset: real:sift_base.fvecs/sift_query.fvecs
Seeds: 40

| Method | Dimension | Bits/vector | Recall@10 mean | 95% CI | Search ms/query |
| --- | ---: | ---: | ---: | ---: | ---: |
| OPQ | 128 | 128 | 0.4045 | [0.4045, 0.4045] | 0.1067 |
| PQ | 128 | 128 | 0.4455 | [0.4455, 0.4455] | 0.1836 |
| TurboQuant | 128 | 128 | 0.3465 | [0.3465, 0.3465] | 1.1435 |
| OPQ | 128 | 256 | 0.5740 | [0.5740, 0.5740] | 0.6559 |
| PQ | 128 | 256 | 0.6100 | [0.6100, 0.6100] | 0.3078 |
| TurboQuant | 128 | 256 | 0.3695 | [0.3695, 0.3695] | 4.2582 |
| OPQ | 128 | 512 | 0.8263 | [0.8263, 0.8263] | 0.4525 |
| PQ | 128 | 512 | 0.8175 | [0.8175, 0.8175] | 1.1792 |
| TurboQuant | 128 | 512 | 0.6540 | [0.6540, 0.6540] | 4.2510 |
| FP32 | 128 | 4096 | 1.0000 | [1.0000, 1.0000] | 0.3686 |

The table is descriptive evidence for this workload, not a universal ranking. 
Real-data evaluation requires explicit database and query files via the CLI. 
TurboQuant latency includes query rotation and direct asymmetric scoring over 
compact codes; it does not use a decoded FP32 FAISS serving index.
