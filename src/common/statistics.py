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
