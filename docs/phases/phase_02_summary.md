# Phase 2 Summary

Phase 2 evaluated TurboQuant Minimal under a bitwidth sweep at 1536 dimensions using a fixed dataset of 1000 normalized random vectors. Bitwidths of 2, 3, 4, 5, 6, and 8 were tested with the same input set to isolate the effect of quantization precision.

The results show a monotonic improvement in cosine similarity and a monotonic reduction in MSE as bitwidth increases. Distortion falls rapidly, with each additional bit producing roughly a 4x reduction in MSE. Reconstruction quality becomes very high by 5 bits, which appears to be a strong operating point for the current setup.

Code utilization declines at higher bitwidths, which is consistent with random rotation making coordinates more Gaussian and concentrating probability mass near zero. The metrics are stable across runs, indicating that the observed rate-distortion behavior is robust.

Overall, the study supports the theoretical expectation that TurboQuant follows classical quantization behavior and provides a clear empirical basis for choosing a low-bit operating regime.
