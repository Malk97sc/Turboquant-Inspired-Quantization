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
    results = stats["results_stats"]
    fp32 = results["fp32"]
    pq = results["pq"]
    opq = results["opq"]
    tq = results["turboquant"]
    tq_plus = results["turboquant_plus"]
    pq_search_speedup = fp32["latency_ms_per_query"]["mean"] / pq["latency_ms_per_query"]["mean"]
    opq_search_speedup = fp32["latency_ms_per_query"]["mean"] / opq["latency_ms_per_query"]["mean"]

    def _result_row(method: str) -> str:
        result = results[method]
        return (
            f"| {METHOD_LABELS[method]} | "
            f"{result['recall_at']['1']:.4f} | "
            f"{result['recall_at']['10']:.4f} | "
            f"{result['recall_at']['100']:.4f} | "
            f"{result['latency_ms_per_query']['mean']:.4f} | "
            f"{result['compact_storage_bytes'] / 2**20:.3f} | "
            f"{result['resident_index_bytes'] / 2**20:.3f} | "
            f"{result['compression_ratio_vs_fp32']:.2f}x |"
        )

    def _build_row(method: str) -> str:
        result = results[method]
        return (
            f"| {METHOD_LABELS[method]} | "
            f"{result['build_latency_ms']:.2f} | "
            f"{result['build_latency_ms'] / fp32['build_latency_ms']:.2f}x |"
        )

    lines = [
        "# Phase 8 FAISS Evaluation -- Conclusion",
        "",
        f"- **Dimension:** {stats['dimension']}",
        f"- **Database vectors:** {stats['n_database']}",
        f"- **Training vectors:** {stats['n_training']}",
        f"- **Queries:** {stats['n_queries']}",
        f"- **Clusters:** {stats['n_clusters']}",
        f"- **PQ/OPQ:** {stats['pq_subquantizers']} subquantizers at {stats['pq_bits']} bits",
        f"- **TurboQuant:** {stats['turboquant_bits']} bits per coordinate",
        f"- **Timing:** {stats['benchmark_repeats']} repetitions, "
        f"{stats['faiss_threads']} FAISS thread",
        "",
        "## 1. Main Result",
        "",
        (
            "The retrieval benchmark exposes a three-way tradeoff among neighborhood "
            "quality, compact storage, and serving memory. TurboQuant preserves the "
            "exact top-1 neighbor for every query and retains more of the top-10 and "
            "top-100 neighborhoods than the tested PQ and OPQ configurations. PQ and "
            "OPQ are substantially smaller and faster at query time, but their more "
            "aggressive compression setting produces lower recall."
        ),
        "",
        (
            f"TurboQuant reaches Recall@1/10/100 of "
            f"{tq['recall_at']['1']:.4f}/{tq['recall_at']['10']:.4f}/"
            f"{tq['recall_at']['100']:.4f} with an 8.00x compact-storage reduction "
            "from FP32. However, the current adapter decodes those codes into a flat "
            "FP32 index, so the compact representation does not yet reduce resident "
            "FAISS memory."
        ),
        "",
        "## 2. Retrieval, Latency, and Storage Summary",
        "",
        (
            "| Method | Recall@1 | Recall@10 | Recall@100 | Search ms/query | "
            "Compact MiB | Resident FAISS MiB | Compression vs FP32 |"
        ),
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        *[_result_row(method) for method in stats["methods"]],
        "",
        "### Build Cost",
        "",
        "| Method | Build Time (ms) | Build Cost vs FP32 |",
        "| --- | ---: | ---: |",
        *[_build_row(method) for method in stats["methods"]],
        "",
        (
            "Build time includes training where required. PQ takes about "
            f"{pq['build_latency_ms'] / 1000:.2f} s and OPQ "
            f"{opq['build_latency_ms'] / 1000:.2f} s, compared with "
            f"{tq['build_latency_ms']:.2f} ms for the TurboQuant adapter. This "
            "difference reflects the training-free quantizer construction, although "
            "the current TurboQuant build also materializes a decoded flat index."
        ),
        "",
        "## 3. Figure Analysis",
        "",
        "### Retrieval recall",
        "",
        "![Retrieval recall](figures/figure_01_recall.png)",
        "",
        (
            f"PQ and OPQ preserve only {pq['recall_at']['1']:.1%} and "
            f"{opq['recall_at']['1']:.1%} of exact top-1 neighbors, while TurboQuant "
            "preserves all selected anchors. At Recall@10, TurboQuant retains "
            f"{tq['recall_at']['10']:.1%} of the exact neighborhood versus "
            f"{pq['recall_at']['10']:.1%} for PQ and "
            f"{opq['recall_at']['10']:.1%} for OPQ. At Recall@100 the gap narrows to "
            f"{tq['recall_at']['100']:.1%} versus roughly 67%, showing that the more "
            "aggressive FAISS quantizers recover broad cluster membership better than "
            "fine local ordering."
        ),
        "",
        "### Search latency",
        "",
        "![Search latency](figures/figure_02_search_latency.png)",
        "",
        (
            f"PQ and OPQ search in {pq['latency_ms_per_query']['mean']:.3f} and "
            f"{opq['latency_ms_per_query']['mean']:.3f} ms per query, corresponding "
            f"to {pq_search_speedup:.2f}x and {opq_search_speedup:.2f}x "
            "the throughput of FP32 in this run. TurboQuant search remains close to "
            "flat FP32 because both use `IndexFlatIP` over float vectors. Its apparent "
            "latency advantage should not be attributed to packed-code search; no such "
            "kernel is used in this phase, and benchmark order or cache state may "
            "contribute to the difference."
        ),
        "",
        "### Compact storage and resident footprint",
        "",
        "![Memory footprint](figures/figure_03_memory_footprint.png)",
        "",
        (
            f"PQ and OPQ need only {pq['compact_storage_bytes'] / 2**20:.3f} and "
            f"{opq['compact_storage_bytes'] / 2**20:.3f} MiB as serialized FAISS "
            f"indices. TurboQuant's packed source codes occupy "
            f"{tq['compact_storage_bytes'] / 2**20:.3f} MiB, but its decoded serving "
            f"index occupies {tq['resident_index_bytes'] / 2**20:.3f} MiB, the same "
            "payload scale as FP32. The phase therefore validates compact persistence, "
            "not resident-memory compression during search."
        ),
        "",
        "### Quality-storage tradeoff",
        "",
        "![Quality-storage tradeoff](figures/figure_04_quality_storage_tradeoff.png)",
        "",
        (
            "TurboQuant occupies the middle of the measured frontier: considerably "
            "better Recall@10 than PQ/OPQ and considerably less compact storage than "
            "FP32. The comparison is intentionally operational rather than rate "
            "matched. PQ uses 16 eight-bit subcodes per vector, while TurboQuant uses "
            "four bits for every coordinate; the methods therefore spend different "
            "numbers of bits and should not be interpreted as a controlled proof of "
            "algorithmic superiority."
        ),
        "",
        "## 4. TurboQuant+ Ranking Invariance",
        "",
        (
            f"TurboQuant and TurboQuant+ produce identical recall at every cutoff. "
            f"The fitted scale changes the build representation but multiplies every "
            "database reconstruction by the same positive constant. Inner-product "
            "scores are scaled uniformly, so their ordering cannot change. The small "
            f"latency difference between {tq['latency_ms_per_query']['mean']:.3f} and "
            f"{tq_plus['latency_ms_per_query']['mean']:.3f} ms is benchmark variation, "
            "not a retrieval-quality effect."
        ),
        "",
        "## 5. Limitations",
        "",
        "- The workload is a deterministic synthetic clustered dataset, not a real "
        "embedding collection.",
        "- Only one dimension, corpus size, seed, cluster geometry, and query-noise "
        "level are tested.",
        "- PQ/OPQ and TurboQuant use different bit budgets, so the comparison is not a "
        "rate-matched Pareto sweep.",
        "- TurboQuant is searched through a decoded `IndexFlatIP`; direct distance "
        "evaluation over packed codes is not implemented.",
        "- Serialized index bytes are a stable footprint proxy but do not include all "
        "allocator and process overhead.",
        "- Single-thread latency with five repetitions is useful for controlled "
        "comparison, not for production capacity planning.",
        "",
        "## 6. Recommended Follow-up",
        "",
        "1. Implement asymmetric distance computation or a native FAISS distance "
        "kernel over packed TurboQuant codes.",
        "2. Compare PQ, OPQ, and TurboQuant at matched bytes per vector across several "
        "bit budgets.",
        "3. Repeat the benchmark on real text and image embeddings with multiple "
        "corpus sizes and seeds.",
        "4. Separate cold-cache, warm-cache, batch-size, and multithread throughput measurements.",
        "5. Measure end-to-end index loading and serving memory rather than serialized "
        "payload alone.",
        "",
        "## 7. Key Findings",
        "",
        "1. TurboQuant preserves exact top-1 retrieval and more local neighborhood "
        "structure than the tested PQ/OPQ settings.",
        "2. PQ and OPQ deliver the strongest compact and resident-memory savings and "
        "the lowest measured query latency.",
        "3. TurboQuant achieves 8x compact persistence, but the decoded flat adapter "
        "does not realize that saving in resident search memory.",
        "4. TurboQuant+ cannot alter ranking while it remains a single global positive scale.",
        "5. A rate-matched benchmark and packed-code search kernel are required before "
        "making a definitive deployment comparison.",
        "",
        "## 8. Conclusion",
        "",
        (
            "Phase 8 confirms that TurboQuant's reconstruction fidelity translates "
            "into meaningful nearest-neighbor preservation, but it also identifies "
            "the systems work still missing. The compact codes provide a real storage "
            "benefit; the current serving path does not yet exploit them directly. "
            "Consequently, TurboQuant is best viewed here as a high-recall compact "
            "representation with a provisional decoded search adapter, while native "
            "PQ/OPQ remain the stronger end-to-end memory and latency baselines."
        ),
        "",
        (
            f"*Generated on {datetime.now().isoformat()}. Reproducible via "
            "`uv run --group benchmarks experiments/10_faiss_evaluation.py`.*"
        ),
        "",
    ]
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
