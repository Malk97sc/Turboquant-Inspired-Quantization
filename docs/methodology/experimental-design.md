# Experimental Design

## Five-Pillar Structure

The project is organized around five research pillars, each addressing a distinct
scientific question:

| Pillar | Question | Experiments |
|--------|----------|-------------|
| 1. Mathematical Foundations | Why do random rotations enable effective scalar quantization? | 01, 03, 05 |
| 2. Quantization Study | How does quantizer choice affect distortion? | 02, 04, 09 |
| 3. Component Ablations | Which design choices actually matter? | 06, 07, 09, 11 |
| 4. Physical Compression | What is the actual storage cost? | 08 |
| 5. Retrieval Evaluation | Is the quantized representation useful for search? | 10 |

## Experimental Protocol

All experiments follow a consistent protocol:

- **Multi-seed statistics:** Multiple independent random seeds with mean, standard
  deviation, standard error, and 95% confidence intervals.
- **Deterministic configuration:** Fixed seeds, documented parameters, reproducible
  random number generation.
- **Result persistence:** JSON/JSONL/CSV output with timestamps, environment metadata,
  and SHA-256 checksums for external data.
- **Consistent metrics:** MSE, cosine similarity, relative L2 error, code utilization,
  and retrieval recall.

For Phase 8, the protocol also records canonical SIFT input checksums and uses
an explicit PQ/OPQ training requirement of `M * 2**bits * 39`. The retrieval
pipeline is stage-1-only: it excludes the paper's QJL residual stage and
unbiased inner-product estimator.

## Experiment Runners

Each experiment has a numbered runner script in `experiments/`:

```bash
uv run experiments/01_rotation_analysis.py
uv run experiments/02_bitwidth_study.py
# ... through experiment 11
```

All runners accept `--output-dir` for custom output paths and validate arguments
consistently.

See [Running Experiments](../reproduction/experiments.md) for detailed instructions.
