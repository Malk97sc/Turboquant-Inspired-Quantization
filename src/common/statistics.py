from __future__ import annotations

from collections.abc import Sequence
from typing import TypedDict

import numpy as np
from scipy.stats import t

from .types import JSONObject


class DistributionStats(TypedDict):
    count: int
    mean: float
    std: float
    standard_error: float
    ci95_low: float
    ci95_high: float
    min: float
    max: float
    median: float
    q25: float
    q75: float


class IntegerStats(TypedDict):
    count: int
    mean: float
    std: float
    standard_error: float
    ci95_low: float
    ci95_high: float
    min: int
    max: int


class ExperimentStats(TypedDict):
    cosine_sim: DistributionStats
    mse: DistributionStats
    unique_codes: IntegerStats
    n_experiments: int
    dims: int
    n_bits: int


class ExperimentMeasurement(TypedDict):
    cosine_sim: float
    mse: float
    unique_codes: int


def compute_distribution_stats(values: Sequence[float]) -> DistributionStats:
    """Compute mean, std, min, max, median, q25, q75 for a list of floats."""
    if not values:
        raise ValueError("values must not be empty")
    array = np.asarray(values, dtype=np.float64)
    sample_count = int(array.size)
    sample_std = float(np.std(array, ddof=1)) if sample_count > 1 else 0.0
    standard_error = sample_std / np.sqrt(sample_count)
    critical_value = float(t.ppf(0.975, sample_count - 1)) if sample_count > 1 else 0.0
    ci_radius = critical_value * standard_error
    return {
        "count": sample_count,
        "mean": float(np.mean(array)),
        "std": sample_std,
        "standard_error": float(standard_error),
        "ci95_low": float(np.mean(array) - ci_radius),
        "ci95_high": float(np.mean(array) + ci_radius),
        "min": float(np.min(array)),
        "max": float(np.max(array)),
        "median": float(np.median(array)),
        "q25": float(np.percentile(array, 25)),
        "q75": float(np.percentile(array, 75)),
    }


def compute_integer_stats(values: Sequence[int]) -> IntegerStats:
    """Compute distribution and uncertainty statistics for integer observations."""
    if not values:
        raise ValueError("values must not be empty")
    distribution = compute_distribution_stats([float(value) for value in values])
    return {
        "count": distribution["count"],
        "mean": distribution["mean"],
        "std": distribution["std"],
        "standard_error": distribution["standard_error"],
        "ci95_low": distribution["ci95_low"],
        "ci95_high": distribution["ci95_high"],
        "min": int(np.min(values)),
        "max": int(np.max(values)),
    }


def compute_shannon_entropy(counts: Sequence[int] | np.ndarray) -> float:
    """Compute Shannon entropy in bits from a non-negative count vector."""
    counts = np.asarray(counts, dtype=np.float64)
    total = counts.sum()
    if total <= 0.0:
        return 0.0

    probs = counts[counts > 0.0] / total
    return float(-np.sum(probs * np.log2(probs)))


def summarize_code_distribution(counts: Sequence[int] | np.ndarray, levels: int) -> JSONObject:
    """Summarize a code histogram with entropy and utilization metrics."""
    counts = np.asarray(counts, dtype=np.int64)
    entropy_bits = compute_shannon_entropy(counts)
    occupied_codes = int(np.count_nonzero(counts))
    effective_codes = float(2.0**entropy_bits)

    return {
        "entropy_bits": entropy_bits,
        "max_entropy_bits": float(np.log2(levels)) if levels > 0 else 0.0,
        "quantization_efficiency": float(entropy_bits / np.log2(levels)) if levels > 1 else 0.0,
        "occupied_codes": occupied_codes,
        "code_occupancy": float(occupied_codes / levels) if levels > 0 else 0.0,
        "effective_codes": effective_codes,
        "effective_code_utilization": float(effective_codes / levels) if levels > 0 else 0.0,
        "total_codes": int(counts.sum()),
    }


def summarize_experiments(
    results: Sequence[ExperimentMeasurement],
    dims: int,
    n_bits: int,
    n_experiments: int,
) -> ExperimentStats:
    """Aggregate raw experiment results into distribution statistics.

    Extracts cosine_sim, mse, and unique_codes arrays from results
    and computes per-metric summary distributions.

    Returns a dict with keys: cosine_sim, mse, unique_codes, n_experiments, dims, n_bits.
    """
    cosine_sims = [float(r["cosine_sim"]) for r in results]
    mses = [float(r["mse"]) for r in results]
    unique_codes_list = [int(r["unique_codes"]) for r in results]

    return {
        "cosine_sim": compute_distribution_stats(cosine_sims),
        "mse": compute_distribution_stats(mses),
        "unique_codes": compute_integer_stats(unique_codes_list),
        "n_experiments": n_experiments,
        "dims": dims,
        "n_bits": n_bits,
    }
