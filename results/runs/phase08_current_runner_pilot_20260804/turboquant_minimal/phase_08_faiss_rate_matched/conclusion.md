# Phase 8 Rate-Matched FAISS Evaluation

This run compares PQ, OPQ, and TurboQuant at exactly equal nominal code rates. 
Each recall estimate is repeated across independent training/rotation seeds, and 
the saved summary includes 95% confidence intervals and standard errors.

Dataset: real:sift_base.fvecs/sift_query.fvecs
Seeds: 40

| Method | Dimension | Bits/vector | Recall@10 mean | 95% CI | Search ms/query |
| --- | ---: | ---: | ---: | ---: | ---: |
| OPQ | 128 | 128 | 0.4025 | [0.4025, 0.4025] | 0.2624 |
| PQ | 128 | 128 | 0.4375 | [0.4375, 0.4375] | 0.3336 |
| TurboQuant | 128 | 128 | 0.3520 | [0.3520, 0.3520] | 4.3364 |
| OPQ | 128 | 256 | 0.5650 | [0.5650, 0.5650] | 0.5669 |
| PQ | 128 | 256 | 0.5930 | [0.5930, 0.5930] | 0.5542 |
| TurboQuant | 128 | 256 | 0.3458 | [0.3458, 0.3458] | 4.1309 |
| OPQ | 128 | 512 | 0.8273 | [0.8273, 0.8273] | 1.1768 |
| PQ | 128 | 512 | 0.8095 | [0.8095, 0.8095] | 1.8787 |
| TurboQuant | 128 | 512 | 0.6265 | [0.6265, 0.6265] | 4.4482 |
| FP32 | 128 | 4096 | 1.0000 | [1.0000, 1.0000] | 0.9815 |

The table is descriptive evidence for this workload, not a universal ranking. 
Real-data evaluation requires explicit database and query files via the CLI. 
TurboQuant latency includes query rotation and direct asymmetric scoring over 
compact codes; it does not use a decoded FP32 FAISS serving index.
