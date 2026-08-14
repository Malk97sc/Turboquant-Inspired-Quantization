# Future Work

In this section, we're gonna see the future work for this project

## Research Directions

### Real-dataset evaluation (Pillar 5)

Extend the retrieval benchmark beyond normalized-SIFT cosine/IP to additional
real embedding distributions (text embeddings, image features, multimodal vectors).
The benchmark already accepts `.npy` and `.fvecs` matrices; this repository
intentionally does not download or redistribute third-party data.

Canonical SIFT1M L2 evaluation requires changes to index construction,
ground-truth computation, and the search pipeline.

### Independent data-oblivious baselines (Pillar 5)

Implement and validate RaBitQ from its primary specification. RaBitQ is the most
natural comparison point: also data-oblivious, also rotation+scalar-quantization.
Avoid placeholder baselines or numbers transcribed from a paper.

### Quantization-objective mismatch (Pillars 2, 5)

TurboQuant achieves competitive MSE but lower recall than PQ/OPQ at matched bit
budgets. Investigating the relationship between MSE-minimizing quantization and
inner-product retrieval objectives could clarify when data-oblivious methods are
expected to perform well.

### Native-kernel compact search (Pillar 5)

The compact search uses vectorized PyTorch operations (substantially faster than
the original coordinate-loop reference). A native FAISS distance computer or GPU
kernel is required for credible production latency claims. The current scan is
a PyTorch reference implementation and should not be interpreted as a portable
method-latency comparison against FAISS-native PQ/OPQ scans.

### Paper-scale reproduction

The most important fidelity gap is the unimplemented 1-bit QJL residual stage
and its unbiased inner-product estimator. Completing it is required before
describing a retrieval run as paper-faithful.

The Phase 9 sweep validates core components. Full reproduction requires the
paper's exact datasets, preprocessing, baselines, index settings, production
kernels, hardware disclosure, and named figure/table protocols. All generated
reports explicitly use the term "component reproduction."

### Additional distributions and dimensions (Pillars 1, 2)

Current experiments cover Gaussian, sparse, and normalized SIFT vectors at
dimensions 64-3072. Testing heavy-tailed, multi-modal, and clustered distributions
at very high dimensions (4096+) could further characterize concentration-of-measure
limits.
