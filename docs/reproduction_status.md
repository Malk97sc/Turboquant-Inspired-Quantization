# Reproduction Status

The repository implements and tests the mathematical components needed for its current experiments:

- sign-corrected Gaussian QR sampling from Haar `O(d)`;
- uniform, Gaussian Lloyd–Max, and spherical-density scalar quantization;
- global norm calibration;
- physical bit packing;
- direct asymmetric inner products over quantized coordinates;
- rate-matched PQ/OPQ/TurboQuant benchmark configuration;
- multi-seed uncertainty summaries and local real-dataset loading.

It does not claim reproduction of the paper’s large-scale tables or figures. RaBitQ, exact published
dataset protocols, specialized production kernels, and paper-scale hardware measurements remain
unimplemented. `experiments/11_paper_reproduction.py` therefore labels its output as a component
reproduction and never inserts expected or fabricated values.

## Historical uniform-baseline artifacts

Preserved Phase 1–5 and Phase 7 artifacts that use the uniform baseline predate the correction from
floor assignment to nearest-reconstruction-level assignment. Their measured files remain unchanged
for provenance and do not describe the corrected implementation. Affected runners write new output
directories ending in `_nearest`; those experiments must be rerun before their historical numerical
comparisons are updated.
