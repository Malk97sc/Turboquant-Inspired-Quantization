# Phase 8 -- Retrieval Evaluation

## Purpose

Benchmark the current TurboQuant retrieval implementation against established
data-dependent baselines at exactly matched storage rates on a real-vector
search task.

## Research Question

How does TurboQuant’s packed-code inner-product retrieval compare with
rate-matched PQ and OPQ in recall, setup cost, construction cost, latency, and
resident index size?

## Methodology Summary

The experiment evaluates normalized SIFT vectors under cosine similarity via
inner product. PQ, OPQ, and TurboQuant are matched at 128, 256, and 512
bits/vector, which correspond to 1, 2, and 4 TurboQuant bits per dimension.
Three archived database scales capture validation, intermediate, and large-run
behavior.

## Protocol

- 128 dimensions
- normalized SIFT base and query vectors
- cosine/IP retrieval, not canonical SIFT1M L2
- rates `128, 256, 512` bits/vector
- database sizes `20k, 100k, 1M`
- 3 to 5 algorithm seeds depending on scale
- separate setup/training, construction, search, and resident-index metrics

## Authoritative Results

- `results/turboquant_inspired/phase_08_faiss_rate_matched/phase08_sift_validation_20k_20260804/conclusion.md`
- `results/turboquant_inspired/phase_08_faiss_rate_matched/phase08_sift_intermediate_100k_20260804/conclusion.md`
- `results/turboquant_inspired/phase_08_faiss_rate_matched/phase08_sift_large_1m_20260804/conclusion.md`

## What This Experiment Establishes

- At 256 and 512 bits/vector, PQ or OPQ has higher Recall@10 than TurboQuant
  at all three database scales.
- At 128 bits/vector, TurboQuant remains below PQ on Recall@10 and Recall@100;
  the isolated 1M Recall@1 reversal is too uncertain to interpret as a general
  advantage.
- TurboQuant quantizer setup is much faster than PQ/OPQ training, but index
  construction still scans and encodes the database.
- Resident index sizes are closely matched at the same nominal rate, while the
  current TurboQuant reference scan is materially slower than the optimized
  FAISS kernels.

## Limitations

- The benchmark is normalized-SIFT cosine/IP, not canonical SIFT1M L2.
- The TurboQuant search path is a correctness-oriented PyTorch reference, not a
  matched native-kernel implementation.
- The 1M run uses only 200 queries and three seeds, so small ranking reversals
  should be interpreted cautiously.

## Representative Figures

### 20k validation scale

![Phase 8 recall at 20k scale](../assets/figures/phase-08-20k-recall.png)

At the smallest archived scale, the recall gap is already visible at 256 and
512 bits/vector.

### 100k intermediate scale

![Phase 8 search latency at 100k scale](../assets/figures/phase-08-100k-search-latency.png)

The latency figure makes the implementation story explicit: the current
TurboQuant search is a correctness-oriented reference path rather than a
matched optimized kernel.

### 1M large scale

![Phase 8 recall versus resident footprint at 1M scale](../assets/figures/phase-08-1m-quality-storage-tradeoff.png)

At the largest archived scale, PQ and OPQ occupy the same storage regime while
reaching higher Recall@10 than the current TurboQuant-inspired implementation at the
matched 256 and 512 bit operating points.

## Artifacts

`results/turboquant_inspired/phase_08_faiss_rate_matched/`
