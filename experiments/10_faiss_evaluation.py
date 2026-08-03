from __future__ import annotations

import argparse
import logging
from collections.abc import Callable, Sequence
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

import faiss
import numpy as np
import torch
from numpy.typing import NDArray

from common.cli import create_experiment_parser, positive_int
from common.datasets import generate_clustered_unit_vectors, load_vector_matrix
from common.faiss_evaluation import (
    FAISS_RECOMMENDED_POINTS_PER_CENTROID,
    benchmark_search,
    build_flat_ip_index,
    build_pq_index,
    normalize_rows,
    recall_at_k,
    serialized_index_size,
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
from turboquant_paper.codec import TurboQuantCodec
from turboquant_paper.faiss_index import TurboQuantPackedIndex

LOGGER = logging.getLogger("turboquant.faiss_evaluation")
RECALL_CUTOFFS = [1, 10, 100]
METHOD_LABELS = {"fp32": "FP32", "pq": "PQ", "opq": "OPQ", "turboquant": "TurboQuant"}
DEFAULT_SEEDS = [40, 41, 42]
DEFAULT_TQ_BITS = [1, 2, 4]

FloatMatrix = NDArray[np.float32]
IntMatrix = NDArray[np.int64]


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
) -> tuple[IntMatrix, list[float]]:
    if repeats <= 0:
        raise ValueError("repeats must be positive")
    query_tensor = torch.from_numpy(queries)
    index.search(query_tensor, k=top_k)

    labels: IntMatrix = np.empty((queries.shape[0], top_k), dtype=np.int64)
    latencies: list[float] = []
    for _ in range(repeats):
        start = perf_counter()
        _, result_labels = index.search(query_tensor, k=top_k)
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
    build_latency_ms: float,
    repeats: int,
    compact_storage_bytes: int,
) -> RunResult:
    benchmark = benchmark_search(index, queries, top_k=max(RECALL_CUTOFFS), repeats=repeats)
    return {
        "method": method,
        "dimension": dimension,
        "seed": seed,
        "bits_per_vector": bits_per_vector,
        "recall_at": recall_at_k(reference_labels, benchmark.labels, RECALL_CUTOFFS),
        "latency_ms_per_query": benchmark.latency_ms_per_query,
        "build_latency_ms": build_latency_ms,
        "compact_storage_bytes": compact_storage_bytes,
        "resident_index_bytes": serialized_index_size(index),
    }


def _run_seed(
    database: FloatMatrix,
    queries: FloatMatrix,
    *,
    training_size: int,
    configurations: Sequence[RateConfiguration],
    seed: int,
    repeats: int,
) -> list[RunResult]:
    dimension = database.shape[1]
    if training_size > database.shape[0]:
        raise ValueError("training_size cannot exceed the loaded database size")
    generator = np.random.default_rng(seed)
    training_ids = generator.choice(database.shape[0], size=training_size, replace=False)
    training = np.ascontiguousarray(database[training_ids])

    fp32_index, fp32_build_ms = _build_timed(build_flat_ip_index, database)
    reference = benchmark_search(fp32_index, queries, top_k=max(RECALL_CUTOFFS), repeats=repeats)
    results = [
        RunResult(
            method="fp32",
            dimension=dimension,
            seed=seed,
            bits_per_vector=dimension * 32,
            recall_at=recall_at_k(reference.labels, reference.labels, RECALL_CUTOFFS),
            latency_ms_per_query=reference.latency_ms_per_query,
            build_latency_ms=fp32_build_ms,
            compact_storage_bytes=int(database.nbytes),
            resident_index_bytes=serialized_index_size(fp32_index),
        )
    ]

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
            index, build_ms = _build_timed(
                build_pq_index,
                training,
                database,
                subquantizers=configuration.pq_subquantizers,
                bits=configuration.pq_bits,
                use_opq=use_opq,
                seed=seed,
            )
            results.append(
                _faiss_result(
                    method=method,
                    dimension=dimension,
                    seed=seed,
                    bits_per_vector=configuration.bits_per_vector,
                    index=index,
                    queries=queries,
                    reference_labels=reference.labels,
                    build_latency_ms=build_ms,
                    repeats=repeats,
                    compact_storage_bytes=code_payload_bytes,
                )
            )

        packed_index, build_ms = _build_timed(
            _build_turboquant_index,
            database,
            dimension,
            configuration,
            seed,
        )
        labels, latencies = _benchmark_packed_search(
            packed_index,
            queries,
            top_k=max(RECALL_CUTOFFS),
            repeats=repeats,
        )
        results.append(
            RunResult(
                method="turboquant",
                dimension=dimension,
                seed=seed,
                bits_per_vector=configuration.bits_per_vector,
                recall_at=recall_at_k(reference.labels, labels, RECALL_CUTOFFS),
                latency_ms_per_query=latencies,
                build_latency_ms=build_ms,
                compact_storage_bytes=packed_index.compact_storage_bytes,
                resident_index_bytes=packed_index.resident_index_bytes,
            )
        )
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
        database = normalize_rows(load_vector_matrix(database_path, limit=database_size))
        queries = normalize_rows(load_vector_matrix(queries_path, limit=query_count))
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


def _write_conclusion(
    output_path: Path,
    summaries: Sequence[ResultSummary],
    *,
    dataset_kind: str,
    seeds: Sequence[int],
) -> None:
    lines = [
        "# Phase 8 Rate-Matched FAISS Evaluation",
        "",
        "This run compares PQ, OPQ, and TurboQuant at exactly equal nominal code rates. ",
        "Each recall estimate is repeated across independent training/rotation seeds, and ",
        "the saved summary includes 95% confidence intervals and standard errors.",
        "",
        f"Dataset: {dataset_kind}",
        f"Seeds: {', '.join(map(str, seeds))}",
        "",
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
    lines.extend(
        [
            "",
            "The table is descriptive evidence for this workload, not a universal ranking. ",
            "Real-data evaluation requires explicit database and query files via the CLI. ",
            "TurboQuant latency includes query rotation and direct asymmetric scoring over ",
            "compact codes; it does not use a decoded FP32 FAISS serving index.",
            "",
        ]
    )
    (output_path / "conclusion.md").write_text("\n".join(lines), encoding="utf-8")


def run_experiment(
    *,
    dimensions: Sequence[int] = (128,),
    database_size: int = 20_000,
    training_size: int = 12_000,
    query_count: int = 400,
    clusters: int = 128,
    turboquant_bits: Sequence[int] = DEFAULT_TQ_BITS,
    pq_bits: int = 8,
    seeds: Sequence[int] = DEFAULT_SEEDS,
    repeats: int = 20,
    threads: int = 1,
    database_path: Path | None = None,
    queries_path: Path | None = None,
    output_dir: Path = Path("results"),
) -> tuple[list[ResultSummary], list[RunResult], Path]:
    if not dimensions or any(dimension <= 0 for dimension in dimensions):
        raise ValueError("dimensions must contain positive values")
    if len(set(dimensions)) != len(dimensions):
        raise ValueError("dimensions must be unique")
    if database_path is not None and len(dimensions) != 1:
        raise ValueError("real-data evaluation accepts one dataset dimension per run")
    if not seeds:
        raise ValueError("at least one seed is required")
    if len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be unique")
    if not 1 <= pq_bits <= 8:
        raise ValueError("pq_bits must be between 1 and 8")
    if training_size <= 0 or training_size > database_size:
        raise ValueError("training_size must be between 1 and database_size")
    minimum_training_size = FAISS_RECOMMENDED_POINTS_PER_CENTROID * (1 << 8)
    if training_size < minimum_training_size:
        raise ValueError(f"training_size must be at least {minimum_training_size} for OPQ training")
    if database_size < max(RECALL_CUTOFFS):
        raise ValueError(f"database_size must be at least {max(RECALL_CUTOFFS)}")
    if repeats <= 0 or threads <= 0:
        raise ValueError("repeats and threads must be positive")

    faiss.omp_set_num_threads(threads)
    workload_dimensions: list[int] = []
    actual_database_size = database_size
    actual_query_count = query_count
    all_results: list[RunResult] = []
    dataset_kind = ""
    requested_dimensions = dimensions if database_path is None else dimensions[:1]
    for requested_dimension in requested_dimensions:
        for seed in seeds:
            database, queries, dataset_kind = _load_workload(
                database_path=database_path,
                queries_path=queries_path,
                database_size=database_size,
                query_count=query_count,
                dimension=requested_dimension,
                clusters=clusters,
                seed=seed,
            )
            workload_dimension = database.shape[1]
            if workload_dimension not in workload_dimensions:
                workload_dimensions.append(workload_dimension)
            actual_database_size = database.shape[0]
            actual_query_count = queries.shape[0]
            configurations = build_rate_configurations(
                workload_dimension, turboquant_bits, pq_bits=pq_bits
            )
            all_results.extend(
                _run_seed(
                    database,
                    queries,
                    training_size=training_size,
                    configurations=configurations,
                    seed=seed,
                    repeats=repeats,
                )
            )

    summaries = summarize_retrieval_results(all_results, RECALL_CUTOFFS)
    output_path = output_dir / "turboquant_minimal" / "phase_08_faiss_rate_matched"
    metadata = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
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
            }
        ),
        "dimensions": workload_dimensions,
        "database_size": actual_database_size,
        "training_size": training_size,
        "query_count": actual_query_count,
        "clusters": clusters,
        "seeds": list(seeds),
        "turboquant_bits": list(turboquant_bits),
        "pq_bits": pq_bits,
        "repeats": repeats,
        "threads": threads,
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
    create_faiss_evaluation_figures(summaries, output_path)
    _write_conclusion(output_path, summaries, dataset_kind=dataset_kind, seeds=seeds)
    LOGGER.info("results saved to %s", output_path)
    return summaries, all_results, output_path


def _parse_args() -> argparse.Namespace:
    parser = create_experiment_parser("Rate-matched FAISS retrieval evaluation")
    parser.add_argument("--dims", nargs="+", type=positive_int, default=[128])
    parser.add_argument("--n-database", type=positive_int, default=20_000)
    parser.add_argument("--n-training", type=positive_int, default=12_000)
    parser.add_argument("--n-queries", type=positive_int, default=400)
    parser.add_argument("--n-clusters", type=positive_int, default=128)
    parser.add_argument("--tq-bits", nargs="+", type=positive_int, default=DEFAULT_TQ_BITS)
    parser.add_argument("--pq-bits", type=positive_int, default=8)
    parser.add_argument("--seeds", nargs="+", type=int, default=DEFAULT_SEEDS)
    parser.add_argument("--repeats", type=positive_int, default=20)
    parser.add_argument("--threads", type=positive_int, default=1)
    parser.add_argument("--database-path", type=Path)
    parser.add_argument("--queries-path", type=Path)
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
        threads=arguments.threads,
        database_path=arguments.database_path,
        queries_path=arguments.queries_path,
        output_dir=arguments.output_dir,
    )
