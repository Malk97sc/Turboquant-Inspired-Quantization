# Phase 8 -- Retrieval Evaluation (100k Normalized SIFT)

> Historical result: this run used the superseded PQ/OPQ training protocol.
> It evaluates the repository's stage-1-only TurboQuant-inspired codec, not
> the paper's QJL residual stage or unbiased inner-product estimator.

## Research Question

At the 100k database scale, do the quality, latency, and storage relationships
between TurboQuant, PQ, and OPQ change materially under the same normalized-SIFT
cosine/IP protocol?

## Experimental Setup

- 100,000 database vectors
- 50,000 training vectors
- 1,000 queries
- 128 dimensions
- rates `128, 256, 512` bits/vector
- methods: PQ, OPQ, TurboQuant
- seeds `40, 41, 42`
- 10 timed repetitions after 2 warmups
- metric: cosine similarity via inner product after row normalization

## Key Findings

| Bits/vector | Method | Recall@1 | Recall@10 | Recall@100 | Mean ms/query | Setup or training s | Resident MiB |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 128 | PQ | 0.1983 | 0.3424 | 0.5013 | 0.73 | 2.96 | 1.65 |
| 128 | OPQ | 0.1527 | 0.2990 | 0.4756 | 0.68 | 45.08 | 1.71 |
| 128 | TurboQuant | 0.1810 | 0.2714 | 0.3899 | 3.57 | 0.01 | 1.59 |
| 256 | PQ | 0.3387 | 0.5055 | 0.6474 | 1.39 | 5.29 | 3.18 |
| 256 | OPQ | 0.3117 | 0.4711 | 0.6277 | 1.17 | 58.93 | 3.24 |
| 256 | TurboQuant | 0.1613 | 0.2668 | 0.4136 | 11.28 | 0.01 | 3.11 |
| 512 | PQ | 0.6393 | 0.7617 | 0.8506 | 3.29 | 68.78 | 6.23 |
| 512 | OPQ | 0.6637 | 0.7773 | 0.8607 | 2.66 | 810.59 | 6.29 |
| 512 | TurboQuant | 0.4400 | 0.5955 | 0.7190 | 10.62 | 0.04 | 6.17 |

- PQ again has the highest Recall@10 at 128 and 256 bits/vector, while OPQ is
  highest at 512 bits/vector.
- TurboQuant trails the Recall@10 winner by 0.0710, 0.2387, and 0.1818 at
  128, 256, and 512 bits/vector.
- TurboQuant search is 5.2x, 9.6x, and 4.0x slower than the fastest method at
  the same three rates, even though its setup cost remains negligible.

## Figure-by-Figure Interpretation

### Figure: `figures/figure_01_recall.png`

![Recall@10 versus matched storage rate for PQ, OPQ, and TurboQuant at 100k scale.](figures/figure_01_recall.png)

This figure measures Recall@10. The x-axis is nominal bits/vector; the y-axis
is mean Recall@10 with 95% confidence intervals. Each line is one method. The
quality ordering is stable across scale relative to the 20k run: PQ leads at
128 and 256 bits, and OPQ leads at 512 bits. TurboQuant improves monotonically
with rate but remains below the best FAISS baseline at every rate. The figure
supports a ranking inside this protocol only. It does not establish the same
ordering for L2 search or for other datasets.

### Figure: `figures/figure_02_search_latency.png`

![Milliseconds per query versus matched storage rate for PQ, OPQ, and TurboQuant at 100k scale.](figures/figure_02_search_latency.png)

This figure measures end-to-end search latency. The x-axis is nominal
bits/vector; the y-axis is milliseconds per query. Each line is one method, and
the shaded region is the 95% confidence interval. All methods slow down as rate
or code size grows, but TurboQuant is consistently the slowest and its gap
widens most sharply at 256 bits. The figure shows an implementation comparison,
not an intrinsic complexity bound.

### Figure: `figures/figure_03_memory_footprint.png`

![Resident index size in MiB at matched storage rates for PQ, OPQ, and TurboQuant at 100k scale.](figures/figure_03_memory_footprint.png)

This figure measures resident index footprint. The x-axis is nominal
bits/vector; the y-axis is resident MiB. Each bar is one method. The three
methods remain tightly rate-matched in resident storage, with TurboQuant again
slightly smaller than PQ or OPQ. The figure supports a fair storage-matched
quality comparison. It does not describe training memory or whole-process RSS.

### Figure: `figures/figure_04_quality_storage_tradeoff.png`

![Recall@10 versus resident index size for PQ, OPQ, and TurboQuant at 100k scale.](figures/figure_04_quality_storage_tradeoff.png)

This figure plots Recall@10 against resident index size. The x-axis is MiB; the
y-axis is Recall@10. Each point is one method-rate condition. Because the
storage coordinates are close at each matched rate, the vertical separation
again captures the main result: PQ or OPQ achieves better recall than
TurboQuant without needing materially more resident storage. The figure does
not include setup cost or latency.

## Quantitative Interpretation

The winner intervals remain well separated from TurboQuant’s at 128 and 512
bits/vector. At 256 bits/vector, the winning PQ Recall@10 interval is
`[0.5011, 0.5100]`, while TurboQuant’s is `[0.2474, 0.2862]`, making the gap
large enough that small-seed uncertainty is not the main story. Mean
construction time ranges from 0.52 to 0.76 seconds across the compact methods,
so the major system tradeoff remains fast data-oblivious setup versus lower
quality and slower search.

## Comparison to Baselines

- PQ is the strongest baseline at 128 and 256 bits/vector.
- OPQ is the strongest Recall@10 baseline at 512 bits/vector.
- TurboQuant keeps the fastest setup profile but is below both baselines in
  Recall@10 at every rate and below the fastest baseline in search speed.
- Resident storage remains closely matched across all three methods.

## Limitations

- This is normalized-SIFT cosine/IP, not canonical SIFT1M L2.
- Only three seeds were used at this scale.
- TurboQuant latency reflects the current reference implementation.

## Conclusion

At the 100k scale, the same qualitative story from the 20k validation run
persists: current TurboQuant setup is fast and resident storage is competitive,
but PQ or OPQ provides better Recall@10 at every tested rate and does so with
faster search. The experiment does not establish whether an optimized
TurboQuant search kernel would change the latency ranking.
