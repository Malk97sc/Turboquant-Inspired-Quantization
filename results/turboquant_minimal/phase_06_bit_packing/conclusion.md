# Phase 6 Bit Packing -- Conclusion

- **Dimensions:** 127, 128, 129, 255, 256, 257, 511, 512, 513, 1023, 1024, 1025, 1535, 1536, 1537
- **Vectors per condition:** 256
- **Bitwidths:** 2, 4, 8
- **Reference storage:** uint8 logical codes and FP32 vectors
- **Validation:** exact pack/unpack roundtrip

## 1. Main Result

Bit packing realizes the theoretical storage cost of the scalar codes without introducing any additional reconstruction error. Across all tested dimensions and bitwidths, the roundtrip check found 0 mismatched codes. The operation is therefore a lossless serialization layer placed after quantization, not another lossy stage.

Averaged across aligned and deliberately misaligned dimensions, 2-bit codes compress uint8 storage by 3.984x and 4-bit codes by 1.996x. The small gap from the ideal 4x and 2x ratios comes entirely from byte-boundary padding. Eight-bit packing remains exactly 1x relative to uint8 because each code already occupies one byte.

## 2. Representative Results

| Bitwidth | Dimension | Packed Bytes / Vector | Compression vs uint8 | Compression vs FP32 | Padding Overhead % | Pack us / vec | Unpack us / vec |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2-bit | 128 | 32 | 4.000 | 16.000 | 0.000 | 20.65 | 17.36 |
| 2-bit | 1536 | 384 | 4.000 | 16.000 | 0.000 | 47.07 | 28.94 |
| 2-bit | 1537 | 385 | 3.992 | 15.969 | 0.195 | 43.23 | 27.24 |
| 4-bit | 128 | 64 | 2.000 | 8.000 | 0.000 | 21.36 | 20.14 |
| 4-bit | 1536 | 768 | 2.000 | 8.000 | 0.000 | 61.40 | 40.14 |
| 4-bit | 1537 | 769 | 1.999 | 7.995 | 0.065 | 56.44 | 33.97 |
| 8-bit | 128 | 128 | 1.000 | 4.000 | 0.000 | 25.82 | 21.66 |
| 8-bit | 1536 | 1536 | 1.000 | 4.000 | 0.000 | 57.71 | 37.40 |
| 8-bit | 1537 | 1537 | 1.000 | 4.000 | 0.000 | 62.11 | 39.81 |

## 3. Figure Analysis

### Compression ratio

![Compression ratio](figures/figure_01_compression_ratio.png)

The nearly horizontal 4x, 2x, and 1x bands show that compression is governed by bitwidth rather than vector dimension. The only visible departures occur in the small, misaligned dimensions, where rounding to a whole byte is a larger fraction of the payload. At d = 1536, which is divisible by every tested packing boundary, the exact ratios are 4x, 2x, and 1x against uint8, or 16x, 8x, and 4x against FP32.

### Padding overhead

![Padding overhead](figures/figure_02_padding_overhead.png)

Padding has the expected sawtooth pattern: aligned dimensions fall to zero, and nearby dimensions pay for the final partial byte. The maximum observed overhead is 2.326% at 2 bits and 0.787% at 4 bits; 8-bit codes require no padding. The envelope decreases with dimension because at most one byte is added while the useful payload grows linearly.

### Packed bytes per vector

![Packed bytes](figures/figure_03_packed_bytes.png)

All three curves are linear, with slopes of approximately 0.25, 0.5, and 1 byte per dimension. At d = 1536 this yields 384, 768, and 1536 bytes per vector. The plot verifies that physical storage scales as ceil(d * bits / 8), including the expected single-byte steps at boundary crossings.

### Pack and unpack latency

![Packing latency](figures/figure_04_latency.png)

Latency grows with vector length, but the local variations between neighboring dimensions show that this Python/NumPy microbenchmark is noisy and should not be read as a precise complexity fit. Across all dimensions, mean pack latency is 29.23, 34.42, and 41.58 us per vector for 2, 4, and 8 bits; mean unpack latency is 21.36, 24.73, and 30.26 us. Unpacking is generally faster than packing in this implementation.

## 4. Practical Interpretation

The results close the gap between logical and physical compression. A 4-bit tensor stored naively in uint8 does not consume four bits per code; it consumes eight. Packing is therefore required to realize the 8x payload reduction relative to FP32 promised by 4-bit quantization. For common embedding dimensions such as 128 and 1536, no padding penalty is paid at 2 or 4 bits.

## 5. Limitations

- The latency measurements cover the Python/NumPy implementation and are not representative of a vectorized C++, SIMD, or GPU kernel.
- Reported compression ratios cover the code payload only; container headers, shape metadata, alignment, and index structures are excluded.
- Packing was benchmarked independently of quantization, disk I/O, and search, so the values are not end-to-end serving latencies.
- Five timing repetitions are sufficient for an implementation check but not for hardware-level performance claims.

## 6. Key Findings

1. Packing is exactly lossless for every tested condition.
2. Aligned 2-bit and 4-bit vectors achieve the theoretical 4x and 2x savings against uint8 storage.
3. Padding is bounded by the final partial byte and becomes negligible as dimension increases.
4. Physical size grows linearly with dimension at the expected bit-dependent slope.
5. The current implementation is suitable as a correctness baseline; optimized kernels are required before drawing production latency conclusions.

## 7. Conclusion

Phase 6 demonstrates that TurboQuant's logical codes can be converted into their intended physical representation with exact recovery and predictable storage. The storage result is strong and dimension-stable; the latency result is preliminary and implementation-dependent. This distinction is important: the experiment validates the format and its space savings, while leaving kernel optimization to the serving layer.

*Generated on 2026-07-13T11:26:00.114443. Reproducible via `uv run experiments/08_bit_packing.py`.*
