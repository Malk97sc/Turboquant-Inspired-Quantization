from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TypedDict

import numpy as np

from .statistics import DistributionStats, compute_distribution_stats


@dataclass(frozen=True, slots=True)
class RateConfiguration:
    turboquant_bits: int
    pq_subquantizers: int
    pq_bits: int
    bits_per_vector: int


class RunResult(TypedDict):
    method: str
    dimension: int
    seed: int
    bits_per_vector: int
    recall_at: dict[str, float]
    latency_ms_per_query: list[float]
    throughput_queries_per_second: list[float]
    training_latency_ms: float
    construction_latency_ms: float
    compact_storage_bytes: int
    resident_index_bytes: int
    process_rss_bytes: int
    process_peak_rss_bytes: int


class ResultSummary(TypedDict):
    method: str
    dimension: int
    bits_per_vector: int
    recall_at: dict[str, DistributionStats]
    latency_ms_per_query: DistributionStats
    throughput_queries_per_second: DistributionStats
    training_latency_ms: DistributionStats
    construction_latency_ms: DistributionStats
    compact_storage_bytes: DistributionStats
    resident_index_bytes: DistributionStats
    process_rss_bytes: DistributionStats
    process_peak_rss_bytes: DistributionStats


def build_rate_configurations(
    dimension: int,
    turboquant_bits: Sequence[int],
    *,
    pq_bits: int,
) -> list[RateConfiguration]:
    """Construct exactly rate-matched scalar-quantizer and PQ configurations."""
    if dimension <= 0:
        raise ValueError("dimension must be positive")
    if not 1 <= pq_bits <= 8:
        raise ValueError("pq_bits must be between 1 and 8")
    if len(set(turboquant_bits)) != len(turboquant_bits):
        raise ValueError("TurboQuant bitwidths must be unique")

    configurations: list[RateConfiguration] = []
    for tq_bits in turboquant_bits:
        if not 1 <= tq_bits <= 8:
            raise ValueError("TurboQuant bitwidths must be between 1 and 8")
        rate = dimension * tq_bits
        if rate % pq_bits:
            raise ValueError(f"{rate} bits cannot be represented by {pq_bits}-bit PQ codes")
        subquantizers = rate // pq_bits
        if subquantizers > dimension or dimension % subquantizers:
            raise ValueError(
                f"dimension {dimension} is not divisible by the required M={subquantizers}"
            )
        if dimension // subquantizers == 2 and pq_bits < 3:
            raise ValueError(
                "FAISS search requires at least 3 bits for two-dimensional PQ subvectors"
            )
        configurations.append(
            RateConfiguration(
                turboquant_bits=tq_bits,
                pq_subquantizers=subquantizers,
                pq_bits=pq_bits,
                bits_per_vector=rate,
            )
        )
    return configurations


def summarize_retrieval_results(
    results: Sequence[RunResult], recall_cutoffs: Sequence[int]
) -> list[ResultSummary]:
    """Aggregate independent retrieval runs without treating timing repeats as new samples."""
    grouped: dict[tuple[str, int, int], list[RunResult]] = defaultdict(list)
    for result in results:
        grouped[(result["method"], result["dimension"], result["bits_per_vector"])].append(result)

    summaries: list[ResultSummary] = []
    for (method, dimension, rate), runs in sorted(
        grouped.items(), key=lambda item: (item[0][1], item[0][2], item[0][0])
    ):
        recall = {
            str(cutoff): compute_distribution_stats([run["recall_at"][str(cutoff)] for run in runs])
            for cutoff in recall_cutoffs
        }
        summaries.append(
            ResultSummary(
                method=method,
                dimension=dimension,
                bits_per_vector=rate,
                recall_at=recall,
                latency_ms_per_query=compute_distribution_stats(
                    [float(np.mean(run["latency_ms_per_query"])) for run in runs]
                ),
                throughput_queries_per_second=compute_distribution_stats(
                    [float(np.mean(run["throughput_queries_per_second"])) for run in runs]
                ),
                training_latency_ms=compute_distribution_stats(
                    [run["training_latency_ms"] for run in runs]
                ),
                construction_latency_ms=compute_distribution_stats(
                    [run["construction_latency_ms"] for run in runs]
                ),
                compact_storage_bytes=compute_distribution_stats(
                    [float(run["compact_storage_bytes"]) for run in runs]
                ),
                resident_index_bytes=compute_distribution_stats(
                    [float(run["resident_index_bytes"]) for run in runs]
                ),
                process_rss_bytes=compute_distribution_stats(
                    [float(run["process_rss_bytes"]) for run in runs]
                ),
                process_peak_rss_bytes=compute_distribution_stats(
                    [float(run["process_peak_rss_bytes"]) for run in runs]
                ),
            )
        )
    return summaries
