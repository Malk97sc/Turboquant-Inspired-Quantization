# Phase 6: Bit Packing

## Conclusion

Bit packing converts quantized code vectors from one-byte logical storage into compact byte streams whose size is determined by the bitwidth and the vector length.

The experiment shows that 2-bit packing approaches a 4x reduction relative to uint8 storage, 4-bit packing approaches 2x, and 8-bit packing is effectively neutral because it already matches a byte per code.

Padding overhead only appears when the number of codes per vector does not align with the packing boundary. That overhead is small but measurable at dimensions such as 127, 129, and 1537.

### Representative Dimensions

| Bitwidth | Dimension | Packed Bytes / Vector | Compression vs uint8 | Padding Overhead % | Pack us / vec | Unpack us / vec |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2-bit | 128 | 32 | 4.000 | 0.000 | 20.65 | 17.36 |
| 2-bit | 1536 | 384 | 4.000 | 0.000 | 47.07 | 28.94 |
| 2-bit | 1537 | 385 | 3.992 | 0.195 | 43.23 | 27.24 |
| 4-bit | 128 | 64 | 2.000 | 0.000 | 21.36 | 20.14 |
| 4-bit | 1536 | 768 | 2.000 | 0.000 | 61.40 | 40.14 |
| 4-bit | 1537 | 769 | 1.999 | 0.065 | 56.44 | 33.97 |
| 8-bit | 128 | 128 | 1.000 | 0.000 | 25.82 | 21.66 |
| 8-bit | 1536 | 1536 | 1.000 | 0.000 | 57.71 | 37.40 |
| 8-bit | 1537 | 1537 | 1.000 | 0.000 | 62.11 | 39.81 |

The roundtrip check confirmed exact reconstruction of the packed code vectors, so the measured savings come only from byte-level serialization, not from any lossy approximation.

*Generated on 2026-07-12T18:37:03.161846. Reproducible via `uv run experiments/08_bit_packing.py`.*
