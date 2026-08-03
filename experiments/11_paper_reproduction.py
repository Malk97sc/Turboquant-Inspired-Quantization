from __future__ import annotations

import argparse
import logging
from collections import defaultdict
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import TypedDict

import torch

from common.cli import create_experiment_parser, positive_int
from common.datasets import load_vector_matrix
from common.io import file_sha256, save_experiment_results
from common.metrics import mean_cosine_similarity, mse
from common.statistics import DistributionStats, compute_distribution_stats
from common.utils import normalize_vectors
from turboquant_paper.codec import TurboQuantCodec

LOGGER = logging.getLogger("turboquant.paper_reproduction")
METHODS: dict[str, Callable[..., TurboQuantCodec]] = {
    "uniform": TurboQuantCodec.uniform,
    "gaussian_lloyd_max": TurboQuantCodec.lloyd_max,
    "turboquant_beta": TurboQuantCodec.turboquant,
}


class ReproductionRun(TypedDict):
    method: str
    dimension: int
    bits: int
    seed: int
    mse: float
    cosine_similarity: float


class ReproductionSummary(TypedDict):
    method: str
    dimension: int
    bits: int
    mse: DistributionStats
    cosine_similarity: DistributionStats


def _synthetic_vectors(count: int, dimension: int, seed: int) -> torch.Tensor:
    generator = torch.Generator().manual_seed(seed)
    return normalize_vectors(torch.randn(count, dimension, generator=generator))


def _evaluate_configuration(
    vectors: torch.Tensor,
    *,
    bits: int,
    seed: int,
) -> list[ReproductionRun]:
    dimension = vectors.shape[1]
    runs: list[ReproductionRun] = []
    for method, builder in METHODS.items():
        codec = builder(dim=dimension, bits=bits, rotation_seed=seed)
        reconstructed = codec.reconstruct(vectors).reconstructed
        runs.append(
            ReproductionRun(
                method=method,
                dimension=dimension,
                bits=bits,
                seed=seed,
                mse=mse(vectors, reconstructed),
                cosine_similarity=mean_cosine_similarity(vectors, reconstructed),
            )
        )
    return runs


def summarize_runs(runs: Sequence[ReproductionRun]) -> list[ReproductionSummary]:
    grouped: dict[tuple[str, int, int], list[ReproductionRun]] = defaultdict(list)
    for run in runs:
        grouped[(run["method"], run["dimension"], run["bits"])].append(run)

    summaries: list[ReproductionSummary] = []
    for (method, dimension, bits), group in sorted(grouped.items()):
        summaries.append(
            ReproductionSummary(
                method=method,
                dimension=dimension,
                bits=bits,
                mse=compute_distribution_stats([run["mse"] for run in group]),
                cosine_similarity=compute_distribution_stats(
                    [run["cosine_similarity"] for run in group]
                ),
            )
        )
    return summaries


def _write_report(
    output_path: Path,
    summaries: Sequence[ReproductionSummary],
    *,
    dataset_kind: str,
    seeds: Sequence[int],
) -> None:
    lines = [
        "# Phase 9 Component Reproduction Report",
        "",
        f"Dataset: {dataset_kind}",
        f"Seeds: {', '.join(map(str, seeds))}",
        "",
        "| Method | Dimension | Bits | MSE mean | MSE 95% CI | Cosine mean |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for summary in summaries:
        error = summary["mse"]
        cosine = summary["cosine_similarity"]
        lines.append(
            f"| {summary['method']} | {summary['dimension']} | {summary['bits']} | "
            f"{error['mean']:.6e} | [{error['ci95_low']:.6e}, "
            f"{error['ci95_high']:.6e}] | {cosine['mean']:.6f} |"
        )
    lines.extend(
        [
            "",
            "## Scope",
            "",
            "This experiment reproduces the repository's implemented scalar-quantization ",
            "components under a controlled multi-seed protocol. It does not claim a full ",
            "paper reproduction: RaBitQ, the paper's production asymmetric-distance kernel, ",
            "and published large-scale datasets remain outside the implemented comparison. ",
            "Use `--dataset-path` to run the same protocol on locally obtained real vectors.",
            "",
        ]
    )
    (output_path / "reproduction_report.md").write_text("\n".join(lines), encoding="utf-8")


def run_experiment(
    *,
    dimensions: Sequence[int] = (128, 256),
    bitwidths: Sequence[int] = (2, 4),
    seeds: Sequence[int] = (40, 41, 42),
    vectors_per_run: int = 512,
    dataset_path: Path | None = None,
    output_dir: Path = Path("results"),
) -> tuple[list[ReproductionSummary], list[ReproductionRun], Path]:
    if not dimensions or not bitwidths or not seeds:
        raise ValueError("dimensions, bitwidths, and seeds must not be empty")
    if len(set(dimensions)) != len(dimensions):
        raise ValueError("dimensions must be unique")
    if len(set(bitwidths)) != len(bitwidths):
        raise ValueError("bitwidths must be unique")
    if len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be unique")
    if vectors_per_run <= 0:
        raise ValueError("vectors_per_run must be positive")

    real_vectors = None
    dataset_kind = "synthetic_normalized_gaussian"
    if dataset_path is not None:
        real_vectors = torch.from_numpy(load_vector_matrix(dataset_path, limit=vectors_per_run))
        dimensions = (real_vectors.shape[1],)
        dataset_kind = f"real:{dataset_path.name}"

    runs: list[ReproductionRun] = []
    for dimension in dimensions:
        if dimension <= 1:
            raise ValueError("dimensions must be greater than one")
        for seed in seeds:
            vectors = (
                normalize_vectors(real_vectors)
                if real_vectors is not None
                else _synthetic_vectors(vectors_per_run, dimension, seed)
            )
            for bits in bitwidths:
                LOGGER.info("dimension=%d bits=%d seed=%d", dimension, bits, seed)
                runs.extend(_evaluate_configuration(vectors, bits=bits, seed=seed))

    summaries = summarize_runs(runs)
    output_path = output_dir / "turboquant_minimal" / "phase_09_component_reproduction"
    metadata = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "dataset": dataset_kind,
        "dataset_source": (
            None
            if dataset_path is None
            else {"path": str(dataset_path), "sha256": file_sha256(dataset_path)}
        ),
        "dimensions": list(dimensions),
        "bitwidths": list(bitwidths),
        "seeds": list(seeds),
        "vectors_per_run": vectors_per_run,
        "scope": "implemented scalar-quantization components; not a full paper reproduction",
        "results": summaries,
    }
    save_experiment_results(output_path, runs, metadata)
    _write_report(output_path, summaries, dataset_kind=dataset_kind, seeds=seeds)
    LOGGER.info("results saved to %s", output_path)
    return summaries, runs, output_path


def _parse_args() -> argparse.Namespace:
    parser = create_experiment_parser("Controlled TurboQuant component reproduction")
    parser.add_argument("--dims", nargs="+", type=positive_int, default=[128, 256])
    parser.add_argument("--bits", nargs="+", type=positive_int, default=[2, 4])
    parser.add_argument("--seeds", nargs="+", type=int, default=[40, 41, 42])
    parser.add_argument("--vectors", type=positive_int, default=512)
    parser.add_argument("--dataset-path", type=Path)
    return parser.parse_args()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    arguments = _parse_args()
    run_experiment(
        dimensions=arguments.dims,
        bitwidths=arguments.bits,
        seeds=arguments.seeds,
        vectors_per_run=arguments.vectors,
        dataset_path=arguments.dataset_path,
        output_dir=arguments.output_dir,
    )
