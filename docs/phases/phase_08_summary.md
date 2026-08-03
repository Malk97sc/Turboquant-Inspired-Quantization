# Phase 8: Rate-Matched FAISS Evaluation

## Status

The corrected benchmark infrastructure is complete. New rate-matched measurements have not been
run or added to the repository as part of the audit remediation.

The previously saved Phase 8 artifacts used 16 eight-bit PQ subcodes (128 bits/vector) and four-bit
TurboQuant coordinates in 128 dimensions (512 bits/vector). That 4x rate difference makes the old
recall values unsuitable for comparing algorithm quality. The anomalously low PQ Recall@1 cannot
be interpreted independently of the aggressive 128-bit operating point, synthetic data geometry,
single seed, and absence of a rate sweep.

## Corrected design

`experiments/10_faiss_evaluation.py` now derives PQ parameters from each TurboQuant code budget.
For the default dimension and eight-bit PQ subcodes:

| TurboQuant bits/coordinate | TurboQuant bits/vector | PQ subquantizers | PQ bits/vector |
| ---: | ---: | ---: | ---: |
| 1 | 128 | 16 | 128 |
| 2 | 256 | 32 | 256 |
| 4 | 512 | 64 | 512 |

The runner rejects configurations that cannot be matched exactly or whose subquantizer count does
not divide the dimension. PQ uses 25 training iterations, matching FAISS’s standard default.

## Controls and metrics

- Three independent seeds by default, affecting synthetic data, PQ training, and TurboQuant
  rotation.
- At least FAISS's recommended 39 training vectors per OPQ centroid; the default 12,000-vector
  training set exceeds the 9,984-vector minimum for OPQ's internal eight-bit codebooks.
- Twenty timed repetitions after warmup by default.
- Recall@1, Recall@10, and Recall@100 against exact inner-product search.
- Mean, sample standard deviation, standard error, and Student-t 95% confidence interval.
- Build time including PQ/OPQ training and TurboQuant quantizer construction.
- Query preprocessing included in TurboQuant latency.
- Code payload and resident model/index footprint reported separately.
- Optional real `.npy` or `.fvecs` database/query pairs.
- A multi-value `--dims` sweep for synthetic workloads; summaries remain separated by dimension.

## TurboQuant search path

The current benchmark searches compact scalar codes with asymmetric inner products. It unpacks
integer codes but never materializes the entire decoded FP32 database. The reference implementation
is intended for correctness and memory-methodology evaluation, not as an optimized latency kernel.
Resident size excludes transient unpacking and score buffers, so peak working memory should be
measured separately before making deployment claims.

## Historical artifacts

`results/turboquant_minimal/phase_08_faiss_evaluation/` is preserved unchanged at the data and
figure level for provenance. Its conclusion carries an audit warning. Corrected runs are written to
`results/turboquant_minimal/phase_08_faiss_rate_matched/`, preventing accidental overwrite.
