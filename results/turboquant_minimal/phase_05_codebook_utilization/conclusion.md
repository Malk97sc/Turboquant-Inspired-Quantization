# Phase 5: Codebook Utilization Study

## Conclusion

The codebook utilization study measures how much of the scalar quantizer is actually used under different source models and with or without random rotation.

At the reference dimension of 1536, the Gaussian source is already close to the entropy limit of the quantizer, so rotation changes the code distribution only marginally. The sparse source behaves differently: without rotation, the code distribution is more concentrated, while rotation spreads mass across the codebook and raises entropy, occupancy, and effective utilization.

### 4-Bit Summary

| Source | Method | Entropy (bits) | Mean Unique Codes | Mean Utilization | Quantization Efficiency |
| --- | --- | ---: | ---: | ---: | ---: |
| Gaussian | No rotation | 2.971 | 13.49 | 0.843 | 0.743 |
| Gaussian | Rotation | 2.971 | 13.49 | 0.843 | 0.743 |
| Sparse | No rotation | 0.243 | 12.35 | 0.772 | 0.061 |
| Sparse | Rotation | 2.971 | 13.46 | 0.842 | 0.743 |

The main takeaway is that entropy and effective utilization are source dependent. Gaussian inputs already match the uniform scalar quantizer fairly well, while structured sparse inputs benefit from rotation because it makes the code distribution more balanced.

*Generated on 2026-07-12T18:26:05.095675. Reproducible via `uv run experiments/07_codebook_utilization.py`.*
