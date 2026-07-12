# Phase 6: Bit Packing

## Introduction

Phase 6 moves from logical quantization to physical serialization. The goal is
to measure how much space is actually saved when quantized codes are packed
into byte streams and to quantify the small padding cost that appears when
vector lengths do not align with the packing boundary.

This phase is implementation-oriented. It does not change the quantizer or the
codec; it evaluates the storage layer that sits underneath the quantized code
representation.

## Experimental Setup

### Parameters

- Dimensions: 127, 128, 129, 255, 256, 257, 511, 512, 513, 1023, 1024, 1025,
  1535, 1536, 1537
- Bitwidths: 2, 4, 8
- Vectors per dimension: 256
- Packing format: little-endian bit stream

### Protocol

1. Generate valid code tensors with values in the correct bit range.
2. Pack each vector into a byte stream.
3. Unpack the byte stream and verify exact roundtrip recovery.
4. Measure byte size, compression ratio, padding overhead, and pack/unpack
   latency.

### Metrics

- Packed bytes per vector
- Compression ratio versus `uint8` storage
- Padding overhead
- Pack latency
- Unpack latency
- Roundtrip errors

## Results

### Aggregate Summary

| Bitwidth | Avg Compression vs `uint8` | Max Padding Overhead % | Avg Pack Latency (us) | Avg Unpack Latency (us) |
| --- | ---: | ---: | ---: | ---: |
| 2 | 3.984x | 2.326 | 29.23 | 21.36 |
| 4 | 1.996x | 0.787 | 34.42 | 24.73 |
| 8 | 1.000x | 0.000 | 41.58 | 30.26 |

### Representative Cases

| Bitwidth | Dimension | Compression vs `uint8` | Padding Overhead % | Pack Latency (us) | Unpack Latency (us) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 | 128 | 4.000x | 0.000 | 20.65 | 17.36 |
| 2 | 1536 | 4.000x | 0.000 | 47.07 | 28.94 |
| 2 | 1537 | 3.992x | 0.195 | 43.23 | 27.24 |
| 4 | 128 | 2.000x | 0.000 | 21.36 | 20.14 |
| 4 | 1536 | 2.000x | 0.000 | 61.40 | 40.14 |
| 4 | 1537 | 1.999x | 0.065 | 56.44 | 33.97 |
| 8 | 128 | 1.000x | 0.000 | 25.82 | 21.66 |
| 8 | 1536 | 1.000x | 0.000 | 57.71 | 37.40 |
| 8 | 1537 | 1.000x | 0.000 | 62.11 | 39.81 |

## Key Observations

- 2-bit packing reaches almost exactly 4x compression against `uint8` storage.
- 4-bit packing reaches almost exactly 2x compression against `uint8` storage.
- 8-bit packing provides no size reduction, which is expected because each code
  already occupies one byte.
- Padding overhead only appears on dimensions that are not aligned to the
  packing boundary.
- Roundtrip validation produced zero errors for all tested dimensions and
  bitwidths.

## Conclusion

Phase 6 confirms that bit packing is a clean, lossless storage optimization.
The practical savings are governed by bitwidth and vector length, while the
implementation overhead is small enough to keep the packed representation
usable in the full TurboQuant pipeline.
