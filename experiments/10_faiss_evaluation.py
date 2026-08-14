from __future__ import annotations

import argparse
import csv
import json
import logging
import sys
from collections.abc import Callable, Sequence
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from typing import cast

import faiss
import numpy as np
import torch
from numpy.typing import NDArray

from common.cli import create_experiment_parser, positive_int
from common.datasets import (
    deterministic_sample_indices,
    generate_clustered_unit_vectors,
    load_vector_matrix,
    sift1m_paths,
    vector_matrix_shape,
)
from common.environment import environment_metadata, process_peak_rss_bytes, process_rss_bytes
from common.faiss_evaluation import (
    FAISS_RECOMMENDED_POINTS_PER_CENTROID,
    benchmark_search,
    build_flat_ip_index,
    normalize_rows,
    pq_training_size_requirement,
    recall_at_k,
    serialized_index_size,
    train_pq_index,
)
from common.io import file_sha256, save_experiment_results
from common.plotting.faiss_evaluation import create_faiss_evaluation_figures
from common.retrieval import (
    RateConfiguration,
    ResultSummary,
    RunResult,
    build_rate_configurations,
    summarize_retrieval_results,
)
from common.types import JSONValue
from turboquant_paper.codec import TurboQuantCodec
from turboquant_paper.faiss_index import TurboQuantPackedIndex

LOGGER = logging.getLogger("turboquant.faiss_evaluation")
RECALL_CUTOFFS = [1, 10, 100]
METHOD_LABELS = {"fp32": "FP32", "pq": "PQ", "opq": "OPQ", "turboquant": "TurboQuant"}
DEFAULT_SEEDS = [40, 41, 42]
DEFAULT_TQ_BITS = [1, 2, 4]
DEFAULT_SAMPLING_SEED = 20260804
SIFT_DATASET = "sift"
SYNTHETIC_DATASET = "synthetic"

FloatMatrix = NDArray[np.float32]
IntMatrix = NDArray[np.int64]


def _throughput(latencies_ms_per_query: Sequence[float]) -> list[float]:
    return [1000.0 / latency for latency in latencies_ms_per_query]


def _append_jsonl(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(payload, sort_keys=True) + "\n")


def _result_key(result: RunResult) -> tuple[str, int, int, int]:
    return (
        result["method"],
        result["dimension"],
        result["seed"],
        result["bits_per_vector"],
    )


def _load_checkpoint(path: Path) -> list[RunResult]:
    if not path.is_file():
        return []
    results: list[RunResult] = []
    with path.open(encoding="utf-8") as file:
        for line in file:
            if line.strip():
                results.append(cast(RunResult, json.loads(line)))
    return results


def _write_raw_csv(path: Path, results: Sequence[RunResult]) -> None:
    fields = [
        "method",
        "dimension",
        "seed",
        "bits_per_vector",
        "recall_at_1",
        "recall_at_10",
        "recall_at_100",
        "latency_mean_ms_per_query",
        "latency_median_ms_per_query",
        "throughput_mean_queries_per_second",
        "training_latency_ms",
        "construction_latency_ms",
        "compact_storage_bytes",
        "resident_index_bytes",
        "process_rss_bytes",
        "process_peak_rss_bytes",
    ]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for result in results:
            latencies = np.asarray(result["latency_ms_per_query"], dtype=np.float64)
            writer.writerow(
                {
                    "method": result["method"],
                    "dimension": result["dimension"],
                    "seed": result["seed"],
                    "bits_per_vector": result["bits_per_vector"],
                    "recall_at_1": result["recall_at"]["1"],
                    "recall_at_10": result["recall_at"]["10"],
                    "recall_at_100": result["recall_at"]["100"],
                    "latency_mean_ms_per_query": float(np.mean(latencies)),
                    "latency_median_ms_per_query": float(np.median(latencies)),
                    "throughput_mean_queries_per_second": float(
                        np.mean(result["throughput_queries_per_second"])
                    ),
                    "training_latency_ms": result["training_latency_ms"],
                    "construction_latency_ms": result["construction_latency_ms"],
                    "compact_storage_bytes": result["compact_storage_bytes"],
                    "resident_index_bytes": result["resident_index_bytes"],
                    "process_rss_bytes": result["process_rss_bytes"],
                    "process_peak_rss_bytes": result["process_peak_rss_bytes"],
                }
            )


def _build_timed[**P, T](
    builder: Callable[P, T], *args: P.args, **kwargs: P.kwargs
) -> tuple[T, float]:
    start = perf_counter()
    built = builder(*args, **kwargs)
    return built, (perf_counter() - start) * 1000.0


def _build_turboquant_index(
    database: FloatMatrix,
    dimension: int,
    configuration: RateConfiguration,
    seed: int,
) -> TurboQuantPackedIndex:
    codec = TurboQuantCodec.turboquant(
        dim=dimension,
        bits=configuration.turboquant_bits,
        rotation_seed=seed,
    )
    return TurboQuantPackedIndex.build(codec, torch.from_numpy(database))


def _benchmark_packed_search(
    index: TurboQuantPackedIndex,
    queries: FloatMatrix,
    *,
    top_k: int,
    repeats: int,
    warmup_runs: int,
    query_batch_size: int,
    database_batch_size: int,
) -> tuple[IntMatrix, list[float]]:
    if repeats <= 0:
        raise ValueError("repeats must be positive")
    query_tensor = torch.from_numpy(queries)
    for _ in range(warmup_runs):
        index.search(
            query_tensor,
            k=top_k,
            query_batch_size=query_batch_size,
            database_batch_size=database_batch_size,
        )

    labels: IntMatrix = np.empty((queries.shape[0], top_k), dtype=np.int64)
    latencies: list[float] = []
    for _ in range(repeats):
        start = perf_counter()
        _, result_labels = index.search(
            query_tensor,
            k=top_k,
            query_batch_size=query_batch_size,
            database_batch_size=database_batch_size,
        )
        latencies.append((perf_counter() - start) * 1000.0 / queries.shape[0])
        labels = result_labels.cpu().numpy().astype(np.int64, copy=False)
    return labels, latencies


def _faiss_result(
    *,
    method: str,
    dimension: int,
    seed: int,
    bits_per_vector: int,
    index: faiss.Index,
    queries: FloatMatrix,
    reference_labels: IntMatrix,
    training_latency_ms: float,
    construction_latency_ms: float,
    repeats: int,
    warmup_runs: int,
    compact_storage_bytes: int,
) -> RunResult:
    benchmark = benchmark_search(
        index,
        queries,
        top_k=max(RECALL_CUTOFFS),
        repeats=repeats,
        warmup_runs=warmup_runs,
    )
    return {
        "method": method,
        "dimension": dimension,
        "seed": seed,
        "bits_per_vector": bits_per_vector,
        "recall_at": recall_at_k(reference_labels, benchmark.labels, RECALL_CUTOFFS),
        "latency_ms_per_query": benchmark.latency_ms_per_query,
        "throughput_queries_per_second": _throughput(benchmark.latency_ms_per_query),
        "training_latency_ms": training_latency_ms,
        "construction_latency_ms": construction_latency_ms,
        "compact_storage_bytes": compact_storage_bytes,
        "resident_index_bytes": serialized_index_size(index),
        "process_rss_bytes": process_rss_bytes(),
        "process_peak_rss_bytes": process_peak_rss_bytes(),
    }


def _run_seed(
    database: FloatMatrix,
    queries: FloatMatrix,
    *,
    training: FloatMatrix,
    reference_labels: IntMatrix,
    configurations: Sequence[RateConfiguration],
    seed: int,
    repeats: int,
    warmup_runs: int,
    query_batch_size: int,
    database_batch_size: int,
    completed: set[tuple[str, int, int, int]],
    on_result: Callable[[RunResult], None],
) -> list[RunResult]:
    dimension = database.shape[1]
    results: list[RunResult] = []

    for configuration in configurations:
        LOGGER.info(
            "seed=%d rate=%d: building PQ/OPQ with M=%d and TurboQuant at %d bits",
            seed,
            configuration.bits_per_vector,
            configuration.pq_subquantizers,
            configuration.turboquant_bits,
        )
        code_payload_bytes = database.shape[0] * configuration.bits_per_vector // 8
        for method, use_opq in (("pq", False), ("opq", True)):
            key = (method, dimension, seed, configuration.bits_per_vector)
            if key in completed:
                continue
            index, training_ms = _build_timed(
                train_pq_index,
                training,
                dimension=dimension,
                subquantizers=configuration.pq_subquantizers,
                bits=configuration.pq_bits,
                use_opq=use_opq,
                seed=seed,
            )
            _, construction_ms = _build_timed(index.add, database)
            result = _faiss_result(
                method=method,
                dimension=dimension,
                seed=seed,
                bits_per_vector=configuration.bits_per_vector,
                index=index,
                queries=queries,
                reference_labels=reference_labels,
                training_latency_ms=training_ms,
                construction_latency_ms=construction_ms,
                repeats=repeats,
                warmup_runs=warmup_runs,
                compact_storage_bytes=code_payload_bytes,
            )
            results.append(result)
            on_result(result)

        key = ("turboquant", dimension, seed, configuration.bits_per_vector)
        if key in completed:
            continue
        codec, training_ms = _build_timed(
            TurboQuantCodec.turboquant,
            dim=dimension,
            bits=configuration.turboquant_bits,
            rotation_seed=seed,
        )
        packed_index, construction_ms = _build_timed(
            TurboQuantPackedIndex.build, codec, torch.from_numpy(database)
        )
        labels, latencies = _benchmark_packed_search(
            packed_index,
            queries,
            top_k=max(RECALL_CUTOFFS),
            repeats=repeats,
            warmup_runs=warmup_runs,
            query_batch_size=query_batch_size,
            database_batch_size=database_batch_size,
        )
        result = RunResult(
            method="turboquant",
            dimension=dimension,
            seed=seed,
            bits_per_vector=configuration.bits_per_vector,
            recall_at=recall_at_k(reference_labels, labels, RECALL_CUTOFFS),
            latency_ms_per_query=latencies,
            throughput_queries_per_second=_throughput(latencies),
            training_latency_ms=training_ms,
            construction_latency_ms=construction_ms,
            compact_storage_bytes=packed_index.compact_storage_bytes,
            resident_index_bytes=packed_index.resident_index_bytes,
            process_rss_bytes=process_rss_bytes(),
            process_peak_rss_bytes=process_peak_rss_bytes(),
        )
        results.append(result)
        on_result(result)
    return results


def _load_workload(
    *,
    database_path: Path | None,
    queries_path: Path | None,
    database_size: int,
    query_count: int,
    dimension: int,
    clusters: int,
    seed: int,
) -> tuple[FloatMatrix, FloatMatrix, str]:
    if (database_path is None) != (queries_path is None):
        raise ValueError("database_path and queries_path must be provided together")
    if database_path is not None and queries_path is not None:
        database_rows, _ = vector_matrix_shape(database_path)
        query_rows, _ = vector_matrix_shape(queries_path)
        if database_size > database_rows or query_count > query_rows:
            raise ValueError("requested workload exceeds the available real dataset")
        database_indices = (
            None
            if database_size == database_rows
            else deterministic_sample_indices(database_rows, database_size, seed)
        )
        query_indices = (
            None
            if query_count == query_rows
            else deterministic_sample_indices(query_rows, query_count, seed + 1)
        )
        database = normalize_rows(
            load_vector_matrix(database_path, indices=database_indices)
            if database_indices is not None
            else load_vector_matrix(database_path)
        )
        queries = normalize_rows(
            load_vector_matrix(queries_path, indices=query_indices)
            if query_indices is not None
            else load_vector_matrix(queries_path)
        )
        if database.shape[1] != queries.shape[1]:
            raise ValueError("database and query dimensions differ")
        return database, queries, f"real:{database_path.name}/{queries_path.name}"

    database, queries = generate_clustered_unit_vectors(
        n_database=database_size,
        n_queries=query_count,
        dimension=dimension,
        n_clusters=clusters,
        seed=seed,
    )
    return database, queries, "synthetic_clustered"


def _required_training_size(configurations: Sequence[RateConfiguration], pq_bits: int) -> int:
    """Return the largest stated PQ/OPQ training requirement for a benchmark run."""
    return max(
        pq_training_size_requirement(configuration.pq_subquantizers, max(pq_bits, 8))
        for configuration in configurations
    )


def _load_training_vectors(
    *,
    training_path: Path | None,
    database: FloatMatrix,
    training_size: int,
    seed: int,
) -> FloatMatrix:
    if training_path is None:
        indices = deterministic_sample_indices(database.shape[0], training_size, seed)
        return np.ascontiguousarray(database[indices])

    available, dimension = vector_matrix_shape(training_path)
    if dimension != database.shape[1]:
        raise ValueError("training and database dimensions differ")
    if training_size > available:
        raise ValueError("training_size exceeds the separate training dataset")
    indices = deterministic_sample_indices(available, training_size, seed)
    return normalize_rows(load_vector_matrix(training_path, indices=indices))


def _load_ground_truth(path: Path, query_count: int) -> IntMatrix:
    labels = np.load(path, allow_pickle=False)
    if labels.ndim != 2 or labels.shape[0] < query_count or labels.shape[1] < max(RECALL_CUTOFFS):
        raise ValueError("ground truth must cover every query and recall cutoff")
    return np.ascontiguousarray(labels[:query_count, : max(RECALL_CUTOFFS)], dtype=np.int64)


def _write_conclusion(
    output_path: Path,
    summaries: Sequence[ResultSummary],
    *,
    dataset_kind: str,
    seeds: Sequence[int],
    database_size: int,
    training_size: int,
    query_count: int,
    pq_bits: int,
    turboquant_bits: Sequence[int],
    training_requirement: int,
    threads: int,
    run_name: str,
) -> None:
    from common.reporting import (
        classify_ci_overlap,
        report_footer,
        report_header,
    )

    lines: list[str] = []
    lines += report_header(
        "Phase 8 Rate-Matched FAISS Evaluation",
        {
            "Dataset": dataset_kind,
            "Seeds": ", ".join(map(str, seeds)),
        },
    )

    lines.append(
        "This stage-1-only TurboQuant-inspired run compares PQ, OPQ, and TurboQuant "
        "at exactly equal nominal code "
        "rates. Each recall estimate is repeated across independent training/rotation "
        "seeds; the summary includes 95% confidence intervals and standard errors."
    )
    lines.append("")
    lines.append(
        "The paper's QJL residual stage and unbiased inner-product estimator are not "
        "implemented, so this is not a result for the complete paper pipeline."
    )
    lines.append("")
    lines.append(
        f"PQ/OPQ use {training_size:,} training vectors. For each configuration, the "
        f"repository heuristic is M * 2^max({pq_bits}, 8) * "
        f"{FAISS_RECOMMENDED_POINTS_PER_CENTROID} samples; the largest requirement is "
        f"{training_requirement:,}, so this run meets the stated threshold."
    )
    lines.append("")

    lines += [
        "| Method | Dimension | Bits/vector | Recall@10 mean | 95% CI | Search ms/query |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for summary in summaries:
        recall = summary["recall_at"]["10"]
        latency = summary["latency_ms_per_query"]
        lines.append(
            f"| {METHOD_LABELS[summary['method']]} | {summary['dimension']} | "
            f"{summary['bits_per_vector']} | "
            f"{recall['mean']:.4f} | [{recall['ci95_low']:.4f}, "
            f"{recall['ci95_high']:.4f}] | {latency['mean']:.4f} |"
        )

    # ── Evidence: find best method at each bitrate ─────────────────
    by_rate: dict[int, list[ResultSummary]] = {}
    for s in summaries:
        by_rate.setdefault(s["bits_per_vector"], []).append(s)

    findings: list[str] = []
    for rate in sorted(by_rate):
        group = by_rate[rate]
        best = max(group, key=lambda s: s["recall_at"]["10"]["mean"])
        best_label = METHOD_LABELS[best["method"]]
        best_recall = best["recall_at"]["10"]

        # Check if second-best overlaps CI with best
        others = [s for s in group if s["method"] != best["method"]]
        if others:
            second = max(others, key=lambda s: s["recall_at"]["10"]["mean"])
            overlap = classify_ci_overlap(
                best["recall_at"]["10"]["ci95_low"],
                best["recall_at"]["10"]["ci95_high"],
                second["recall_at"]["10"]["ci95_low"],
                second["recall_at"]["10"]["ci95_high"],
            )
            findings.append(
                f"At {rate} bits/vector: {best_label} has the highest Recall@10 "
                f"({best_recall['mean']:.4f}, 95% CI [{best_recall['ci95_low']:.4f}, "
                f"{best_recall['ci95_high']:.4f}]). "
                f"The next-best method's CI shows {overlap.label} "
                f"(fraction {overlap.overlap_fraction:.2f})."
            )
        else:
            findings.append(
                f"At {rate} bits/vector: {best_label} Recall@10 = "
                f"{best_recall['mean']:.4f} [{best_recall['ci95_low']:.4f}, "
                f"{best_recall['ci95_high']:.4f}]."
            )

    lines.append("")
    for f_text in findings:
        lines.append(f_text)
    lines.append("")

    # ── Latency comparison ─────────────────────────────────────────
    tq_latencies = [
        s["latency_ms_per_query"]["mean"] for s in summaries if s["method"] == "turboquant"
    ]
    pq_latencies = [s["latency_ms_per_query"]["mean"] for s in summaries if s["method"] == "pq"]
    if tq_latencies and pq_latencies:
        tq_lat = sum(tq_latencies) / len(tq_latencies)
        pq_lat = sum(pq_latencies) / len(pq_latencies)
        slowdown = tq_lat / max(pq_lat, 0.001)
        lines.append(
            f"Mean TurboQuant search latency is {slowdown:.1f}x that of PQ "
            f"({tq_lat:.2f} vs {pq_lat:.2f} ms/query). TurboQuant latency includes "
            f"query rotation and direct asymmetric scoring over compact codes; "
            f"it does not use a decoded FP32 FAISS serving index."
        )
        lines.append("")

    lines += report_footer(
        f"uv run --group benchmarks experiments/10_faiss_evaluation.py "
        f"--dataset sift --n-database {database_size} --n-training {training_size} "
        f"--n-queries {query_count} --pq-bits {pq_bits} --tq-bits "
        f"{' '.join(map(str, turboquant_bits))} --seeds {' '.join(map(str, seeds))} "
        f"--threads {threads} --run-name {run_name}"
    )

    (output_path / "conclusion.md").write_text("\n".join(lines), encoding="utf-8")


def run_experiment(
    *,
    dimensions: Sequence[int] = (128,),
    database_size: int = 1_000_000,
    training_size: int | None = None,
    query_count: int = 200,
    clusters: int = 128,
    turboquant_bits: Sequence[int] = DEFAULT_TQ_BITS,
    pq_bits: int = 8,
    seeds: Sequence[int] = DEFAULT_SEEDS,
    repeats: int = 20,
    warmup_runs: int = 2,
    threads: int = 1,
    query_batch_size: int = 256,
    database_batch_size: int = 8192,
    sampling_seed: int = DEFAULT_SAMPLING_SEED,
    dataset: str = SIFT_DATASET,
    database_path: Path | None = None,
    queries_path: Path | None = None,
    training_path: Path | None = None,
    ground_truth_path: Path | None = None,
    run_name: str | None = None,
    resume: bool = False,
    output_dir: Path = Path("results"),
) -> tuple[list[ResultSummary], list[RunResult], Path]:
    if not dimensions or any(dimension <= 0 for dimension in dimensions):
        raise ValueError("dimensions must contain positive values")
    if len(set(dimensions)) != len(dimensions):
        raise ValueError("dimensions must be unique")
    if dataset not in {SIFT_DATASET, SYNTHETIC_DATASET}:
        raise ValueError(f"dataset must be one of: {SIFT_DATASET}, {SYNTHETIC_DATASET}")
    if dataset == SIFT_DATASET:
        if (database_path is None) != (queries_path is None):
            raise ValueError("database_path and queries_path must be provided together")
        if database_path is None:
            database_path, queries_path = sift1m_paths()
    elif any(
        path is not None for path in (database_path, queries_path, training_path, ground_truth_path)
    ):
        raise ValueError("synthetic runs cannot use real dataset paths")
    if database_path is not None and len(dimensions) != 1:
        raise ValueError("real-data evaluation accepts one dataset dimension per run")
    if not seeds:
        raise ValueError("at least one seed is required")
    if len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be unique")
    if not 1 <= pq_bits <= 8:
        raise ValueError("pq_bits must be between 1 and 8")
    if training_size is not None and training_size <= 0:
        raise ValueError("training_size must be positive")
    if database_size < max(RECALL_CUTOFFS):
        raise ValueError(f"database_size must be at least {max(RECALL_CUTOFFS)}")
    if repeats <= 0 or threads <= 0 or warmup_runs < 0:
        raise ValueError("repeats and threads must be positive and warmup_runs non-negative")
    if query_batch_size <= 0 or database_batch_size <= 0:
        raise ValueError("search batch sizes must be positive")
    if training_path is not None and database_path is None:
        raise ValueError("training_path is only valid for a real-data run")
    if ground_truth_path is not None and database_path is None:
        raise ValueError("ground_truth_path is only valid for a real-data run")
    if ground_truth_path is not None and database_path is not None and queries_path is not None:
        if database_size != vector_matrix_shape(database_path)[0]:
            raise ValueError("precomputed ground truth requires the complete database")
        if query_count != vector_matrix_shape(queries_path)[0]:
            raise ValueError("precomputed ground truth requires the complete query set")
    if resume and run_name is None:
        raise ValueError("resume requires an explicit run_name")

    faiss.omp_set_num_threads(threads)
    torch.set_num_threads(threads)
    started = perf_counter()
    resolved_run_name = run_name or datetime.now(UTC).strftime("run_%Y%m%dT%H%M%SZ")
    output_path = (
        output_dir / "turboquant_inspired" / "phase_08_faiss_rate_matched" / resolved_run_name
    )
    checkpoint_path = output_path / "checkpoint_results.jsonl"
    if output_path.exists() and not resume:
        raise FileExistsError(f"output directory already exists: {output_path}")
    output_path.mkdir(parents=True, exist_ok=True)
    all_results = _load_checkpoint(checkpoint_path) if resume else []
    completed = {_result_key(result) for result in all_results}

    def persist(result: RunResult) -> None:
        _append_jsonl(checkpoint_path, result)
        completed.add(_result_key(result))

    workload_dimensions: list[int] = []
    actual_database_size = database_size
    actual_query_count = query_count
    dataset_kind = ""
    requested_dimensions = dimensions if database_path is None else dimensions[:1]
    for requested_dimension in requested_dimensions:
        database, queries, dataset_kind = _load_workload(
            database_path=database_path,
            queries_path=queries_path,
            database_size=database_size,
            query_count=query_count,
            dimension=requested_dimension,
            clusters=clusters,
            seed=sampling_seed,
        )
        workload_dimension = database.shape[1]
        if workload_dimension not in workload_dimensions:
            workload_dimensions.append(workload_dimension)
        actual_database_size = database.shape[0]
        actual_query_count = queries.shape[0]
        configurations = build_rate_configurations(
            workload_dimension, turboquant_bits, pq_bits=pq_bits
        )
        training_requirement = _required_training_size(configurations, pq_bits)
        resolved_training_size = training_size or training_requirement
        if resolved_training_size > database.shape[0]:
            raise ValueError(
                f"training_size must be at least {training_requirement:,} for the configured "
                "PQ/OPQ rates and cannot exceed the available database. Use a larger real "
                "workload, reduce the requested rate, or supply a separate training split."
            )
        if resolved_training_size < training_requirement:
            raise ValueError(
                f"training_size must be at least {training_requirement:,} for the configured "
                "PQ/OPQ rates (M * centroids * points per centroid)."
            )

        cached_ground_truth = output_path / f"ground_truth_ip_{workload_dimension}d.npy"
        if resume and ground_truth_path is None and cached_ground_truth.is_file():
            reference_labels = _load_ground_truth(cached_ground_truth, actual_query_count)
        elif ground_truth_path is None:
            fp32_index, construction_ms = _build_timed(build_flat_ip_index, database)
            reference = benchmark_search(
                fp32_index,
                queries,
                top_k=max(RECALL_CUTOFFS),
                repeats=repeats,
                warmup_runs=warmup_runs,
            )
            reference_labels = reference.labels
            np.save(cached_ground_truth, reference_labels)
            fp32_result = RunResult(
                method="fp32",
                dimension=workload_dimension,
                seed=-1,
                bits_per_vector=workload_dimension * 32,
                recall_at=recall_at_k(reference_labels, reference_labels, RECALL_CUTOFFS),
                latency_ms_per_query=reference.latency_ms_per_query,
                throughput_queries_per_second=_throughput(reference.latency_ms_per_query),
                training_latency_ms=0.0,
                construction_latency_ms=construction_ms,
                compact_storage_bytes=int(database.nbytes),
                resident_index_bytes=serialized_index_size(fp32_index),
                process_rss_bytes=process_rss_bytes(),
                process_peak_rss_bytes=process_peak_rss_bytes(),
            )
            if _result_key(fp32_result) not in completed:
                all_results.append(fp32_result)
                persist(fp32_result)
        else:
            reference_labels = _load_ground_truth(ground_truth_path, actual_query_count)

        for seed in seeds:
            training = _load_training_vectors(
                training_path=training_path,
                database=database,
                training_size=resolved_training_size,
                seed=seed,
            )
            try:
                new_results = _run_seed(
                    database,
                    queries,
                    training=training,
                    reference_labels=reference_labels,
                    configurations=configurations,
                    seed=seed,
                    repeats=repeats,
                    warmup_runs=warmup_runs,
                    query_batch_size=query_batch_size,
                    database_batch_size=database_batch_size,
                    completed=completed,
                    on_result=persist,
                )
                all_results.extend(new_results)
            except Exception as error:
                _append_jsonl(
                    output_path / "failures.jsonl",
                    {
                        "dimension": workload_dimension,
                        "seed": seed,
                        "error_type": type(error).__name__,
                        "error": str(error),
                        "timestamp_utc": datetime.now(UTC).isoformat(),
                    },
                )
                raise

    summaries = summarize_retrieval_results(all_results, RECALL_CUTOFFS)
    metadata = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "command": [sys.executable, *sys.argv],
        "dataset": dataset_kind,
        "dataset_sources": (
            None
            if database_path is None or queries_path is None
            else {
                "database": {
                    "path": str(database_path),
                    "sha256": file_sha256(database_path),
                },
                "queries": {
                    "path": str(queries_path),
                    "sha256": file_sha256(queries_path),
                },
                "training": (
                    None
                    if training_path is None
                    else {"path": str(training_path), "sha256": file_sha256(training_path)}
                ),
                "ground_truth": (
                    None
                    if ground_truth_path is None
                    else {
                        "path": str(ground_truth_path),
                        "sha256": file_sha256(ground_truth_path),
                    }
                ),
            }
        ),
        "dimensions": workload_dimensions,
        "database_size": actual_database_size,
        "training_size": resolved_training_size,
        "pq_training_protocol": cast(
            JSONValue,
            {
                "bits_per_subquantizer": pq_bits,
                "points_per_centroid": FAISS_RECOMMENDED_POINTS_PER_CENTROID,
                "heuristic": "M * 2**bits_per_subquantizer * points_per_centroid",
                "largest_required_training_size": training_requirement,
                "meets_requirement": resolved_training_size >= training_requirement,
            },
        ),
        "query_count": actual_query_count,
        "clusters": clusters,
        "seeds": list(seeds),
        "turboquant_bits": list(turboquant_bits),
        "pq_bits": pq_bits,
        "repeats": repeats,
        "warmup_runs": warmup_runs,
        "threads": threads,
        "query_batch_size": query_batch_size,
        "database_batch_size": database_batch_size,
        "sampling_seed": sampling_seed,
        "run_name": resolved_run_name,
        "duration_seconds": perf_counter() - started,
        "environment": environment_metadata(threads=threads),
        "metric": "cosine similarity via inner product after row normalization",
        "sift_protocol_note": (
            "SIFT1M is canonically an L2 benchmark; this run normalizes vectors and evaluates "
            "cosine/IP retrieval, so its results are not canonical SIFT1M L2 figures."
        ),
        "rate_configurations": {
            str(dimension): [
                asdict(configuration)
                for configuration in build_rate_configurations(
                    dimension, turboquant_bits, pq_bits=pq_bits
                )
            ]
            for dimension in workload_dimensions
        },
        "results": summaries,
    }
    save_experiment_results(output_path, all_results, metadata)
    _write_raw_csv(output_path / "raw_results.csv", all_results)
    create_faiss_evaluation_figures(summaries, output_path)
    _write_conclusion(
        output_path,
        summaries,
        dataset_kind=dataset_kind,
        seeds=seeds,
        database_size=actual_database_size,
        training_size=resolved_training_size,
        query_count=actual_query_count,
        pq_bits=pq_bits,
        turboquant_bits=turboquant_bits,
        training_requirement=training_requirement,
        threads=threads,
        run_name=resolved_run_name,
    )
    LOGGER.info("results saved to %s", output_path)
    return summaries, all_results, output_path


def _parse_args() -> argparse.Namespace:
    parser = create_experiment_parser("Rate-matched FAISS retrieval evaluation")
    parser.add_argument("--dims", nargs="+", type=positive_int, default=[128])
    parser.add_argument(
        "--dataset", choices=[SIFT_DATASET, SYNTHETIC_DATASET], default=SIFT_DATASET
    )
    parser.add_argument("--n-database", type=positive_int, default=1_000_000)
    parser.add_argument("--n-training", type=positive_int)
    parser.add_argument("--n-queries", type=positive_int, default=200)
    parser.add_argument("--n-clusters", type=positive_int, default=128)
    parser.add_argument("--tq-bits", nargs="+", type=positive_int, default=DEFAULT_TQ_BITS)
    parser.add_argument("--pq-bits", type=positive_int, default=8)
    parser.add_argument("--seeds", nargs="+", type=int, default=DEFAULT_SEEDS)
    parser.add_argument("--repeats", type=positive_int, default=20)
    parser.add_argument("--warmup-runs", type=int, default=2)
    parser.add_argument("--threads", type=positive_int, default=1)
    parser.add_argument("--query-batch-size", type=positive_int, default=256)
    parser.add_argument("--database-batch-size", type=positive_int, default=8192)
    parser.add_argument("--sampling-seed", type=int, default=DEFAULT_SAMPLING_SEED)
    parser.add_argument("--database-path", type=Path)
    parser.add_argument("--queries-path", type=Path)
    parser.add_argument("--training-path", type=Path)
    parser.add_argument("--ground-truth-path", type=Path)
    parser.add_argument("--run-name")
    parser.add_argument("--resume", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    arguments = _parse_args()
    run_experiment(
        dimensions=arguments.dims,
        database_size=arguments.n_database,
        training_size=arguments.n_training,
        query_count=arguments.n_queries,
        clusters=arguments.n_clusters,
        turboquant_bits=arguments.tq_bits,
        pq_bits=arguments.pq_bits,
        seeds=arguments.seeds,
        repeats=arguments.repeats,
        warmup_runs=arguments.warmup_runs,
        threads=arguments.threads,
        query_batch_size=arguments.query_batch_size,
        database_batch_size=arguments.database_batch_size,
        sampling_seed=arguments.sampling_seed,
        dataset=arguments.dataset,
        database_path=arguments.database_path,
        queries_path=arguments.queries_path,
        training_path=arguments.training_path,
        ground_truth_path=arguments.ground_truth_path,
        run_name=arguments.run_name,
        resume=arguments.resume,
        output_dir=arguments.output_dir,
    )
