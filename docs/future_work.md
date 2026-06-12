# Future Work

## Phase 3: Dimension Scaling

Evaluate how reconstruction quality, code utilization, and distortion trends change as the embedding dimension increases. This phase should test whether the observed rate-distortion behavior remains stable under larger-dimensional inputs.

## Phase 4: Lloyd-Max Quantization

Replace uniform quantization with Lloyd-Max optimized bins and compare the resulting distortion, utilization, and compression behavior. This will quantify the gain from non-uniform scalar quantization.

## Phase 5: Gaussianity Analysis

Measure how closely the rotated coordinates follow a Gaussian distribution across dimensions and datasets. This analysis should connect the empirical concentration behavior to the assumptions underlying classical quantization theory.

## Phase 6: Bit Packing

Implement compact bit-level packing for quantized codes and measure the practical storage overhead. This phase should separate theoretical compression ratio from realized serialization efficiency.

## Phase 7: TurboQuant Reproduction

Reproduce the full TurboQuant pipeline under the same evaluation protocol and compare the minimal implementation against the original design. The focus should be on fidelity, efficiency, and parameter sensitivity.

## Phase 8: FAISS Evaluation

Integrate the quantized representation with FAISS-based nearest-neighbor search and evaluate retrieval quality, latency, and memory tradeoffs. This phase should test downstream utility rather than reconstruction alone.

## Phase 9: Paper Reproduction

Recreate the main experimental claims from the TurboQuant paper under controlled conditions. This should serve as the final validation step for both implementation correctness and empirical consistency.
