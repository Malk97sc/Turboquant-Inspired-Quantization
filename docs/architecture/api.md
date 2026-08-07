# API Reference

See the [full API reference](../api.md) for complete interfaces.

## turboquant_minimal

```python
from turboquant_minimal import MinTurboQuant, MinTurboQuantIndex, UniformQuantizer

codec = MinTurboQuant(dim=128, n_bits=4, seed=42)
index = MinTurboQuantIndex(codec)
index.add(torch.randn(1_000, 128))
scores, labels = index.search(torch.randn(10, 128), k=10)
```

**MinTurboQuant:** Encodes/decodes vectors with normalization, Haar rotation, and
scalar quantization.

**MinTurboQuantIndex:** Compact exact search over quantized codes via asymmetric
inner product. Does not materialize a decoded FP32 database.

**UniformQuantizer:** 1--8 bit uniform quantizer with configurable range and
nearest-level assignment.

## turboquant_paper

```python
from turboquant_paper.codec import TurboQuantCodec

codec = TurboQuantCodec.turboquant(dim=128, bits=4, rotation_seed=42)
```

Factory methods: `uniform()`, `lloyd_max()`, `turboquant()`.

**TurboQuantCodec:** Configurable codec with selectable scalar quantizers and
Haar rotation.

**TurboQuantPlusCodec:** Adds fitted global norm calibration.

**LloydMaxQuantizer:** Gaussian-grid and weighted-sample fitting with convergence
recording.

**TurboQuantPackedIndex:** Compact index with packed codes, shared rotation, and
asymmetric inner-product search (requires `benchmarks` dependency group).

## common

Key utilities: bit packing, statistics with confidence intervals, deterministic
dataset generation, vectorized distance computation, publication-style plotting,
evidence-based conclusion generation.
