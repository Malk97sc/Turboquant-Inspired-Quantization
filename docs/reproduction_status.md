# Reproduction Status

This project is an implementation study and empirical validation organized around
five research pillars (see [roadmap.md](../roadmap.md) and [README.md](../README.md)).
It does not claim full paper reproduction.

The repository implements and tests the mathematical components needed for its
current experiments:

- sign-corrected Gaussian QR sampling from Haar O(d);
- uniform (fixed-range and optimized-range), Gaussian Lloyd-Max, and
  spherical-density scalar quantization;
- global norm calibration;
- physical bit packing;
- direct asymmetric inner products over quantized coordinates;
- rate-matched PQ/OPQ/TurboQuant benchmark configuration;
- multi-seed uncertainty summaries and local real-dataset loading;
- controlled rotation, calibration, and norm-renormalization ablations with
  code-distribution and rate-distortion metrics;
- deterministic non-prefix sampling, separate training data, blockwise compact
  search, incremental checkpoints, raw CSV/JSON, and named resumable runs.

It does not claim reproduction of the paper's large-scale tables or figures.
RaBitQ, exact published dataset protocols, specialized production kernels, and
paper-scale hardware measurements remain unimplemented.
`experiments/11_paper_reproduction.py` labels its output as a component
reproduction and never inserts expected or fabricated values.

SIFT inputs are row-normalized for cosine/IP retrieval. Those Phase 8
measurements are not the canonical L2 SIFT1M protocol and are documented
separately in the Phase 8 report.

The Phase 8 rate-matched normalized-SIFT sweep is complete at 20,000, 100,000,
and 1,000,000 database vectors. PQ/OPQ have higher recall at 256 and 512
bits/vector; TurboQuant has negligible training time and similar resident
storage but a slower compact scan. This is not canonical SIFT1M L2 evidence.

The Phase 9 five-seed component sweep over synthetic Gaussian, controlled
sparse, and sampled real SIFT vectors is also complete and reviewed. Its 1,980
raw observations show that source-matched quantization dominates the low-rate
improvement, rotation is essential for structured inputs, spherical and Gaussian
codebooks converge after rotation, and global norm calibration has negligible
average benefit. Detailed evidence and uncertainty are in the Phase 8 and Phase 9
reports.
