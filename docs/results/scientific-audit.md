# Scientific Consistency Audit

Audit date: 2026-08-09

Scope: current claims in authoritative experiment conclusions, `README.md`,
`roadmap.md`, and `docs/experiments/`, `docs/results/`, and `docs/research/`.
Only the result directories listed in [Results Overview](overview.md) were used
as current evidence. Non-authoritative scratch outputs were excluded.

## A. Findings

| Severity | File | Claim | Problem | Evidence | Correction | Scientific impact |
| --- | --- | --- | --- | --- | --- | --- |
| HIGH | Phase 1 conclusion; Phase 1 experiment page; evidence matrix | Phase 1 measured rotation-seed stability and justified one seed later | Each trial changes both an unseeded Gaussian input draw and the codec/rotation seed | `01_rotation_analysis.py`; cosine range 0.98771--0.98870; MSE SD 1.47e-06; input and rotation both vary | Reframed as combined input/rotation trial variation and removed the seed-only inference | Later single-seed phases no longer borrow uncertainty evidence that Phase 1 cannot provide |
| HIGH | Phase 5a conclusion; quantization results; synthesis | Rotation caused normalized Gaussian inputs to become Gaussian and normality tests validated the model | Normalized Gaussian directions are rotationally invariant; unit norm fixes pooled variance; dependent coordinates violate the tests' independent-sample assumption | Current Phase 5a JSON: omnibus p < 0.05 at d=128, 256, 512, 1024; KS p > 0.05 at all dimensions; effect sizes and figures remain close to the sphere/Gaussian model | Reported both tests, their limitations, and the finite-sphere interpretation; removed proof and causal wording | Prevents p > 0.05 and exact `1/d` variance from being treated as proof of Gaussianity |
| HIGH | README; roadmap; project conclusion; synthesis; research pages | Rotation is necessary or critical for arbitrary structured sources | The direct ablation covers one `sqrt(d)`-sparse source and one fixed `+-4/sqrt(d)` quantizer; the unrotated condition has severe range/clipping mismatch | Phase 5b reduction factors span 2.8x--3624x within that pipeline; Phase 9 adds sparse and SIFT measurements but not arbitrary-source coverage | Limited the claim to tested sources, rates, dimensions, and quantizer; documented clipping mismatch | Preserves the large measured effect without turning it into a universal necessity claim |
| MEDIUM | Phase 2 conclusion and experiment page; roadmap; quantization results | MSE decay slows near a numerical floor and 5 bits is the best balance | The 6-to-8-bit MSE reduction is 15.7x, approximately 4x per added bit; no utility function defines a best operating point | Phase 2 statistics: MSE 8.75e-07 at 6 bits and 5.56e-08 at 8 bits; nominal 5-bit payload is 6.4x smaller than FP32 | Removed the floor and optimum claims; distinguished nominal logical payload from physical packing | Makes the rate-distortion conclusion measurable and application-dependent |
| MEDIUM | Phase 3 conclusion and experiment page; synthesis | `1/d` MSE meant constant absolute per-coordinate error or improving quantization | MSE is squared vector error divided by dimension; unit normalization shrinks coordinate scale while relative vector error stays nearly constant | Phase 3 cosine remains about 0.9884 and MSE changes from 1.80e-04 to 7.58e-06 over d=128--3072 | Corrected the metric explanation and identified `1/sqrt(d)` standard deviation as largely structural | Prevents a normalization identity from being presented as a dimension-driven quality gain |
| MEDIUM | Phase 7 conclusion; Phase 7 experiment page; synthesis; quantization results | TurboQuant, Lloyd-Max, and TurboQuant+ are equivalent and all source differences are below 1% | The methods share `_fit_weighted()` but use different density weights; empirical differences are small, nonzero, and regime-dependent | TQ/Lloyd mean-MSE difference <=0.22%; TQ+/TQ ratio 0.9980--1.0001; sparse/Gaussian aggregate difference about 3.3% at 8 bits | Separated observation, shared implementation context, and interpretation; replaced equivalence with numerical bounds | Avoids inferring universal algorithmic identity from a shared optimizer and close outputs |
| MEDIUM | Phase 9 conclusion; experiment/reproduction pages; evidence matrix | Spherical/Gaussian differences are within 0.1% in every condition and unit renormalization helps from 3 bits | The 0.1% statement is an average-scale summary; individual conditions exceed it, and 3-bit effects are mixed | Across 66 matches: signed mean -0.054%, mean absolute 0.074%, range -0.65% to +0.47%; renormalization helps all tested conditions only from 4 bits | Added condition-level bounds and corrected the 3-bit statement | Preserves the small average effect while exposing heterogeneity |
| MEDIUM | Previous `scientific-audit.md` | 91 of 93 automated numerical checks passed and all major claims were clean | No audit script, manifest, or output supports that count; several material inconsistencies remained | Repository search found no corresponding check artifact; this audit identified the issues above | Replaced the report with a traceable manual audit register and exact validation results | Removes an unsupported meta-claim about scientific verification |
| LOW | Phase 4 conclusion and experiment page; synthesis | Learned/Gaussian Lloyd-Max differed by at most 0.6%; a figure plotted bitwidth | Maximum mean-MSE difference is 0.93%; the rate-distortion figure uses nominal compression ratio on a decreasing x-axis | Phase 4 summary JSON and plotting code | Corrected the percentage, figure axis description, and analytical-versus-numerical terminology | Removes small numerical and visual-description errors |
| LOW | Phase 5c conclusion and theory page | Rotated effective utilization was 46--51%, entropy efficiency at 2 bits was 0.43, and occupancy implied useful use | Current artifacts give 47.6--52.3%, about 0.53 entropy bits per nominal bit, and show that unique-code counts can hide severe concentration | Phase 5c statistics: unrotated 4-bit entropy 0.243, 1.18 effective codes, 12.29 mean unique codes | Corrected values and separated occupancy, entropy, and distortion interpretation | Keeps diagnostics descriptive rather than treating higher entropy as a cause of lower error |
| LOW | Phase 8 conclusions; retrieval pages; roadmap | TurboQuant had instantaneous training with no data scan; resident memory was whole-process memory; 1M training ranges covered 3--811 seconds | Quantizer setup is data-oblivious, but index construction scans and encodes the database; the reported footprint is index storage; the wide ranges combined scales | At 1M: TQ setup <0.01--0.03 s, PQ 5.35--9.14 s, OPQ 76.18--149.33 s; construction 3.88--7.37 s | Corrected setup/training, construction, scale, and resident-index terminology | Keeps the data-oblivious setup advantage distinct from construction work and process RSS |
| LOW | Phase 1, 3, 4, and 7 figure interpretations | Several prose descriptions named the wrong plot variable or aggregation | Phase 1 Figure 1 is a histogram; Phase 3 Figure 2 is empirical/theoretical standard deviation; Phase 4 Figure 2 uses compression ratio; Phase 7 Figure 3 is dimension-aggregated and Figure 4 shows means | Plotting code and all 92 current PNG figures | Corrected prose; no plotting bug required regeneration | Prevents readers from inferring variables or uncertainty that the figures do not display |

No CRITICAL issue was found. The HIGH findings were scientific-scope and
inference problems, not evidence corruption.

## B. Experiment Status

| Experiment | Numerical audit | Figure audit | Interpretation audit | Status |
| --- | --- | --- | --- | --- |
| 01 Rotation analysis | Means, SDs, ranges, and code counts checked | 3 figures; histogram and utilization descriptions corrected | Input/rotation confound corrected | CORRECTED |
| 02 Bitwidth study | Six rates and successive MSE ratios checked | 4 figures; monotonic rate trend confirmed | Floor, optimum, utilization, and logical-rate wording corrected | CORRECTED |
| 03 Dimension scaling | Seven dimensions and moment summaries checked | 4 figures; Figure 2 and MSE interpretation corrected | Normalization mechanism and finite-range scope corrected | CORRECTED |
| 04 Quantizer comparison | Four methods at six rates checked | 4 figures; rate-axis description corrected | 0.93% bound and numerical fitting context corrected | CORRECTED |
| 05a Gaussianity | Seven dimensions, moments, KS, and omnibus p-values checked | 5 figures; no plotting defect found | Rotational invariance, dependence, and test language corrected | CORRECTED |
| 05b Rotation ablation | 36 paired reduction factors checked | 4 figures; no plotting defect found | Causal scope limited to sparse/fixed-range pipeline | CORRECTED |
| 05c Codebook utilization | Entropy, effective codes, occupancy, and efficiency checked | 4 figures; no plotting defect found | Metric semantics and non-causal interpretation corrected | CORRECTED |
| 06 Bit packing | Packed sizes, ratios, padding, and roundtrip counts checked | 4 figures; no plotting defect found | Logical versus physical storage was sound; latency law qualified | PASS WITH LIMITATION |
| 07 TurboQuant components | 72 conditions and calibration bounds checked | 4 figures; aggregation and norm descriptions corrected | Observation separated from shared implementation path | CORRECTED |
| 08 Retrieval | Rate matching, recall, intervals, timings, and footprint checked at 20k/100k/1M | 12 figures; labels, error bars, and scale-specific plots checked | Normalized-SIFT cosine/IP scope retained; setup/memory terminology corrected | CORRECTED |
| 09 Component reproduction | 1,980 observations, 396 conditions, five seeds, and component ratios checked | 44 figures; no plotting defect found | Component-only scope, condition bounds, and renorm crossover corrected | CORRECTED |

All 92 current figures were inspected through plotting code and rendered image
contact sheets. No blank, clipped, reversed-axis, or log/linear plotting defect
required regeneration. Missing seed-level error bars in mostly single-seed
phases remain a design limitation, not a plotting bug.

## C. Cross-Experiment Consistency

### Strongest supported findings

- Bit packing is exactly reversible in all tested conditions and reaches the
  expected aligned payload ratios.
- The tested non-uniform quantizers reduce low-rate MSE substantially relative
  to the specified fixed-range uniform baseline.
- Rotation has a large measured effect for the tested sparse source under the
  fixed-range quantizer.
- PQ/OPQ Recall@10 is higher than TurboQuant at 256 and 512 bits across all
  normalized-SIFT cosine/IP database scales.

### Supported by multiple experiments

- Gaussian-density and spherical-density codebooks have close mean-MSE results:
  Phase 7 supplies a 72-condition synthetic sweep and Phase 9 supplies five-seed
  synthetic/SIFT component evidence.
- Global calibration has a small average MSE effect in both Phases 7 and 9.
- Rotated sparse-source reconstruction and assignment summaries approach the
  corresponding Gaussian summaries in Phases 5b, 5c, 7, and 9, without proving
  distributional equivalence.

### Narrow-regime findings

- Dimension-invariant cosine near 0.9884 is established only for the tested
  normalized-Gaussian 4-bit sweep over d=128--3072.
- The Phase 5a distributional diagnostics apply to normalized Gaussian inputs,
  which are already rotationally invariant.
- The 2.8x--3624x rotation factors apply to one sparse generator and a fixed
  dimension-scaled quantizer range.
- Retrieval rankings apply to normalized SIFT under cosine/inner-product, not
  canonical SIFT1M L2 or other embedding families.

### Contradictions resolved

- Rotation can be neutral for isotropic Gaussian inputs while strongly helping
  the tested sparse source; source and quantizer regime are now explicit.
- Mean per-vector code utilization decreases with bitwidth but increases with
  dimension; the axes and metric semantics are now explicit.
- Gaussian/spherical codebooks can be close on mean MSE while individual Phase
  9 differences reach 0.65%; average and condition-level statements now agree.
- TurboQuant avoids dataset-dependent quantizer training but still incurs
  database encoding during index construction.

Remaining ambiguity centers on unmeasured seed sensitivity in Phases 2--7,
generalization to other sources, and the absence of a formal practical-
equivalence threshold.

## D. Claim Traceability

The audit checked 168 experiment-level quantitative assertions or table-entry
groups, deduplicating repeated prose mirrors. Seventeen claim groups required a
numeric, metric-semantic, aggregation, or regime correction.

| Experiment | Checked | Corrected |
| --- | ---: | ---: |
| 01 | 7 | 2 |
| 02 | 11 | 2 |
| 03 | 12 | 1 |
| 04 | 14 | 2 |
| 05a | 18 | 1 |
| 05b | 12 | 0 |
| 05c | 12 | 3 |
| 06 | 14 | 0 |
| 07 | 18 | 4 |
| 08 | 32 | 1 |
| 09 | 18 | 1 |
| **Total** | **168** | **17** |

The correction count treats one repeated incorrect value or interpretation as
one claim group even when it appeared in several documentation files.

## E. Statistical Language

Unsupported statistical language was found and corrected. No retained claim
uses "statistically significant" or infers significance from raw differences.

- Phase 1's Student-t interval covers 10 combined input/rotation trials, not
  isolated rotation-seed uncertainty.
- Phases 2--7 are mostly single-seed. Cross-vector summaries do not quantify
  algorithm-seed uncertainty and are no longer described as such.
- Phase 5a p-values are descriptive because pooled coordinates are dependent;
  non-rejection is not presented as proof of Gaussianity.
- Phase 8 uses three to five algorithm seeds, and Phase 9 uses five. Their
  Student-t intervals are reported, but small n and combined trial variation
  limit inferential strength.
- "Equivalent" and "indistinguishable" were replaced by numerical bounds
  unless referring to exact packing roundtrip or an explicitly identical
  representation.

## F. Scientific Limitations

1. Most synthetic rate, dimension, quantizer, and component sweeps use one
   fixed rotation seed.
2. Phase 1 confounds input-draw and rotation variation and cannot repair that
   uncertainty gap.
3. Synthetic evidence is concentrated on normalized Gaussian and one
   `sqrt(d)`-sparse generator; other structured and real embeddings remain
   untested.
4. The sparse ablation uses a fixed Gaussian-scaled range that is badly matched
   to unrotated active coordinates; it does not compare source-adapted
   unrotated quantizers.
5. Pooled-coordinate Gaussianity tests violate independent-sample assumptions,
   and exact second-moment scaling follows from unit normalization.
6. No formal equivalence margin, power analysis, or multiplicity-adjusted
   comparison establishes practical equivalence among non-uniform codebooks.
7. Phase 7 reports aggregate reconstruction metrics; individual-vector and
   downstream ranking effects may differ.
8. Physical packing excludes container metadata, filesystem overhead, and
   production I/O behavior.
9. Retrieval uses one normalized-SIFT cosine/IP protocol, limited query counts
   at 1M, possibly undersized PQ/OPQ training sets, and a PyTorch TurboQuant
   reference scan rather than matched native kernels.
10. Canonical SIFT1M L2, RaBitQ, paper-specific kernels, named paper figures and
    tables, and theoretical guarantee reproduction remain outside scope.

## G. Validation

| Check | Exact command | Result |
| --- | --- | --- |
| Ruff lint | `uv run ruff check .` | PASS -- `All checks passed!` |
| Ruff format | `uv run ruff format --check .` | PASS -- `61 files already formatted` |
| Mypy | `uv run mypy` | PASS -- no issues in 61 source files |
| Pytest | `uv run pytest` | PASS -- 99 passed |
| MkDocs | `uv run mkdocs build --strict` | PASS -- documentation built with strict validation |

## H. Final Verdict

READY WITH MINOR SCIENTIFIC CAVEATS

After correction, the narrative is traceable to current artifacts and clearly
separates observations, implementation context, theoretical expectations, and
limitations. The remaining caveats are limitations of the existing experimental
design and benchmark coverage; they cannot be removed by documentation edits.
