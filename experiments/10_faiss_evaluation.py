from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from time import perf_counter

import faiss
import numpy as np
import torch

from common.faiss_evaluation import (
    benchmark_search,
    build_flat_ip_index,
    build_pq_index,
    normalize_rows,
    recall_at_k,
    serialized_index_size,
)
from common.io import save_experiment_results
from common.plotting import create_faiss_evaluation_figures
from common.statistics import compute_distribution_stats
from turboquant_paper.calibration import fit_norm_correction_scale
from turboquant_paper.codec import TurboQuantCodec
from turboquant_paper.faiss_index import TurboQuantFaissIndex

METHODS = ["fp32", "pq", "opq", "turboquant", "turboquant_plus"]
METHOD_LABELS = {
    "fp32": "FP32",
    "pq": "PQ",
    "opq": "OPQ",
    "turboquant": "TurboQuant",
    "turboquant_plus": "TurboQuant+",
}
RECALL_CUTOFFS = [1, 10, 100]
DEFAULT_DIMENSION = 128
DEFAULT_DATABASE_SIZE = 20_000
DEFAULT_TRAINING_SIZE = 12_000
DEFAULT_QUERY_COUNT = 400
DEFAULT_CALIBRATION_SIZE = 2_048
DEFAULT_CLUSTERS = 128
DEFAULT_PQ_SUBQUANTIZERS = 16
DEFAULT_PQ_BITS = 8
DEFAULT_TURBOQUANT_BITS = 4
DEFAULT_REPEATS = 5
DEFAULT_THREADS = 1
SEED = 42


def _generate_clustered_dataset(
    n_database: int,
    n_queries: int,
    dimension: int,
    n_clusters: int,
    seed: int,
) -> tuple[np.ndarray, np.ndarray]:
    if n_queries > n_database:
        raise ValueError("n_queries cannot exceed n_database")

    generator = np.random.default_rng(seed)
    centers = normalize_rows(generator.standard_normal((n_clusters, dimension)))
    assignments = generator.integers(0, n_clusters, size=n_database)
    database_noise = normalize_rows(generator.standard_normal((n_database, dimension)))
    database = normalize_rows(centers[assignments] + 0.35 * database_noise)

    anchor_ids = generator.choice(n_database, size=n_queries, replace=False)
    query_noise = normalize_rows(generator.standard_normal((n_queries, dimension)))
    queries = normalize_rows(database[anchor_ids] + 0.10 * query_noise)
    return database, queries


def _evaluate_index(
    index: faiss.Index,
    queries: np.ndarray,
    reference_labels: np.ndarray,
    *,
    build_latency_ms: float,
    compact_storage_bytes: int,
    resident_index_bytes: int,
    repeats: int,
) -> dict[str, object]:
    benchmark = benchmark_search(
        index,
        queries,
        top_k=max(RECALL_CUTOFFS),
        repeats=repeats,
    )
    return {
        "recall_at": recall_at_k(reference_labels, benchmark.labels, RECALL_CUTOFFS),
        "latency_ms_per_query": benchmark.latency_ms_per_query,
        "build_latency_ms": float(build_latency_ms),
        "compact_storage_bytes": int(compact_storage_bytes),
        "resident_index_bytes": int(resident_index_bytes),
    }


def _build_timed(builder, *args, **kwargs) -> tuple[faiss.Index, float]:
    start = perf_counter()
    index = builder(*args, **kwargs)
    return index, (perf_counter() - start) * 1000.0


def _summarize_results(raw_results: dict[str, dict[str, object]]) -> dict[str, dict]:
    fp32_bytes = int(raw_results["fp32"]["compact_storage_bytes"])
    summary = {}
    for method, result in raw_results.items():
        compact_bytes = int(result["compact_storage_bytes"])
        summary[method] = {
            "recall_at": result["recall_at"],
            "latency_ms_per_query": compute_distribution_stats(result["latency_ms_per_query"]),
            "build_latency_ms": float(result["build_latency_ms"]),
            "compact_storage_bytes": compact_bytes,
            "resident_index_bytes": int(result["resident_index_bytes"]),
            "compression_ratio_vs_fp32": float(fp32_bytes / compact_bytes),
        }
    return summary


def _print_summary(stats: dict[str, object]) -> None:
    print(f"\n{'-' * 92}")
    print("STATISTICAL SUMMARY")
    print(f"{'-' * 92}")
    print("Method             R@1      R@10     R@100    ms/query    compact MiB    resident MiB")
    for method in stats["methods"]:
        result = stats["results_stats"][method]
        print(
            f"{method:<18} "
            f"{result['recall_at']['1']:<8.4f} "
            f"{result['recall_at']['10']:<8.4f} "
            f"{result['recall_at']['100']:<8.4f} "
            f"{result['latency_ms_per_query']['mean']:<11.4f} "
            f"{result['compact_storage_bytes'] / 2**20:<14.3f} "
            f"{result['resident_index_bytes'] / 2**20:.3f}"
        )


def _write_conclusion(stats: dict[str, object], output_path: Path) -> None:
    lines = [
        "# Phase 8: FAISS Evaluation",
        "",
        "## Conclusion",
        "",
        (
            "Phase 8 evaluates FP32, FAISS Product Quantization (PQ), Optimized "
            "Product Quantization (OPQ), TurboQuant, and TurboQuant+ on the same "
            "clustered nearest-neighbor workload. FP32 exact search defines the "
            "reference neighborhoods."
        ),
        "",
        "### Retrieval, Latency, and Storage Summary",
        "",
        (
            "| Method | Recall@1 | Recall@10 | Recall@100 | Search ms/query | "
            "Compact MiB | Resident FAISS MiB | Compression vs FP32 |"
        ),
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]

    for method in stats["methods"]:
        result = stats["results_stats"][method]
        lines.append(
            f"| {METHOD_LABELS[method]} | "
            f"{result['recall_at']['1']:.4f} | "
            f"{result['recall_at']['10']:.4f} | "
            f"{result['recall_at']['100']:.4f} | "
            f"{result['latency_ms_per_query']['mean']:.4f} | "
            f"{result['compact_storage_bytes'] / 2**20:.3f} | "
            f"{result['resident_index_bytes'] / 2**20:.3f} | "
            f"{result['compression_ratio_vs_fp32']:.2f}x |"
        )

    tq = stats["results_stats"]["turboquant"]
    tq_plus = stats["results_stats"]["turboquant_plus"]
    lines.extend(
        [
            "",
            (
                "TurboQuant retains its physically packed scalar codes as the "
                "compact source representation. The current FAISS adapter decodes "
                "those codes into an `IndexFlatIP`, so its resident search index is "
                "larger than its stored representation. This makes the distinction "
                "between storage compression and serving memory explicit. Serialized "
                "FAISS index size provides a stable proxy for the resident footprint."
            ),
            "",
            (
                f"At 4 bits, TurboQuant reaches Recall@10 = "
                f"{tq['recall_at']['10']:.4f} with "
                f"{tq['compression_ratio_vs_fp32']:.2f}x compact compression. "
                f"TurboQuant+ reaches {tq_plus['recall_at']['10']:.4f}. The two "
                "rankings are expected to match because the current norm correction "
                "is one global positive scale and therefore does not change inner-"
                "product ordering."
            ),
            "",
            (
                f"*Generated on {datetime.now().isoformat()}. Reproducible via "
                "`uv run --group benchmarks experiments/10_faiss_evaluation.py`.*"
            ),
            "",
        ]
    )
    (output_path / "conclusion.md").write_text("\n".join(lines), encoding="utf-8")


def run_experiment(
    *,
    dimension: int = DEFAULT_DIMENSION,
    n_database: int = DEFAULT_DATABASE_SIZE,
    n_training: int = DEFAULT_TRAINING_SIZE,
    n_queries: int = DEFAULT_QUERY_COUNT,
    n_calibration: int = DEFAULT_CALIBRATION_SIZE,
    n_clusters: int = DEFAULT_CLUSTERS,
    pq_subquantizers: int = DEFAULT_PQ_SUBQUANTIZERS,
    pq_bits: int = DEFAULT_PQ_BITS,
    turboquant_bits: int = DEFAULT_TURBOQUANT_BITS,
    repeats: int = DEFAULT_REPEATS,
    threads: int = DEFAULT_THREADS,
    output_dir: str = "results",
) -> tuple[dict[str, object], dict[str, dict[str, object]], Path]:
    if n_training > n_database:
        raise ValueError("n_training cannot exceed n_database")
    if n_calibration > n_database:
        raise ValueError("n_calibration cannot exceed n_database")

    faiss.omp_set_num_threads(threads)
    print("-" * 92)
    print("Experimental Framework: FAISS Evaluation")
    print("-" * 92)
    print(f"Dimension: {dimension}")
    print(f"Database vectors: {n_database}")
    print(f"Training vectors: {n_training}")
    print(f"Queries: {n_queries}")
    print(f"Clusters: {n_clusters}")
    print(f"Methods: {METHODS}")
    print(f"FAISS threads: {threads}")
    print("-" * 92)

    database, queries = _generate_clustered_dataset(
        n_database,
        n_queries,
        dimension,
        n_clusters,
        SEED,
    )
    training = database[:n_training]
    database_tensor = torch.from_numpy(database)

    fp32_index, fp32_build_ms = _build_timed(build_flat_ip_index, database)
    fp32_bytes = serialized_index_size(fp32_index)
    reference = benchmark_search(
        fp32_index,
        queries,
        top_k=max(RECALL_CUTOFFS),
        repeats=repeats,
    )
    raw_results: dict[str, dict[str, object]] = {
        "fp32": {
            "recall_at": recall_at_k(reference.labels, reference.labels, RECALL_CUTOFFS),
            "latency_ms_per_query": reference.latency_ms_per_query,
            "build_latency_ms": fp32_build_ms,
            "compact_storage_bytes": fp32_bytes,
            "resident_index_bytes": fp32_bytes,
        }
    }

    for method, use_opq in (("pq", False), ("opq", True)):
        print(f"Building {method.upper()} index...")
        index, build_ms = _build_timed(
            build_pq_index,
            training,
            database,
            subquantizers=pq_subquantizers,
            bits=pq_bits,
            use_opq=use_opq,
            seed=SEED,
        )
        index_bytes = serialized_index_size(index)
        raw_results[method] = _evaluate_index(
            index,
            queries,
            reference.labels,
            build_latency_ms=build_ms,
            compact_storage_bytes=index_bytes,
            resident_index_bytes=index_bytes,
            repeats=repeats,
        )

    codec = TurboQuantCodec.turboquant(
        dim=dimension,
        bits=turboquant_bits,
        rotation_seed=SEED,
    )
    calibration = database_tensor[:n_calibration]
    calibration_codes = codec.encode(calibration)
    calibration_reconstruction = codec.decode(calibration_codes)
    norm_scale = fit_norm_correction_scale(calibration, calibration_reconstruction)

    for method, scale in (("turboquant", None), ("turboquant_plus", norm_scale)):
        print(f"Building {METHOD_LABELS[method]} adapter...")
        turboquant_index = TurboQuantFaissIndex.build(codec, database_tensor, norm_scale=scale)
        result = _evaluate_index(
            turboquant_index.index,
            queries,
            reference.labels,
            build_latency_ms=turboquant_index.build_latency_ms,
            compact_storage_bytes=turboquant_index.compact_storage_bytes,
            resident_index_bytes=turboquant_index.resident_index_bytes,
            repeats=repeats,
        )
        result.update(
            {
                "encode_latency_ms": turboquant_index.encode_latency_ms,
                "decode_latency_ms": turboquant_index.decode_latency_ms,
                "faiss_add_latency_ms": turboquant_index.add_latency_ms,
                "norm_scale": turboquant_index.norm_scale,
            }
        )
        raw_results[method] = result

    results_stats = _summarize_results(raw_results)
    stats: dict[str, object] = {
        "timestamp": datetime.now().isoformat(),
        "dimension": dimension,
        "n_database": n_database,
        "n_training": n_training,
        "n_queries": n_queries,
        "n_calibration": n_calibration,
        "n_clusters": n_clusters,
        "methods": METHODS,
        "recall_cutoffs": RECALL_CUTOFFS,
        "pq_subquantizers": pq_subquantizers,
        "pq_bits": pq_bits,
        "turboquant_bits": turboquant_bits,
        "benchmark_repeats": repeats,
        "faiss_threads": threads,
        "seed": SEED,
        "results_stats": results_stats,
    }

    output_path = Path(output_dir) / "turboquant_minimal" / "phase_08_faiss_evaluation"
    results_file, stats_file = save_experiment_results(output_path, raw_results, stats)
    create_faiss_evaluation_figures(stats, output_path)
    _write_conclusion(stats, output_path)
    _print_summary(stats)

    print(f"\nResults saved to: {output_path}")
    print(f"  {results_file.name}")
    print(f"  {stats_file.name}")
    print(f"Figures saved to: {output_path / 'figures'}")
    return stats, raw_results, output_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FAISS Evaluation")
    parser.add_argument("--dims", type=int, default=DEFAULT_DIMENSION)
    parser.add_argument("--n-database", type=int, default=DEFAULT_DATABASE_SIZE)
    parser.add_argument("--n-training", type=int, default=DEFAULT_TRAINING_SIZE)
    parser.add_argument("--n-queries", type=int, default=DEFAULT_QUERY_COUNT)
    parser.add_argument("--n-calibration", type=int, default=DEFAULT_CALIBRATION_SIZE)
    parser.add_argument("--n-clusters", type=int, default=DEFAULT_CLUSTERS)
    parser.add_argument("--pq-subquantizers", type=int, default=DEFAULT_PQ_SUBQUANTIZERS)
    parser.add_argument("--pq-bits", type=int, default=DEFAULT_PQ_BITS)
    parser.add_argument("--tq-bits", type=int, default=DEFAULT_TURBOQUANT_BITS)
    parser.add_argument("--repeats", type=int, default=DEFAULT_REPEATS)
    parser.add_argument("--threads", type=int, default=DEFAULT_THREADS)
    args = parser.parse_args()

    run_experiment(
        dimension=args.dims,
        n_database=args.n_database,
        n_training=args.n_training,
        n_queries=args.n_queries,
        n_calibration=args.n_calibration,
        n_clusters=args.n_clusters,
        pq_subquantizers=args.pq_subquantizers,
        pq_bits=args.pq_bits,
        turboquant_bits=args.tq_bits,
        repeats=args.repeats,
        threads=args.threads,
    )
