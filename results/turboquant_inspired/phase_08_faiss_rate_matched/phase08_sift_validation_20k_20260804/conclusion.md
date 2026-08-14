# Phase 8 -- Retrieval Evaluation (20k Normalized SIFT)

> Historical result: this run used the superseded PQ/OPQ training protocol.
> It evaluates the repository's stage-1-only TurboQuant-inspired codec, not
> the paper's QJL residual stage or unbiased inner-product estimator.

## Research Question

At matched storage rates on normalized SIFT under cosine/IP retrieval, how does
the current TurboQuant-inspired implementation compare with PQ and OPQ in recall,
latency, and resident index footprint?

## Experimental Setup

- 20,000 database vectors
- 12,000 training vectors
- 400 queries
- 128 dimensions
- rates `128, 256, 512` bits/vector
- methods: PQ, OPQ, TurboQuant
- seeds `40, 41, 42, 43, 44`
- 20 timed repetitions after 2 warmups
- metric: cosine similarity via inner product after row normalization

## Key Findings

| Bits/vector | Method | Recall@1 | Recall@10 | Recall@100 | Mean ms/query | Setup or training s | Resident MiB |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 128 | PQ | 0.2570 | 0.4568 | 0.6339 | 0.16 | 5.63 | 0.43 |
| 128 | OPQ | 0.1855 | 0.4007 | 0.6050 | 0.14 | 58.53 | 0.49 |
| 128 | TurboQuant | 0.1900 | 0.3523 | 0.4883 | 1.11 | <0.01 | 0.37 |
| 256 | PQ | 0.4075 | 0.6157 | 0.7471 | 0.27 | 7.95 | 0.74 |
| 256 | OPQ | 0.3475 | 0.5678 | 0.7261 | 0.28 | 78.82 | 0.80 |
| 256 | TurboQuant | 0.1945 | 0.3644 | 0.5424 | 4.23 | 0.02 | 0.67 |
| 512 | PQ | 0.6620 | 0.8172 | 0.8971 | 0.51 | 17.42 | 1.35 |
| 512 | OPQ | 0.6925 | 0.8312 | 0.9040 | 0.60 | 154.41 | 1.41 |
| 512 | TurboQuant | 0.5165 | 0.6835 | 0.8003 | 3.67 | 0.07 | 1.28 |

- PQ has the highest Recall@10 at 128 and 256 bits/vector; OPQ is highest at
  512 bits/vector.
- TurboQuant trails the Recall@10 winner by 0.1045, 0.2513, and 0.1477 at
  128, 256, and 512 bits/vector.
- TurboQuant setup is negligible compared with PQ or OPQ training, but its
  search is 8.1x, 15.7x, and 7.2x slower than the fastest method at the same
  three rates.

## Figure-by-Figure Interpretation

### Figure: `figures/figure_01_recall.png`

![Recall@10 versus matched storage rate for PQ, OPQ, and TurboQuant.](figures/figure_01_recall.png)

This figure measures Recall@10. The x-axis is nominal bits/vector; the y-axis
is mean Recall@10 with 95% confidence intervals. Each line is one method. PQ is
highest at 128 and 256 bits, while OPQ overtakes it at 512 bits. TurboQuant
improves as rate increases but remains below the best FAISS baseline at every
rate. The figure supports a ranking within this 20k normalized-SIFT cosine/IP
protocol only. It does not show Recall@1, Recall@100, or behavior on other
datasets or distance metrics.

### Figure: `figures/figure_02_search_latency.png`

![Milliseconds per query versus matched storage rate for PQ, OPQ, and TurboQuant.](figures/figure_02_search_latency.png)

This figure measures end-to-end search latency. The x-axis is nominal
bits/vector; the y-axis is milliseconds per query. Each line is a method, and
the shaded region is the 95% confidence interval. TurboQuant is slowest at all
three rates, with the largest gap at 256 bits. PQ and OPQ remain below 1 ms per
query here, while TurboQuant rises above 4 ms at 256 bits. The figure supports
an implementation-level latency comparison only. It does not establish an
algorithmic lower bound for any method.

### Figure: `figures/figure_03_memory_footprint.png`

![Resident index size in MiB at matched storage rates for PQ, OPQ, and TurboQuant.](figures/figure_03_memory_footprint.png)

This figure measures resident index footprint. The x-axis is nominal
bits/vector; the y-axis is resident MiB. Each bar is one method. All three
methods scale upward with rate, and the footprints are closely matched at each
rate, with TurboQuant slightly smaller in this run. The figure supports the
claim that the recall differences are not caused by large resident-storage
mismatches. It does not describe whole-process RSS or construction cost.

### Figure: `figures/figure_04_quality_storage_tradeoff.png`

![Recall@10 versus resident index size for PQ, OPQ, and TurboQuant.](figures/figure_04_quality_storage_tradeoff.png)

This figure combines the storage and recall views. The x-axis is resident index
size in MiB; the y-axis is Recall@10. Each point is one method-rate condition.
Because the x-values are similar at matched rates, the vertical separation is
the main signal: PQ or OPQ achieves higher Recall@10 than TurboQuant for nearly
the same resident storage. The figure supports a quality-at-matched-storage
comparison. It does not include latency or setup cost.

## Quantitative Interpretation

The recall ranking is clean at this scale. The 95% Recall@10 intervals for the
winners are `[0.4455, 0.4681]` at 128 bits, `[0.6071, 0.6243]` at 256 bits, and
`[0.8272, 0.8352]` at 512 bits. TurboQuant’s corresponding intervals are
`[0.3450, 0.3596]`, `[0.3592, 0.3695]`, and `[0.6591, 0.7079]`, which remain
below the winner at all three rates. Mean construction time ranges from 0.11 to
0.17 seconds across the compact methods, so the primary operational difference
in this run is not construction time but the tradeoff between fast data-
oblivious setup and lower recall plus slower search.

## Comparison to Baselines

- PQ is the strongest baseline at 128 and 256 bits/vector.
- OPQ becomes the strongest Recall@10 baseline at 512 bits/vector.
- TurboQuant has the fastest setup but the weakest Recall@10 at every rate in
  this run.
- Resident index sizes are similar enough that storage does not explain the
  quality gap.

## Limitations

- This is normalized-SIFT cosine/IP, not canonical SIFT1M L2.
- TurboQuant latency reflects the current reference implementation, not a
  production-native kernel comparison.
- The result covers one database scale and 400 queries only.

## Conclusion

At the 20k validation scale, the current TurboQuant-inspired implementation does not
match PQ or OPQ in Recall@10 at any tested rate. The experiment establishes
that faster data-oblivious setup and comparable resident storage are not enough
to offset the present quality and latency gap on this normalized-SIFT cosine/IP
task. It does not establish behavior on canonical SIFT1M L2 or on optimized
TurboQuant search kernels.
