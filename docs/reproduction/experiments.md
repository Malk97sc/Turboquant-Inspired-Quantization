# Running Experiments

## All Experiments

Each experiment can be run with default parameters:

```bash
uv run experiments/01_rotation_analysis.py
uv run experiments/02_bitwidth_study.py
uv run experiments/03_dimension_scaling.py
uv run experiments/04_quantizer_comparison.py
uv run experiments/05_gaussianity_analysis.py
uv run experiments/06_rotation_ablation.py
uv run experiments/07_codebook_utilization.py
uv run experiments/08_bit_packing.py
uv run experiments/09_turboquant_reproduction.py
```

## Retrieval Benchmark

Requires the `benchmarks` dependency group and local SIFT data:

```bash
uv sync --frozen --group dev --group benchmarks
uv run --group benchmarks experiments/10_faiss_evaluation.py \
  --database-path data/sift_base.fvecs \
  --queries-path data/sift_query.fvecs \
  --run-name my_run
```

## Component Reproduction

```bash
uv run experiments/11_paper_reproduction.py \
  --dataset-path data/sift_base.fvecs \
  --run-name component_sweep
```

## Custom Output

All runners accept `--output-dir` for custom output paths:

```bash
uv run experiments/01_rotation_analysis.py --output-dir my_results/
```

## Parameters

Use `--help` to see available parameters for each experiment:

```bash
uv run experiments/01_rotation_analysis.py --help
```

Common parameters: `--dims`, `--bits`, `--n`, `--seed`, `--output-dir`.
