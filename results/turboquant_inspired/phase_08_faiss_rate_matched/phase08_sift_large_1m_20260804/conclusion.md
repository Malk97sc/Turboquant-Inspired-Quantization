# Phase 8 -- Retrieval Evaluation (1M Normalized SIFT)

> Historical result: this run used the superseded PQ/OPQ training protocol.
> It evaluates the repository's stage-1-only TurboQuant-inspired codec, not
> the paper's QJL residual stage or unbiased inner-product estimator.

## Research Question

When the full 1,000,000-vector normalized-SIFT database is searched, does
TurboQuant close the gap to PQ or OPQ at matched rates, or do the same quality
and latency relationships persist at large scale?

## Experimental Setup

- 1,000,000 database vectors
- 100,000 training vectors
- 200 queries
- 128 dimensions
- rates `128, 256, 512` bits/vector
- methods: PQ, OPQ, TurboQuant
- seeds `40, 41, 42`
- 5 timed repetitions after 2 warmups
- metric: cosine similarity via inner product after row normalization

## Key Findings

| Bits/vector | Method | Recall@1 | Recall@10 | Recall@100 | Mean ms/query | Setup or training s | Resident MiB |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 128 | PQ | 0.1400 | 0.2290 | 0.3419 | 6.20 | 5.35 | 15.38 |
| 128 | OPQ | 0.0833 | 0.1775 | 0.3028 | 4.83 | 76.18 | 15.45 |
| 128 | TurboQuant | 0.1850 | 0.1997 | 0.2705 | 56.50 | <0.01 | 15.32 |
| 256 | PQ | 0.2900 | 0.4010 | 0.5146 | 11.88 | 6.02 | 30.64 |
| 256 | OPQ | 0.2117 | 0.3433 | 0.4815 | 9.58 | 94.07 | 30.71 |
| 256 | TurboQuant | 0.1217 | 0.1625 | 0.2650 | 182.26 | 0.01 | 30.58 |
| 512 | PQ | 0.5733 | 0.6955 | 0.7825 | 23.35 | 9.14 | 61.16 |
| 512 | OPQ | 0.5967 | 0.7063 | 0.7910 | 22.07 | 149.33 | 61.22 |
| 512 | TurboQuant | 0.3800 | 0.4858 | 0.6036 | 181.44 | 0.03 | 61.10 |

- PQ has the highest Recall@10 at 128 and 256 bits/vector; OPQ is highest at
  512 bits/vector.
- TurboQuant has the highest Recall@1 at 128 bits/vector, but still trails PQ
  on Recall@10 and Recall@100 there.
- TurboQuant search is 11.7x, 19.0x, and 8.2x slower than the fastest method
  at 128, 256, and 512 bits/vector.

## Figure-by-Figure Interpretation

### Figure: `figures/figure_01_recall.png`

![Recall@10 versus matched storage rate for PQ, OPQ, and TurboQuant at 1M scale.](figures/figure_01_recall.png)

This figure measures Recall@10. The x-axis is nominal bits/vector; the y-axis
is mean Recall@10 with 95% confidence intervals. Each line is one method. PQ is
best at 128 and 256 bits, and OPQ is narrowly best at 512 bits. TurboQuant
improves with rate, but the gap remains substantial at 256 and 512 bits. The
figure supports the Recall@10 ranking at this 1M normalized-SIFT cosine/IP
scale. It does not establish a general Recall@1 advantage for TurboQuant,
because Recall@1 is not shown and is measured here with only 200 queries.

### Figure: `figures/figure_02_search_latency.png`

![Milliseconds per query versus matched storage rate for PQ, OPQ, and TurboQuant at 1M scale.](figures/figure_02_search_latency.png)

This figure measures end-to-end search latency. The x-axis is nominal
bits/vector; the y-axis is milliseconds per query. Each line is one method, and
the shaded band is the 95% confidence interval. All methods slow down at 1M,
but TurboQuant slows far more sharply than PQ or OPQ and exceeds 180 ms/query
at 256 and 512 bits. The figure supports an implementation-level latency gap at
large scale. It does not identify whether that gap is algorithmic or primarily
kernel and systems related.

### Figure: `figures/figure_03_memory_footprint.png`

![Resident index size in MiB at matched storage rates for PQ, OPQ, and TurboQuant at 1M scale.](figures/figure_03_memory_footprint.png)

This figure measures resident index footprint. The x-axis is nominal
bits/vector; the y-axis is resident MiB. Each bar is one method. The three
methods remain almost exactly rate-matched in resident storage at 1M scale,
with differences well below 1 MiB at each rate. The figure supports the claim
that resident storage is not the driver of the recall gap. It does not report
whole-process RSS.

### Figure: `figures/figure_04_quality_storage_tradeoff.png`

![Recall@10 versus resident index size for PQ, OPQ, and TurboQuant at 1M scale.](figures/figure_04_quality_storage_tradeoff.png)

This figure places recall against resident storage. The x-axis is MiB; the
y-axis is Recall@10. Because the matched-rate points cluster tightly in storage,
the primary information is again vertical separation: PQ or OPQ achieves higher
Recall@10 than TurboQuant at nearly identical storage. The figure does not
include search latency or setup cost.

## Quantitative Interpretation

At 128 bits/vector, TurboQuant’s Recall@1 mean of 0.1850 exceeds PQ’s 0.1400,
but its Recall@10 remains lower at 0.1997 versus 0.2290. With only 200 queries
and three seeds, that isolated Recall@1 reversal is too discrete and too narrow
in scope to interpret as a general quality advantage. The Recall@10 winner
intervals are `[0.2236, 0.2344]`, `[0.3900, 0.4120]`, and `[0.6945, 0.7181]`
at 128, 256, and 512 bits/vector; TurboQuant’s corresponding intervals are
`[0.1778, 0.2215]`, `[0.1476, 0.1774]`, and `[0.4240, 0.5477]`. Mean
construction time spans 3.88 to 7.37 seconds across the compact methods, so the
main difference remains quality and search speed rather than database encoding
cost.

## Comparison to Baselines

- PQ is the strongest Recall@10 baseline at 128 and 256 bits/vector.
- OPQ is the strongest Recall@10 baseline at 512 bits/vector.
- TurboQuant has the fastest setup but the slowest search at every rate.
- Resident storage remains effectively equal across all three methods.

## Limitations

- This is normalized-SIFT cosine/IP, not canonical SIFT1M L2.
- Only 200 queries and three seeds are used at this scale.
- TurboQuant search uses the current reference implementation rather than a
  matched native-kernel implementation.

## Conclusion

At the 1M scale, current TurboQuant remains behind PQ or OPQ on Recall@10 at
every tested rate despite comparable resident storage and much faster setup. The
experiment establishes that the large-scale quality and latency gaps persist for
this normalized-SIFT cosine/IP protocol. It does not establish that TurboQuant
would remain slower or lower-recall under a different distance metric or an
optimized production kernel.
