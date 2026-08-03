# ADR 0001: Shared numerical primitives

Status: accepted

The minimal and paper-oriented packages both require rotation, scalar-quantizer interfaces,
normalization, datasets, and distance functions. These primitives live in `common` so neither
implementation tier depends on the other. Compatibility modules preserve existing import paths.

The random orthogonal transform uses Gaussian QR decomposition followed by diagonal sign
correction. This produces the Haar `O(d)` distribution assumed by the theory documents.
