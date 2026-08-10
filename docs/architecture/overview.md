# Architecture Overview

## Package Structure

```
src/
├── common/                 # Shared utilities
│   ├── bit_packing.py      # Code packing/unpacking
│   ├── distances.py        # Vectorized inner-product computation
│   ├── metrics.py          # MSE, cosine similarity, etc.
│   ├── quantization.py     # ScalarQuantizer base and UniformQuantizer
│   ├── optimized_uniform.py # Optimized-range uniform quantizer
│   ├── rotation.py         # Haar-uniform random rotation
│   ├── statistics.py       # Multi-seed statistics and confidence intervals
│   ├── datasets.py         # Synthetic data generation and file loading
│   ├── retrieval.py        # Rate-matched benchmark types and summaries
│   ├── faiss_evaluation.py # FAISS index construction and search
│   ├── reporting.py        # Evidence-based conclusion generation
│   ├── environment.py      # System metadata and resource measurement
│   ├── io.py               # JSON result persistence
│   ├── cli.py              # Argument parsing and validation
│   └── plotting/           # Per-experiment figure generation
│
├── turboquant_minimal/     # Educational implementation
│   ├── codec.py            # MinTurboQuant: encode/decode
│   ├── index.py            # MinTurboQuantIndex: compact exact search
│   ├── quantizer.py        # UniformQuantizer
│   └── rotation.py         # RandomRotation
│
└── turboquant_paper/       # Paper-oriented implementation
    ├── codec.py            # TurboQuantCodec, TurboQuantPlusCodec
    ├── index.py            # TurboQuantIndex
    ├── faiss_index.py      # TurboQuantFaissIndex, TurboQuantPackedIndex
    ├── quantizer.py        # Factory methods for scalar quantizers
    ├── lloyd_max.py        # LloydMaxQuantizer with Gaussian grid fitting
    ├── calibration.py      # Global norm calibration
    ├── rotation.py         # RandomRotation
    ├── renorm.py           # Vector normalization utilities
    └── beta_distribution.py # Spherical-coordinate density
```

## Design Principles

- **Minimal:** `turboquant_minimal` has no dependencies beyond PyTorch and provides
  a compact educational API.
- **Paper-oriented:** `turboquant_paper` implements the repository's selected
  paper-inspired components, including the spherical-density quantizer and
  calibration pipeline.
- **Shared:** `common` provides utilities used by both packages and experiments.
