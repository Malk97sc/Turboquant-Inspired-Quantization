# Research Questions

## Primary Question

How do TurboQuant's rotation, scalar quantization, and calibration mechanisms affect
distortion, compression, and vector-search performance across different data
distributions, dimensionalities, and bitrates?

This breaks down into sub-questions:

- Does random rotation produce approximately Gaussian coordinate distributions
  regardless of the original vector structure?
- How does scalar quantizer choice (uniform, Lloyd-Max, spherical-density) affect
  the rate-distortion trade-off?
- Which components (rotation, calibration, norm correction) contribute to
  reconstruction quality?
- How does the compressed representation behave in a retrieval setting?

## Secondary Question

Under what conditions does the data-oblivious TurboQuant approach provide advantages
or disadvantages relative to established data-dependent baselines such as PQ and OPQ?

This question acknowledges that data-dependent methods can exploit dataset-specific
structure, while data-oblivious methods trade training cost for statistical
predictability. The project evaluates both sides honestly.

## Experimental Approach

Each research question maps to specific experiments. See the
[Experiments Overview](../experiments/overview.md) for the full mapping.
