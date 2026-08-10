# Compression Results

## Bit Packing

Physical bit packing of quantized codes achieves (Phase 6):

| Bitwidth | Compression vs FP32 | Compression vs uint8 | Padding |
|----------|-------------------|---------------------|---------|
| 2-bit | 16x | 4x (3.984x avg) | At unaligned dimensions |
| 4-bit | 8x | 2x (1.996x avg) | At unaligned dimensions |
| 8-bit | 4x | 1x (neutral) | None |

The small gap from ideal ratios (3.984x vs 4.000x, 1.996x vs 2.000x) comes
entirely from byte-boundary padding at deliberately misaligned dimensions.
Aligned dimensions (128, 256, 512, 1024, 1536) achieve exact theoretical
ratios with zero overhead.

![Phase 6 compression ratio versus dimension](../assets/figures/phase-06-compression-ratio.png)

## Storage Example

128-dimensional vectors at 4 bits/coord:

| Format | Bytes/vector | Relative |
|--------|-------------|----------|
| FP32 | 512 | 1x |
| uint8 codes | 128 | 4x |
| Packed 4-bit | 64 | 8x |

## Overhead

Padding overhead is bounded by the final partial byte. Maximum observed
overhead across tested dimensions (127--1537): 2.33% for 2-bit, 0.79% for
4-bit. Overhead decreases as dimension increases because at most one extra
byte is added while the payload grows linearly. At all common embedding
dimensions (128, 256, 512, 768, 1024, 1536), padding overhead is exactly
zero at 2 and 4 bits.

![Phase 6 padding overhead versus dimension](../assets/figures/phase-06-padding-overhead.png)

## Roundtrip Correctness

Bit packing is exactly lossless: 0 mismatched codes across all tested
dimensions, bitwidths, and vectors. The packing layer is a pure
serialization transformation with no effect on reconstruction quality.

## Latency

Python/NumPy reference implementation latency generally increases with vector
dimension; no parametric scaling law was fitted. Mean pack latency:
29--42 us/vector. Mean unpack latency: 21--30 us/vector. These measurements are
implementation-specific and not representative of optimized C++/SIMD/GPU
kernels.

Detailed report at `results/turboquant_inspired/phase_06_bit_packing/conclusion.md`
