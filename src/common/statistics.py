import numpy as np


def compute_distribution_stats(values):
    """Compute mean, std, min, max, median, q25, q75 for a list of floats."""
    return {
        'mean': float(np.mean(values)),
        'std': float(np.std(values)),
        'min': float(np.min(values)),
        'max': float(np.max(values)),
        'median': float(np.median(values)),
        'q25': float(np.percentile(values, 25)),
        'q75': float(np.percentile(values, 75)),
    }

def compute_integer_stats(values):
    """Compute mean, std, min, max for a list of ints."""
    return {
        'mean': float(np.mean(values)),
        'std': float(np.std(values)),
        'min': int(np.min(values)),
        'max': int(np.max(values)),
    }

def compute_shannon_entropy(counts):
    """Compute Shannon entropy in bits from a non-negative count vector."""
    counts = np.asarray(counts, dtype=np.float64)
    total = counts.sum()
    if total <= 0.0:
        return 0.0

    probs = counts[counts > 0.0] / total
    return float(-np.sum(probs * np.log2(probs)))


def summarize_code_distribution(counts, levels):
    """Summarize a code histogram with entropy and utilization metrics."""
    counts = np.asarray(counts, dtype=np.int64)
    entropy_bits = compute_shannon_entropy(counts)
    occupied_codes = int(np.count_nonzero(counts))
    effective_codes = float(2.0 ** entropy_bits)

    return {
        'entropy_bits': entropy_bits,
        'max_entropy_bits': float(np.log2(levels)) if levels > 0 else 0.0,
        'quantization_efficiency': float(entropy_bits / np.log2(levels)) if levels > 1 else 0.0,
        'occupied_codes': occupied_codes,
        'code_occupancy': float(occupied_codes / levels) if levels > 0 else 0.0,
        'effective_codes': effective_codes,
        'effective_code_utilization': float(effective_codes / levels) if levels > 0 else 0.0,
        'total_codes': int(counts.sum()),
    }

def summarize_experiments(results, dims, n_bits, n_experiments):
    """Aggregate raw experiment results into distribution statistics.

    Extracts cosine_sim, mse, and unique_codes arrays from results
    and computes per-metric summary distributions.

    Returns a dict with keys: cosine_sim, mse, unique_codes, n_experiments, dims, n_bits.
    """
    cosine_sims = [r['cosine_sim'] for r in results]
    mses = [r['mse'] for r in results]
    unique_codes_list = [r['unique_codes'] for r in results]

    return {
        'cosine_sim': compute_distribution_stats(cosine_sims),
        'mse': compute_distribution_stats(mses),
        'unique_codes': compute_integer_stats(unique_codes_list),
        'n_experiments': n_experiments,
        'dims': dims,
        'n_bits': n_bits,
    }
