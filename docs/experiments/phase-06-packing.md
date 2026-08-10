# Phase 6 -- Bit Packing

## Purpose

Translate nominal quantization rate into actual packed storage and isolate the
cost of byte-alignment padding.

## Research Question

What physical storage reduction does bit packing deliver at 2, 4, and 8 bits
per coordinate, and how much overhead appears for misaligned dimensions?

## Methodology Summary

The experiment packs quantized code arrays into byte-aligned storage, checks
exact roundtrip recovery, and records packed size plus pack or unpack latency
over aligned and deliberately misaligned dimensions.

## Protocol

- 256 vectors per condition
- dimensions `127, 128, 129, 255, 256, 257, 511, 512, 513, 1023, 1024, 1025, 1535, 1536, 1537`
- bitwidths `2, 4, 8`

## Authoritative Result

`results/turboquant_inspired/phase_06_bit_packing/conclusion.md`

## What This Experiment Establishes

- Packing is lossless in every tested condition: zero roundtrip code errors.
- Aligned dimensions achieve the exact expected savings: 4x versus uint8 at
  2 bits and 2x at 4 bits.
- Padding overhead is small and confined to the final partial byte; it shrinks
  with dimension and disappears at aligned sizes.
- The measured latency curves describe the current Python/NumPy
  implementation, not a fitted hardware-scaling law.

## Limitations

- The experiment measures packed payload only, not container metadata or file
  system overhead.
- It does not evaluate production-native implementations.
- Reconstruction quality is unaffected by design and is therefore not a target
  metric here.

## Representative Figure

![Phase 6 compression ratio versus dimension](../assets/figures/phase-06-compression-ratio.png)

The x-axis is dimension and the y-axis is compression ratio versus `uint8`
storage. At aligned dimensions, 2-bit and 4-bit packing hit the expected `4x`
and `2x` savings almost exactly; the small deviations at unaligned sizes are
padding effects rather than packing errors.

## Artifacts

`results/turboquant_inspired/phase_06_bit_packing/`
