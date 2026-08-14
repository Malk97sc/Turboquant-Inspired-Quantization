from __future__ import annotations

import argparse
import csv
import json
import logging
import math
import sys
from collections import defaultdict
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from typing import TypedDict, cast

import matplotlib.pyplot as plt
import torch

from common.cli import create_experiment_parser, positive_int
from common.datasets import deterministic_sample_indices, load_vector_matrix, vector_matrix_shape
from common.environment import environment_metadata, process_peak_rss_bytes, process_rss_bytes
from common.io import file_sha256, save_experiment_results
from common.quantization import ScalarQuantizer
from common.statistics import (
    DistributionStats,
    compute_distribution_stats,
    summarize_code_distribution,
)
from common.utils import normalize_vectors
from turboquant_paper.calibration import fit_norm_correction_scale
from turboquant_paper.quantizer import (
    build_gaussian_lloyd_max_quantizer,
    build_turboquant_quantizer,
    build_uniform_quantizer,
)
from turboquant_paper.rotation import RandomRotation

LOGGER = logging.getLogger("turboquant.paper_reproduction")
DEFAULT_DIMENSIONS = [64, 128, 256, 512, 768]
DEFAULT_BITS = [1, 2, 3, 4, 6, 8]
DEFAULT_SEEDS = [40, 41, 42, 43, 44]
DATA_MODELS = ["gaussian", "sparse"]
METHODS = [
    "uniform_rotated",
    "gaussian_lloyd_max_rotated",
    "spherical_no_rotation",
    "spherical_rotated",
    "spherical_calibrated",
    "spherical_unit_renorm",
]


class ReproductionRun(TypedDict):
    dataset: str
    method: str
    dimension: int
    bits: int
    seed: int
    vectors: int
    calibration_vectors: int
    metrics: dict[str, float]


class ReproductionSummary(TypedDict):
    dataset: str
    method: str
    dimension: int
    bits: int
    metrics: dict[str, DistributionStats]


def _synthetic_vectors(count: int, dimension: int, seed: int, model: str) -> torch.Tensor:
    generator = torch.Generator().manual_seed(seed)
    if model == "gaussian":
        vectors = torch.randn(count, dimension, generator=generator)
    elif model == "sparse":
        active = max(4, int(round(math.sqrt(dimension))))
        vectors = torch.zeros(count, dimension)
        indices = torch.stack(
            [torch.randperm(dimension, generator=generator)[:active] for _ in range(count)]
        )
        values = torch.randn(count, active, generator=generator)
        vectors.scatter_(1, indices, values)
    else:
        raise ValueError(f"unsupported synthetic data model: {model}")
    return normalize_vectors(vectors)


def _coordinate_stats(values: torch.Tensor, dimension: int) -> dict[str, float]:
    flat = values.reshape(-1).to(dtype=torch.float64)
    mean = torch.mean(flat)
    std = torch.std(flat, correction=0)
    standardized = (flat - mean) / std.clamp_min(torch.finfo(torch.float64).eps)
    theoretical_std = 1.0 / math.sqrt(dimension)
    return {
        "coordinate_mean": float(mean.item()),
        "coordinate_std": float(std.item()),
        "coordinate_std_relative_error": float(abs(std.item() - theoretical_std) / theoretical_std),
        "coordinate_skewness": float(torch.mean(standardized**3).item()),
        "coordinate_excess_kurtosis": float(torch.mean(standardized**4).item() - 3.0),
    }


def _measure(
    originals: torch.Tensor,
    reconstructed: torch.Tensor,
    codes: torch.Tensor,
    *,
    bits: int,
    norm_scale: float,
    elapsed_ms: float,
    coordinates: torch.Tensor,
) -> dict[str, float]:
    errors = originals - reconstructed
    mse_value = float(torch.mean(errors**2).item())
    source_power = float(torch.mean(originals**2).item())
    original_norms = torch.linalg.vector_norm(originals, dim=1)
    reconstructed_norms = torch.linalg.vector_norm(reconstructed, dim=1)
    counts = torch.bincount(codes.reshape(-1).to(torch.int64), minlength=1 << bits).cpu().numpy()
    code_stats = summarize_code_distribution(counts, 1 << bits)
    metrics = {
        "mse": mse_value,
        "normalized_mse": mse_value / source_power,
        "cosine_similarity": float(
            torch.mean(
                torch.nn.functional.cosine_similarity(originals, reconstructed, dim=1)
            ).item()
        ),
        "relative_l2_error": float(
            (torch.linalg.vector_norm(errors) / torch.linalg.vector_norm(originals)).item()
        ),
        "reconstruction_norm": float(torch.mean(reconstructed_norms).item()),
        "mean_absolute_norm_error": float(
            torch.mean(torch.abs(reconstructed_norms - original_norms)).item()
        ),
        "code_entropy_bits": cast(float, code_stats["entropy_bits"]),
        "code_occupancy": cast(float, code_stats["code_occupancy"]),
        "code_efficiency": cast(float, code_stats["quantization_efficiency"]),
        "rate_distortion_scaled": float(mse_value * 2.0 ** (2 * bits)),
        "norm_scale": norm_scale,
        "evaluation_latency_ms": elapsed_ms,
        "process_rss_bytes": float(process_rss_bytes()),
        "process_peak_rss_bytes": float(process_peak_rss_bytes()),
    }
    metrics.update(_coordinate_stats(coordinates, originals.shape[1]))
    return metrics


def _evaluate_method(
    originals: torch.Tensor,
    coordinates: torch.Tensor,
    inverse: Callable[[torch.Tensor], torch.Tensor],
    *,
    bits: int,
    quantizer_kind: str,
    calibration_coordinates: torch.Tensor,
    calibration_originals: torch.Tensor,
    correction: str,
) -> tuple[torch.Tensor, torch.Tensor, float, float]:
    started = perf_counter()
    quantizer: ScalarQuantizer
    if quantizer_kind == "uniform":
        quantizer = build_uniform_quantizer(bits=bits, dims=originals.shape[1])
    elif quantizer_kind == "gaussian":
        quantizer = build_gaussian_lloyd_max_quantizer(bits=bits, dims=originals.shape[1])
    elif quantizer_kind == "spherical":
        quantizer = build_turboquant_quantizer(bits=bits, dims=originals.shape[1])
    else:
        raise ValueError(f"unsupported quantizer: {quantizer_kind}")

    codes = quantizer.encode(coordinates)
    reconstructed = inverse(quantizer.decode(codes))
    norm_scale = 1.0
    if correction == "calibrated":
        calibration_codes = quantizer.encode(calibration_coordinates)
        calibration_reconstructed = inverse(quantizer.decode(calibration_codes))
        norm_scale = fit_norm_correction_scale(calibration_originals, calibration_reconstructed)
        reconstructed = reconstructed * norm_scale
    elif correction == "unit_renorm":
        reconstructed = normalize_vectors(reconstructed)
    elif correction != "none":
        raise ValueError(f"unsupported correction: {correction}")
    return codes, reconstructed, norm_scale, (perf_counter() - started) * 1000.0


def _evaluate_configuration(
    vectors: torch.Tensor,
    calibration_vectors: torch.Tensor,
    *,
    dataset: str,
    bits: int,
    seed: int,
) -> list[ReproductionRun]:
    dimension = vectors.shape[1]
    rotation = RandomRotation(dim=dimension, seed=seed)
    rotated = rotation.apply(vectors)
    rotated_calibration = rotation.apply(calibration_vectors)
    specifications = {
        "uniform_rotated": (rotated, rotated_calibration, rotation.inverse, "uniform", "none"),
        "gaussian_lloyd_max_rotated": (
            rotated,
            rotated_calibration,
            rotation.inverse,
            "gaussian",
            "none",
        ),
        "spherical_no_rotation": (
            vectors,
            calibration_vectors,
            lambda value: value,
            "spherical",
            "none",
        ),
        "spherical_rotated": (rotated, rotated_calibration, rotation.inverse, "spherical", "none"),
        "spherical_calibrated": (
            rotated,
            rotated_calibration,
            rotation.inverse,
            "spherical",
            "calibrated",
        ),
        "spherical_unit_renorm": (
            rotated,
            rotated_calibration,
            rotation.inverse,
            "spherical",
            "unit_renorm",
        ),
    }
    runs: list[ReproductionRun] = []
    for method, (
        coordinates,
        calibration_coordinates,
        inverse,
        quantizer,
        correction,
    ) in specifications.items():
        codes, reconstructed, norm_scale, elapsed_ms = _evaluate_method(
            vectors,
            coordinates,
            inverse,
            bits=bits,
            quantizer_kind=quantizer,
            calibration_coordinates=calibration_coordinates,
            calibration_originals=calibration_vectors,
            correction=correction,
        )
        runs.append(
            ReproductionRun(
                dataset=dataset,
                method=method,
                dimension=dimension,
                bits=bits,
                seed=seed,
                vectors=vectors.shape[0],
                calibration_vectors=calibration_vectors.shape[0],
                metrics=_measure(
                    vectors,
                    reconstructed,
                    codes,
                    bits=bits,
                    norm_scale=norm_scale,
                    elapsed_ms=elapsed_ms,
                    coordinates=coordinates,
                ),
            )
        )
    return runs


def summarize_runs(runs: Sequence[ReproductionRun]) -> list[ReproductionSummary]:
    grouped: dict[tuple[str, str, int, int], list[ReproductionRun]] = defaultdict(list)
    for run in runs:
        grouped[(run["dataset"], run["method"], run["dimension"], run["bits"])].append(run)

    summaries: list[ReproductionSummary] = []
    for (dataset, method, dimension, bits), group in sorted(grouped.items()):
        metric_names = sorted(group[0]["metrics"])
        summaries.append(
            ReproductionSummary(
                dataset=dataset,
                method=method,
                dimension=dimension,
                bits=bits,
                metrics={
                    metric: compute_distribution_stats([run["metrics"][metric] for run in group])
                    for metric in metric_names
                },
            )
        )
    return summaries


def _append_jsonl(path: Path, run: ReproductionRun) -> None:
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(run, sort_keys=True) + "\n")


def _load_checkpoint(path: Path) -> list[ReproductionRun]:
    if not path.is_file():
        return []
    with path.open(encoding="utf-8") as file:
        return [cast(ReproductionRun, json.loads(line)) for line in file if line.strip()]


def _write_csv(
    output_path: Path, runs: Sequence[ReproductionRun], summaries: Sequence[ReproductionSummary]
) -> None:
    metric_names = sorted(runs[0]["metrics"])
    with (output_path / "raw_results.csv").open("w", encoding="utf-8", newline="") as file:
        fields = [
            "dataset",
            "method",
            "dimension",
            "bits",
            "seed",
            "vectors",
            "calibration_vectors",
            *metric_names,
        ]
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for run in runs:
            writer.writerow(
                {
                    "dataset": run["dataset"],
                    "method": run["method"],
                    "dimension": run["dimension"],
                    "bits": run["bits"],
                    "seed": run["seed"],
                    "vectors": run["vectors"],
                    "calibration_vectors": run["calibration_vectors"],
                    **run["metrics"],
                }
            )

    with (output_path / "summary.csv").open("w", encoding="utf-8", newline="") as file:
        fields = [
            "dataset",
            "method",
            "dimension",
            "bits",
            "metric",
            "count",
            "mean",
            "std",
            "standard_error",
            "ci95_low",
            "ci95_high",
            "median",
            "q25",
            "q75",
        ]
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for summary in summaries:
            for metric, stats in summary["metrics"].items():
                writer.writerow(
                    {
                        "dataset": summary["dataset"],
                        "method": summary["method"],
                        "dimension": summary["dimension"],
                        "bits": summary["bits"],
                        "metric": metric,
                        "count": stats["count"],
                        "mean": stats["mean"],
                        "std": stats["std"],
                        "standard_error": stats["standard_error"],
                        "ci95_low": stats["ci95_low"],
                        "ci95_high": stats["ci95_high"],
                        "median": stats["median"],
                        "q25": stats["q25"],
                        "q75": stats["q75"],
                    }
                )


def _create_figures(summaries: Sequence[ReproductionSummary], output_path: Path) -> None:
    figures = output_path / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    metrics = [
        ("normalized_mse", "Normalized MSE", "figure_01_normalized_mse.png", True),
        ("cosine_similarity", "Mean cosine similarity", "figure_02_cosine_similarity.png", False),
        ("code_entropy_bits", "Code entropy (bits)", "figure_03_code_entropy.png", False),
        ("mean_absolute_norm_error", "Mean absolute norm error", "figure_04_norm_error.png", True),
    ]
    conditions = sorted({(summary["dataset"], summary["dimension"]) for summary in summaries})
    for dataset, dimension in conditions:
        safe_dataset = dataset.replace(":", "_").replace(".", "_")
        condition_dir = figures / f"{safe_dataset}_{dimension}d"
        condition_dir.mkdir(parents=True, exist_ok=True)
        for metric, label, filename, logarithmic in metrics:
            figure, axis = plt.subplots(figsize=(10, 5.5))
            for method in METHODS:
                points = sorted(
                    [
                        summary
                        for summary in summaries
                        if summary["dataset"] == dataset
                        and summary["dimension"] == dimension
                        and summary["method"] == method
                    ],
                    key=lambda summary: summary["bits"],
                )
                if not points:
                    continue
                means = [point["metrics"][metric]["mean"] for point in points]
                errors = [
                    (point["metrics"][metric]["ci95_high"] - point["metrics"][metric]["ci95_low"])
                    / 2
                    for point in points
                ]
                axis.errorbar(
                    [point["bits"] for point in points],
                    means,
                    yerr=errors,
                    marker="o",
                    capsize=3,
                    label=method,
                )
            axis.set_title(f"Phase 9: {label} ({dataset}, d={dimension})")
            axis.set_xlabel("Bits per dimension")
            axis.set_ylabel(label)
            if logarithmic:
                axis.set_yscale("log")
            axis.grid(True, alpha=0.25)
            axis.legend(frameon=False, fontsize=8, ncol=2)
            figure.tight_layout()
            figure.savefig(condition_dir / filename, dpi=160)
            plt.close(figure)


def _write_report(
    output_path: Path,
    summaries: Sequence[ReproductionSummary],
    *,
    datasets: Sequence[str],
    seeds: Sequence[int],
) -> None:
    from common.reporting import (
        report_footer,
        report_header,
    )

    lines: list[str] = []
    lines += report_header(
        "Phase 9 Controlled Component Reproduction",
        {
            "Datasets": ", ".join(datasets),
            "Seeds": ", ".join(map(str, seeds)),
        },
    )

    lines.append(
        "This run measures implemented scalar quantizers, rotation, global calibration, "
        "and per-vector norm renormalization. It is component-level empirical evidence, "
        "not a full reproduction of the TurboQuant paper: the QJL residual stage and "
        "unbiased inner-product estimator are not implemented."
    )
    lines.append("")

    lines += [
        "| Dataset | Method | Dimension | Bits | Normalized MSE | 95% CI | Cosine | Norm error |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for summary in summaries:
        mse_stats = summary["metrics"]["normalized_mse"]
        lines.append(
            f"| {summary['dataset']} | {summary['method']} | {summary['dimension']} | "
            f"{summary['bits']} | {mse_stats['mean']:.6e} | "
            f"[{mse_stats['ci95_low']:.6e}, {mse_stats['ci95_high']:.6e}] | "
            f"{summary['metrics']['cosine_similarity']['mean']:.6f} | "
            f"{summary['metrics']['mean_absolute_norm_error']['mean']:.6e} |"
        )

    # ── Scope statement ────────────────────────────────────────────
    lines.append("")
    lines.append(
        f"Report covers {len(summaries)} summarized conditions. "
        "RaBitQ, production kernels, and exact paper figure/table protocols remain "
        "unimplemented."
    )
    lines.append("")

    lines += report_footer("uv run experiments/11_paper_reproduction.py")

    (output_path / "conclusion.md").write_text("\n".join(lines), encoding="utf-8")


def run_experiment(
    *,
    dimensions: Sequence[int] = DEFAULT_DIMENSIONS,
    bitwidths: Sequence[int] = DEFAULT_BITS,
    seeds: Sequence[int] = DEFAULT_SEEDS,
    vectors_per_run: int = 2048,
    calibration_vectors: int = 512,
    threads: int = 1,
    dataset_path: Path | None = None,
    run_name: str | None = None,
    resume: bool = False,
    output_dir: Path = Path("results"),
) -> tuple[list[ReproductionSummary], list[ReproductionRun], Path]:
    if not dimensions or not bitwidths or not seeds:
        raise ValueError("dimensions, bitwidths, and seeds must not be empty")
    if (
        len(set(dimensions)) != len(dimensions)
        or len(set(bitwidths)) != len(bitwidths)
        or len(set(seeds)) != len(seeds)
    ):
        raise ValueError("dimensions, bitwidths, and seeds must be unique")
    if any(dimension <= 1 for dimension in dimensions):
        raise ValueError("dimensions must be greater than one")
    if any(bits < 1 or bits > 8 for bits in bitwidths):
        raise ValueError("bitwidths must be between 1 and 8")
    if min(vectors_per_run, calibration_vectors, threads) <= 0:
        raise ValueError("vector counts and threads must be positive")
    if resume and run_name is None:
        raise ValueError("resume requires an explicit run_name")

    torch.set_num_threads(threads)
    started = perf_counter()
    resolved_run_name = run_name or datetime.now(UTC).strftime("run_%Y%m%dT%H%M%SZ")
    output_path = (
        output_dir / "turboquant_inspired" / "phase_09_component_reproduction" / resolved_run_name
    )
    checkpoint = output_path / "checkpoint_results.jsonl"
    if output_path.exists() and not resume:
        raise FileExistsError(f"output directory already exists: {output_path}")
    output_path.mkdir(parents=True, exist_ok=True)
    runs = _load_checkpoint(checkpoint) if resume else []
    completed = {
        (run["dataset"], run["method"], run["dimension"], run["bits"], run["seed"]) for run in runs
    }

    workloads: list[tuple[str, int, int, torch.Tensor, torch.Tensor]] = []
    for dimension in dimensions:
        for seed in seeds:
            for model in DATA_MODELS:
                workloads.append(
                    (
                        model,
                        dimension,
                        seed,
                        _synthetic_vectors(vectors_per_run, dimension, seed, model),
                        _synthetic_vectors(calibration_vectors, dimension, seed + 10_000, model),
                    )
                )

    if dataset_path is not None:
        rows, dimension = vector_matrix_shape(dataset_path)
        required = vectors_per_run + calibration_vectors
        if required > rows:
            raise ValueError(
                "real dataset does not contain enough disjoint evaluation and calibration vectors"
            )
        for seed in seeds:
            indices = deterministic_sample_indices(rows, required, seed)
            loaded = normalize_vectors(
                torch.from_numpy(load_vector_matrix(dataset_path, indices=indices))
            )
            workloads.append(
                (
                    f"real:{dataset_path.name}",
                    dimension,
                    seed,
                    loaded[:vectors_per_run],
                    loaded[vectors_per_run:],
                )
            )

    try:
        for dataset, dimension, seed, vectors, calibration in workloads:
            for bits in bitwidths:
                if all((dataset, method, dimension, bits, seed) in completed for method in METHODS):
                    continue
                LOGGER.info(
                    "dataset=%s dimension=%d bits=%d seed=%d", dataset, dimension, bits, seed
                )
                new_runs = _evaluate_configuration(
                    vectors, calibration, dataset=dataset, bits=bits, seed=seed
                )
                for run in new_runs:
                    key = (dataset, run["method"], dimension, bits, seed)
                    if key in completed:
                        continue
                    _append_jsonl(checkpoint, run)
                    completed.add(key)
                    runs.append(run)
    except Exception as error:
        with (output_path / "failures.jsonl").open("a", encoding="utf-8") as file:
            file.write(
                json.dumps(
                    {
                        "timestamp_utc": datetime.now(UTC).isoformat(),
                        "error_type": type(error).__name__,
                        "error": str(error),
                    }
                )
                + "\n"
            )
        raise

    summaries = summarize_runs(runs)
    datasets = sorted({run["dataset"] for run in runs})
    metadata = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "command": [sys.executable, *sys.argv],
        "run_name": resolved_run_name,
        "datasets": datasets,
        "dataset_source": None
        if dataset_path is None
        else {"path": str(dataset_path), "sha256": file_sha256(dataset_path)},
        "dimensions": list(dimensions),
        "bitwidths": list(bitwidths),
        "seeds": list(seeds),
        "vectors_per_run": vectors_per_run,
        "calibration_vectors": calibration_vectors,
        "threads": threads,
        "methods": METHODS,
        "duration_seconds": perf_counter() - started,
        "environment": environment_metadata(threads=threads),
        "scope": (
            "implemented stage-1 components only; not a full paper reproduction; "
            "QJL residual stage and unbiased inner-product estimator absent"
        ),
        "rate_distortion_scaled_definition": "mse * 2 ** (2 * bits_per_dimension)",
        "results": summaries,
    }
    save_experiment_results(output_path, runs, metadata, compress_detailed=True)
    _write_csv(output_path, runs, summaries)
    _create_figures(summaries, output_path)
    _write_report(output_path, summaries, datasets=datasets, seeds=seeds)
    LOGGER.info("results saved to %s", output_path)
    return summaries, runs, output_path


def _parse_args() -> argparse.Namespace:
    parser = create_experiment_parser("Controlled TurboQuant component reproduction")
    parser.add_argument("--dims", nargs="+", type=positive_int, default=DEFAULT_DIMENSIONS)
    parser.add_argument("--bits", nargs="+", type=positive_int, default=DEFAULT_BITS)
    parser.add_argument("--seeds", nargs="+", type=int, default=DEFAULT_SEEDS)
    parser.add_argument("--vectors", type=positive_int, default=2048)
    parser.add_argument("--calibration-vectors", type=positive_int, default=512)
    parser.add_argument("--threads", type=positive_int, default=1)
    parser.add_argument("--dataset-path", type=Path)
    parser.add_argument("--run-name")
    parser.add_argument("--resume", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    arguments = _parse_args()
    run_experiment(
        dimensions=arguments.dims,
        bitwidths=arguments.bits,
        seeds=arguments.seeds,
        vectors_per_run=arguments.vectors,
        calibration_vectors=arguments.calibration_vectors,
        threads=arguments.threads,
        dataset_path=arguments.dataset_path,
        run_name=arguments.run_name,
        resume=arguments.resume,
        output_dir=arguments.output_dir,
    )
