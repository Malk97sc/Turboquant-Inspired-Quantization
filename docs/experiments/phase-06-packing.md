# Phase 6 -- Bit Packing

**Question:** What is the actual storage reduction from bit packing, accounting
for padding overhead?

**Pillar:** 4 -- Physical Compression

## Method

Pack quantized codes into compact byte arrays at 2, 4, and 8 bits per coordinate
across dimensions 127--1537 (including deliberately misaligned dimensions 127,
129, 255, 257, etc.) to measure padding overhead. Validate exact roundtrip.

**Configuration:** 256 vectors per condition, bitwidths [2, 4, 8], dimensions
spanning aligned and unaligned cases.

## Key Findings

- Roundtrip validation: 0 mismatched codes across all conditions. Packing is an
  exact lossless serialization layer.
- 2-bit packing: 3.984x average compression vs uint8 (ideal: 4x). Aligned
  dimensions achieve exact 4x.
- 4-bit packing: 1.996x average compression vs uint8 (ideal: 2x). Aligned
  dimensions achieve exact 2x.
- 8-bit packing: exactly 1x vs uint8 (neutral).
- Padding overhead is bounded by the final partial byte: at most 2.3% for 2-bit
  and 0.8% for 4-bit across tested dimensions. Overhead decreases as dimension
  increases.
- Latency scales linearly with dimension but is Python/NumPy implementation
  specific and not representative of optimized kernels.

## Interpretation

Bit packing realizes the theoretical storage reduction from logical quantization.
At aligned dimensions (128, 256, 512, 1024, 1536), the full 4x (2-bit) and 2x
(4-bit) savings are achieved with zero padding overhead. The packing layer is
lossless: it affects storage format only, not reconstruction quality.

## Detailed Report

Detailed report at `results/turboquant_minimal/phase_06_bit_packing/conclusion.md`

## Artifacts

`results/turboquant_minimal/phase_06_bit_packing/`
